"""H-0024 step 3a (for test T3): the stars whose deficit statistic is wanted whether or not they are candidates.

    uv run python hunts/H-0024/scripts/03_watchlist.py     # work/watch_ids.csv

- OS-0014 (T1).
- DR3 long-period variables with a G range above 3 mag (work/lpv_range_gt3.csv, from gaiadr3.vari_summary on a mirror).
- The R CrB and related stars of the H-0004 calibration list, matched to Gaia DR3 within 2 arcsec (brightest match).
"""

from pathlib import Path

import pandas as pd

from oddsky.data import gaia

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


def main() -> None:
    rows = [{"source_id": 6733428488637673984, "list": "os0014", "name": "OS-0014"}]
    lpv = pd.read_csv(HERE / "work" / "lpv_range_gt3.csv", dtype={"source_id": "int64"})
    rows += [{"source_id": int(s), "list": "lpv", "name": ""} for s in lpv.source_id]
    cal = pd.read_csv(ROOT / "hunts" / "H-0004" / "calibration.csv")
    unmatched = 0
    for r in cal.itertuples():
        d = gaia.adql(f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS',{r.ra},{r.dec}), POINT('ICRS',ra,dec))*3600 AS sep "
                      f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{r.ra},{r.dec},{2 / 3600}))")
        if d.empty:
            unmatched += 1
            continue
        # the id is taken from its own column: a row pulled out as a Series turns int64 into float64 and rounds it
        # (the first version did that, and none of the 73 calibration stars then matched the catalogue)
        best_id = int(d.sort_values("phot_g_mean_mag").source_id.iloc[0])
        rows.append({"source_id": best_id, "list": f"cal_{r.cls}", "name": r.name})
    out = pd.DataFrame(rows).drop_duplicates("source_id").astype({"source_id": "int64"})
    out.to_csv(HERE / "work" / "watch_ids.csv", index=False)
    print(out.list.value_counts().to_dict(), "| calibration stars with no Gaia match within 2 arcsec:", unmatched)


if __name__ == "__main__":
    main()
