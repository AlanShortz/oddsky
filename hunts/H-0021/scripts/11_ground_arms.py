"""H-0021 step 11 (test T5, amendment 5): ASAS-SN on the forecast's own arms, stars DR3 did not flag as variable.

    uv run python hunts/H-0021/scripts/11_ground_arms.py fetch [worker of]   # work/asassn/<id>.parquet; resumable
    uv run python hunts/H-0021/scripts/11_ground_arms.py grade                # work/t5.json, work/t5_stars.csv

Same reduction and the same usable rule as T3 (imported from 04_ground.py).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
spec = importlib.util.spec_from_file_location("ground04", HERE / "scripts" / "04_ground.py")
g04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g04)
MIN_USABLE = 40
BARS = {"T5a": 0.75, "T5b": 0.62, "T5c": 0.15, "T5d": 0.10}


def targets() -> pd.DataFrame:
    t = pd.read_csv(HERE / "predictions" / "dr4_targets.csv", dtype={"source_id": "int64"})
    t["sub"] = t.arm
    t.loc[(t.arm == "slow") & (t.q.abs() < 1.0), "sub"] = "slow_core"
    t.loc[(t.arm == "slow") & (t.q.abs() >= 1.0), "sub"] = "slow_edge"
    ctl = t[t.arm == "control"].sort_values("source_id").head(100)
    t = pd.concat([t[t.arm != "control"], ctl])
    # interleave the arms (by source id within each), so that the fetch fills them evenly and any prefix is balanced
    t["rank"] = t.groupby("sub").source_id.rank(method="first")
    return t.sort_values(["rank", "sub"]).drop(columns="rank").reset_index(drop=True)


def fetch(worker: int = 0, of: int = 1) -> None:
    from oddsky.data import asassn

    t = targets()
    out = WORK / "asassn"
    out.mkdir(exist_ok=True)
    status_f = WORK / f"t5_fetch_status_{worker}.csv"
    rows = pd.read_csv(status_f, dtype={"source_id": "int64"}).to_dict("records") if status_f.exists() else []
    rows = [r for r in rows if r["status"] != "unavailable"]
    done = {r["source_id"] for r in rows}
    for f in WORK.glob("t5_fetch_status_*.csv"):        # what any worker has already settled
        o = pd.read_csv(f, dtype={"source_id": "int64"})
        done |= set(o[o.status != "unavailable"].source_id)
    for k, r in enumerate(t.itertuples()):
        if k % of != worker or r.source_id in done:
            continue
        df, prov = asassn.lightcurve(r.ra, r.dec, 5.0)
        st = prov.status
        if st == "unavailable" and any("NoneType" in n for n in prov.notes):
            st = "empty"   # the client returns None when no catalogued source lies in the cone
        if st == "ok":
            df.to_parquet(out / f"{r.source_id}.parquet", index=False)
        rows.append({"source_id": r.source_id, "status": st})
        pd.DataFrame(rows).to_csv(status_f, index=False)
        print(k, r.source_id, r.sub, st, len(df), flush=True)


def grade() -> None:
    t = targets()
    st = pd.concat([pd.read_csv(f, dtype={"source_id": "int64"}) for f in WORK.glob("t5_fetch_status_*.csv")])
    t = t.merge(st.drop_duplicates("source_id", keep="last"), on="source_id", how="left").fillna({"status": "not fetched"})
    rows = []
    for r in t.itertuples():
        f = WORK / "asassn" / f"{r.source_id}.parquet"
        g = g04.ground_difference(pd.read_parquet(f)) if (r.status == "ok" and f.exists()) else None
        rows.append({"source_id": r.source_id, "sub": r.sub, "G": r.phot_g_mean_mag, "r": r.r, "z": r.z, "q": r.q,
                     "status": r.status, **(g or {"r_ground": np.nan, "se_ground": np.nan, "nights": 0, "cameras": 0})})
    d = pd.DataFrame(rows)
    d["usable"] = d.se_ground < 0.4 * d.r.abs()
    d["agree"] = np.sign(d.r_ground) == np.sign(d.r)
    d.to_csv(WORK / "t5_stars.csv", index=False)
    out: dict = {"fetch_status": d.groupby(["sub", "status"]).size().unstack(fill_value=0).to_dict("index"), "arms": {}}
    for sub, x in d.groupby("sub"):
        u = x[x.usable]
        a = {"targets": int(len(x)), "with_ground_value": int(x.r_ground.notna().sum()), "usable": int(len(u))}
        if sub == "control":
            v = x[x.r_ground.notna()]
            a.update({"median_r_ground_mmag": 1e3 * float(v.r_ground.median()), "frac_positive": float((v.r_ground > 0).mean()),
                      "robust_std_r_ground_mmag": 1e3 * float(1.4826 * np.median(np.abs(v.r_ground - v.r_ground.median())))})
        elif len(u):
            k = int(u.agree.sum())
            lo, hi = sps.binomtest(k, len(u)).proportion_ci(0.90)
            a.update({"agree": k, "sign_agreement": k / len(u), "agreement_90pct": [float(lo), float(hi)],
                      "median_ground_over_gaia": float(np.median(u.r_ground / u.r)),
                      "spearman": float(sps.spearmanr(u.r, u.r_ground).statistic) if len(u) > 5 else None,
                      "median_abs_r_mmag": 1e3 * float(u.r.abs().median()), "median_se_ground_mmag": 1e3 * float(u.se_ground.median()),
                      "frac_r_positive": float((u.r > 0).mean())})
        out["arms"][sub] = a
    A = out["arms"]

    def agr(k: str) -> float | None:
        return A[k]["sign_agreement"] if A.get(k, {}).get("usable", 0) >= MIN_USABLE else None

    sc, im, fa = agr("slow_core"), agr("impossible"), agr("fast")
    out["tests"] = {
        "T5a": {"bar": f">= {BARS['T5a']}", "observed": sc, "verdict": "not tested" if sc is None else "pass" if sc >= BARS["T5a"] else "fail"},
        "T5b": {"bar": f"<= {BARS['T5b']}", "observed": im, "verdict": "not tested" if im is None else "pass" if im <= BARS["T5b"] else "fail"},
        "T5c": {"bar": f">= {BARS['T5c']}", "observed": None if None in (sc, im) else sc - im,
                "verdict": "not tested" if None in (sc, im) else "pass" if sc - im >= BARS["T5c"] else "fail"},
        "T5d": {"bar": f">= {BARS['T5d']}", "observed": None if None in (sc, fa) else sc - fa,
                "verdict": "not tested" if None in (sc, fa) else "pass" if sc - fa >= BARS["T5d"] else "fail"}}
    (WORK / "t5.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch(*(int(a) for a in sys.argv[2:4]))
    else:
        grade()
