"""H-0024 step 4 (test T4): what ASAS-SN saw of each candidate, and of a matched control, in the year the transits are missing.

    uv run python hunts/H-0024/scripts/04_vet.py select              # work/vet_targets.csv (candidates + matched controls)
    uv run python hunts/H-0024/scripts/04_vet.py fetch W OF          # ~/oddsky-runs/h0024/asassn/<id>.parquet; resumable
    uv run python hunts/H-0024/scripts/04_vet.py grade               # work/vet.csv, work/t4.json

Preregistered rule. Window: MJD 57531 to 57901. "Confirmed": at least three nights in the window more than 1.0 mag
fainter than the star's own median outside it, or at least five non-detections in the window that should have been
detections (limit at least 0.5 mag fainter than that median) against at most one a year expected from the rest of the
record. A star ASAS-SN does not hold is `empty`; a failed request is `unavailable`; neither is counted either way.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
RUNS = Path.home() / "oddsky-runs" / "h0024"
T2, T3 = 57531.0, 57901.0
SEED = 24


def select() -> None:
    c = pd.read_parquet(WORK / "candidates.parquet")
    main = c[(c.phot_g_mean_mag >= 10.5) & (c.phot_g_mean_mag < 15) & (c.b.abs() > 10)]
    rest = c[~c.index.isin(main.index)].nsmallest(500, "phot_g_mean_mag")
    t = pd.concat([main, rest]).assign(arm="candidate")
    # controls: for each candidate one non-candidate from the same partition, nearest in magnitude, with a statistic
    rng = np.random.default_rng(SEED)
    ctl = []
    for (no, npx), grp in t.groupby(["norder", "npix"]):
        d = pd.read_parquet(RUNS / "parts" / f"N{no}_P{npx}.parquet", columns=["source_id", "ra", "dec", "b", "phot_g_mean_mag", "new_matched_transits", "matched_transits_removed"])
        d = d[~d.source_id.isin(c.source_id) & (d.matched_transits_removed == 0)]
        d = d.iloc[rng.permutation(len(d))]
        used: set[int] = set()
        for g in grp.phot_g_mean_mag:
            j = (d.phot_g_mean_mag - g).abs()
            j[d.source_id.isin(used)] = np.inf
            k = j.idxmin()
            used.add(int(d.source_id[k]))
            ctl.append(d.loc[k])
    ctl = pd.DataFrame(ctl).assign(arm="control")
    cols = ["source_id", "ra", "dec", "b", "phot_g_mean_mag", "arm"]
    out = pd.concat([t[cols], ctl[cols]]).astype({"source_id": "int64"})
    out.to_csv(WORK / "vet_targets.csv", index=False)
    print(out.arm.value_counts().to_dict(), "| candidates in the main sample:", len(main), "| brightest of the rest:", len(rest))


def fetch(worker: int = 0, of: int = 1) -> None:
    from oddsky.data import asassn

    t = pd.read_csv(WORK / "vet_targets.csv", dtype={"source_id": "int64"})
    # interleave candidates and controls so that a partial fetch is balanced
    t["rank"] = t.groupby("arm").cumcount()
    t = t.sort_values(["rank", "arm"]).reset_index(drop=True)
    out = RUNS / "asassn"
    out.mkdir(parents=True, exist_ok=True)
    sf = RUNS / f"vet_status_{worker}.csv"
    rows = pd.read_csv(sf, dtype={"source_id": "int64"}).to_dict("records") if sf.exists() else []
    rows = [r for r in rows if r["status"] != "unavailable"]
    done = {r["source_id"] for r in rows}
    for f in RUNS.glob("vet_status_*.csv"):
        o = pd.read_csv(f, dtype={"source_id": "int64"})
        done |= set(o[o.status != "unavailable"].source_id)
    for k, r in enumerate(t.itertuples()):
        if k % of != worker or r.source_id in done:
            continue
        df, prov = asassn.lightcurve(r.ra, r.dec, 5.0)
        st = "empty" if (prov.status == "unavailable" and any("NoneType" in n for n in prov.notes)) else prov.status
        if st == "ok":
            df.to_parquet(out / f"{r.source_id}.parquet", index=False)
        rows.append({"source_id": r.source_id, "status": st})
        pd.DataFrame(rows).to_csv(sf, index=False)
        if k % 25 == worker:
            print(k, r.source_id, r.arm, st, len(df), flush=True)


def judge(df: pd.DataFrame) -> dict:
    v = df[df.band == "V"]
    good = v[v.flag == ""]
    night = good.assign(n=np.floor(good.t_mjd)).groupby("n").mag.median()
    inw = (night.index > T2) & (night.index <= T3)
    outside = night[~inw]
    if len(outside) < 20 or inw.sum() + (v.flag == "upper_limit").sum() == 0:
        return {"judged": False, "nights_in": int(inw.sum()), "nights_out": int(len(outside))}
    med = float(outside.median())
    faint_in = int((night[inw] > med + 1.0).sum())
    faint_out = int((outside > med + 1.0).sum())
    lim = v[(v.flag == "upper_limit") & (v.mag > med + 0.5)]
    lim_n = lim.assign(n=np.floor(lim.t_mjd)).groupby("n").size()
    lim_in = int(((lim_n.index > T2) & (lim_n.index <= T3)).sum())
    lim_out = int(len(lim_n) - lim_in)
    years_out = max((v.t_mjd.max() - v.t_mjd.min() - (T3 - T2)) / 365.25, 0.5)
    confirmed = faint_in >= 3 or (lim_in >= 5 and lim_out / years_out <= 1.0)
    return {"judged": True, "median_V": med, "nights_in": int(inw.sum()), "nights_out": int(len(outside)),
            "faint_nights_in": faint_in, "faint_nights_out": faint_out, "limits_in": lim_in, "limits_out": lim_out,
            "deepest_in": float(night[inw].max() - med) if inw.any() else np.nan, "confirmed": bool(confirmed),
            # the same rule applied to every other year of the record: how often would this star "confirm" by itself?
            "also_faint_elsewhere": bool(faint_out >= 3)}


def grade() -> None:
    t = pd.read_csv(WORK / "vet_targets.csv", dtype={"source_id": "int64"})
    st = pd.concat([pd.read_csv(f, dtype={"source_id": "int64"}) for f in RUNS.glob("vet_status_*.csv")]).drop_duplicates("source_id", keep="last")
    t = t.merge(st, on="source_id", how="left").fillna({"status": "not fetched"})
    rows = []
    for r in t.itertuples():
        f = RUNS / "asassn" / f"{r.source_id}.parquet"
        j = judge(pd.read_parquet(f)) if (r.status == "ok" and f.exists()) else {"judged": False}
        rows.append({"source_id": r.source_id, "arm": r.arm, "G": r.phot_g_mean_mag, "b": r.b, "status": r.status, **j})
    d = pd.DataFrame(rows)
    d["confirmed"] = d.get("confirmed", False).fillna(False).astype(bool)
    d.to_csv(WORK / "vet.csv", index=False)
    out: dict = {"status": d.groupby(["arm", "status"]).size().unstack(fill_value=0).to_dict("index")}
    for arm, x in d.groupby("arm"):
        j = x[x.judged]
        out[arm] = {"targets": int(len(x)), "judged": int(len(j)), "confirmed": int(j.confirmed.sum()),
                    "confirmed_and_quiet_elsewhere": int((j.confirmed & ~j.also_faint_elsewhere.fillna(False).astype(bool)).sum())}
    a, b = out.get("candidate", {}), out.get("control", {})
    if a.get("judged") and b.get("judged"):
        tab = [[a["confirmed"], a["judged"] - a["confirmed"]], [b["confirmed"], b["judged"] - b["confirmed"]]]
        p = float(sps.fisher_exact(tab, alternative="greater").pvalue)
        out["T4"] = {"fisher_p": p, "pass": bool(p < 0.001)}
    (WORK / "t4.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch(*(int(x) for x in sys.argv[2:4]))
    else:
        {"select": select, "grade": grade}[sys.argv[1]]()
