"""H-0024 step 3b (test T3): of stars known to have been deep in a minimum during the DR3 cycle, how many does the
transit count give away?

    uv run python hunts/H-0024/scripts/03_efficiency.py fetch    # ASAS-SN V for the H-0004 calibration stars (R CrB, dLHdC)
    uv run python hunts/H-0024/scripts/03_efficiency.py grade    # work/t3.json, work/t3_stars.csv  (needs work/watch.parquet)

"Deep" for a calibration star: at least three nights between MJD 57531 and 57901 more than 2.5 mag below its own
maximum (the 5th percentile of its nightly V), or at least five non-detections there with limits fainter than 2.5 mag
below maximum. Decided from ASAS-SN alone, before looking at the star's transit counts.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
WORK = HERE / "work"
RUNS = Path.home() / "oddsky-runs" / "h0024" / "asassn_cal"
T2, T3 = 57531.0, 57901.0


def fetch() -> None:
    from oddsky.data import asassn

    cal = pd.read_csv(ROOT / "hunts" / "H-0004" / "calibration.csv")
    RUNS.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in cal.itertuples():
        f = RUNS / f"{r.id}.parquet"
        if f.exists():
            rows.append({"id": r.id, "status": "ok"})
            continue
        df, prov = asassn.lightcurve(r.ra, r.dec, 8.0)
        st = "empty" if (prov.status == "unavailable" and any("NoneType" in n for n in prov.notes)) else prov.status
        if st == "ok":
            df.to_parquet(f, index=False)
        rows.append({"id": r.id, "status": st})
        print(r.id, st, len(df), flush=True)
    pd.DataFrame(rows).to_csv(WORK / "t3_fetch_status.csv", index=False)


def deep(df: pd.DataFrame) -> dict:
    v = df[df.band == "V"]
    good = v[v.flag == ""]
    night = good.assign(n=np.floor(good.t_mjd)).groupby("n").mag.median()
    if len(night) < 30:
        return {"judged": False}
    vmax = float(night.quantile(0.05))
    inw = (night.index > T2) & (night.index <= T3)
    lim = v[(v.flag == "upper_limit") & (v.mag > vmax + 2.5) & (v.t_mjd > T2) & (v.t_mjd <= T3)]
    n_lim = int(lim.assign(n=np.floor(lim.t_mjd)).n.nunique())
    n_deep = int((night[inw] > vmax + 2.5).sum())
    return {"judged": bool(inw.sum() + n_lim >= 5), "V_max": vmax, "nights_in": int(inw.sum()), "deep_nights_in": n_deep,
            "deep_limits_in": n_lim, "deepest_in": float(night[inw].max() - vmax) if inw.any() else np.nan,
            "deep": bool(n_deep >= 3 or n_lim >= 5)}


def grade() -> None:
    cal = pd.read_csv(ROOT / "hunts" / "H-0004" / "calibration.csv")
    wid = pd.read_csv(WORK / "watch_ids.csv", dtype={"source_id": "int64"})
    w = pd.read_parquet(WORK / "watch.parquet")
    keep = ["source_id", "phot_g_mean_mag", "b", "new_matched_transits", "expected", "spread", "ratio", "short", "n_neighbours",
            "matched_transits_removed", "duplicated_source", "is_candidate"]
    w = w[keep].merge(wid, on="source_id")
    out: dict = {}
    # the control
    o = w[w.list == "os0014"]
    out["T1_os0014"] = ({**o.drop(columns=["list", "name"]).iloc[0].to_dict(), "source_id": int(o.source_id.iloc[0])}
                        if len(o) else {"found_in_table": False})
    out["T1_pass"] = bool(len(o) and bool(o.is_candidate.iloc[0]))
    # long-period variables with a G range above 3 mag: they kept their transits; how many look short anyway?
    lpv = w[w.list == "lpv"]
    el = lpv[np.isfinite(lpv.expected) & (lpv.expected >= 6) & (lpv.matched_transits_removed == 0) & lpv.phot_g_mean_mag.between(9, 16)]
    out["lpv"] = {"listed": int((wid.list == "lpv").sum()), "in_table": int(len(lpv)), "eligible": int(len(el)),
                  "candidates": int(el.is_candidate.sum()), "fraction": float(el.is_candidate.mean()) if len(el) else None,
                  "median_ratio": float(el.ratio.median()) if len(el) else None,
                  "with_transits_removed": int((lpv.matched_transits_removed > 0).sum()),
                  "duplicated": int(lpv.duplicated_source.sum())}
    # calibration stars: deep or not from ASAS-SN alone, then their statistic
    rows, ids = [], []
    for r in cal.itertuples():
        f = RUNS / f"{r.id}.parquet"
        j = deep(pd.read_parquet(f)) if f.exists() else {"judged": False}
        m = w[w.name == r.name]
        g = m.iloc[0].to_dict() if len(m) else {}
        if len(m):
            g["source_id"] = int(m.source_id.iloc[0])     # a row taken as a Series turns int64 into float64: take the id from its column
        ids.append(g.get("source_id"))
        rows.append({"id": r.id, "name": r.name, "cls": r.cls, "has_asassn": f.exists(), **j,
                     **{k: g.get(k) for k in ("phot_g_mean_mag", "new_matched_transits", "expected", "ratio",
                                              "matched_transits_removed", "duplicated_source", "is_candidate")}})
    t = pd.DataFrame(rows)
    # Ids are kept out of the list of dicts: a column of integers and Nones becomes float64 on construction and rounds
    # 19 digits before any cast can save them. (This script did exactly that, twice, and `oddsky doctor` caught both.)
    t["source_id"] = pd.array(ids, dtype="Int64")
    t.to_csv(WORK / "t3_stars.csv", index=False)
    j = t[t.judged.fillna(False).astype(bool) & t.expected.notna() & (t.expected >= 6) & (t.matched_transits_removed == 0)]
    dp, sh = j[j.deep.astype(bool)], j[~j.deep.astype(bool)]
    out["calibration"] = {"stars": int(len(t)), "with_asassn": int(t.has_asassn.sum()), "judged_and_eligible": int(len(j)),
                          "deep_in_window": int(len(dp)), "deep_and_candidate": int(dp.is_candidate.astype(bool).sum()),
                          "deep_median_ratio": float(dp.ratio.median()) if len(dp) else None,
                          "not_deep": int(len(sh)), "not_deep_and_candidate": int(sh.is_candidate.astype(bool).sum()),
                          "not_deep_median_ratio": float(sh.ratio.median()) if len(sh) else None,
                          "deep_with_transits_removed": int((t[t.deep.fillna(False).astype(bool)].matched_transits_removed > 0).sum())}
    (WORK / "t3.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    {"fetch": fetch, "grade": grade}[sys.argv[1]]()
