"""H-0021 step 8 (exploratory): do the stars with OS-0014's catalogue signature show anything from the ground?

The signature: at least 5 fewer matched transits gained between DR2 and DR3 than the 30 nearest stars, the duplicate
flag turned on between the releases, RUWE and image flags clean, mean G unchanged (|r| < 0.02). For each, ASAS-SN V in
the added year (MJD 57531-57901) against the same star before it.

    uv run python hunts/H-0021/scripts/08_vet_missing.py      # work/missing_vetted.csv

`deep` = nights in the added year more than 1 mag fainter than the star's own median, or where ASAS-SN did not detect a
star it normally detects. A star with no ASAS-SN light curve is `empty` or `unavailable`, not "nothing seen".
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
T2, T3 = 57531.0, 57901.0


def main() -> None:
    from oddsky.data import asassn

    c = pd.read_csv(WORK / "missing_transits.csv", dtype={"source_id": "int64"})
    like = c[(c.duplicated_source & ~c.dr2_duplicated_source) & (c.ruwe < 1.4) & (c.ipd_frac_multi_peak <= 2) & (c.r.abs() < 0.02)]
    rows = []
    cache = WORK / "asassn_missing"
    cache.mkdir(exist_ok=True)
    for s in like.itertuples():
        f = cache / f"{s.source_id}.parquet"
        if f.exists():
            df, status = pd.read_parquet(f), "ok"
        else:
            df, prov = asassn.lightcurve(s.ra, s.dec, 5.0)
            status = "empty" if (prov.status == "unavailable" and any("NoneType" in n for n in prov.notes)) else prov.status
            if status == "ok":
                df.to_parquet(f, index=False)
        row = {"source_id": s.source_id, "G": s.phot_g_mean_mag, "deficit": s.deficit, "added": s.added,
               "local_median": s.local_median, "status": status}
        if status == "ok":
            v = df[df.band == "V"]
            good = v[v.flag == ""]
            lim = v[v.flag == "upper_limit"]
            night = good.assign(n=np.floor(good.t_mjd)).groupby("n").mag.median()
            med = night.median() if len(night) else np.nan
            inw = night[(night.index > T2) & (night.index <= T3)]
            out = night[(night.index <= T2) | (night.index > T3)]
            lim_in = lim[(lim.t_mjd > T2) & (lim.t_mjd <= T3)]
            # an upper limit says something only if it is brighter-limited than... it is fainter than the star's median
            row.update({"nights_in": int(len(inw)), "nights_out": int(len(out)), "median_V": float(med),
                        "faint_nights_in": int((inw > med + 1.0).sum()), "faint_nights_out": int((out > med + 1.0).sum()),
                        "limits_in": int(len(lim_in)), "limits_total": int(len(lim)),
                        "median_shift_in_mmag": 1e3 * float(inw.median() - out.median()) if len(inw) and len(out) else np.nan})
            row["deep"] = bool(row["faint_nights_in"] >= 2 or (row["limits_in"] >= 3 and row["limits_in"] > 3 * max(1, row["limits_total"] - row["limits_in"]) * (T3 - T2) / 2200.0))
        rows.append(row)
        print(row, flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(WORK / "missing_vetted.csv", index=False)
    print(d.status.value_counts().to_dict(), "| deep:", int(d.get("deep", pd.Series(dtype=bool)).fillna(False).sum()))


if __name__ == "__main__":
    main()
