"""H-0021 step 7 (exploratory, not preregistered): the transits that are not there.

OS-0014 vanished for three months in 2017. Gaia DR3 holds no light curve for it, but the catalogues count the transits
matched to each source, and between DR2 and DR3 the star gained 3 where its neighbours gained 9
(scripts/os0014_gaia_bookkeeping.py). This script asks the same of every star in the H-0021 sample: who gained far fewer
matched transits in the added year than the stars around them?

    uv run python hunts/H-0021/scripts/07_missing_transits.py     # work/missing_transits.json, work/missing_transits.csv

A deficit is not a dimming. A star can lose transits to a neighbour, to a changed cross-match, to its own motion. What
this measures first is how often that happens to an ordinary star: the false-alarm rate of the method. Candidates are
listed for a look at ground-based photometry, nothing more.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
K, DEFICIT, MAX_LOCAL_SCATTER = 30, 5, 1.5


def main() -> None:
    s = pd.read_parquet(WORK / "stars.parquet")
    s = s[s.phot_g_mean_mag.between(11, 15) & s.dr2_matched_observations.notna() & s.matched_transits.notna()].copy()
    s["added"] = s.matched_transits - s.dr2_matched_observations
    s["local_median"] = np.nan
    s["local_scatter"] = np.nan
    for _, g in s.groupby("pixel"):
        if len(g) <= K:
            continue
        x = np.column_stack([(g.ra - g.ra.mean()) * np.cos(np.radians(g.dec.mean())), g.dec - g.dec.mean()])
        _, idx = cKDTree(x).query(x, k=K + 1)
        nb = g.added.to_numpy()[idx[:, 1:]]                 # the K nearest other stars
        med = np.median(nb, axis=1)
        s.loc[g.index, "local_median"] = med
        s.loc[g.index, "local_scatter"] = 1.4826 * np.median(np.abs(nb - med[:, None]), axis=1)
    s = s[np.isfinite(s.local_median)]
    s["deficit"] = s.added - s.local_median
    quiet_field = s.local_scatter <= MAX_LOCAL_SCATTER
    dup_on = s.duplicated_source & ~s.dr2_duplicated_source
    out = {"stars": int(len(s)), "in_fields_with_even_coverage": int(quiet_field.sum()),
           "median_added": float(s.added.median()),
           "deficit_distribution": {str(k): int(v) for k, v in s[quiet_field].deficit.round().clip(-12, 6).value_counts().sort_index().items()},
           "duplicate_flag_turned_on": int(dup_on.sum()), "duplicate_flag_turned_on_fraction": float(dup_on.mean())}
    cand = s[quiet_field & (s.deficit <= -DEFICIT)]
    clean = cand[cand.clean]
    out["candidates_deficit_ge_5"] = int(len(cand))
    out["rate_per_million"] = 1e6 * len(cand) / max(int(quiet_field.sum()), 1)
    out["of_which_clean"] = int(len(clean))
    out["of_which_duplicate_flag_turned_on"] = int((cand.duplicated_source & ~cand.dr2_duplicated_source).sum())
    out["of_which_dr3_variable"] = int((cand.phot_variable_flag == "VARIABLE").sum())
    out["of_which_ruwe_gt_1.4"] = int((cand.ruwe > 1.4).sum())
    out["of_which_multi_peak_gt_2"] = int((cand.ipd_frac_multi_peak > 2).sum())
    # OS-0014's own signature: deficit of 6, duplicate flag turned on, clean otherwise, mean magnitude unchanged
    like = cand[(cand.duplicated_source & ~cand.dr2_duplicated_source) & (cand.ruwe < 1.4) & (cand.ipd_frac_multi_peak <= 2) & (cand.r.abs() < 0.02)]
    out["with_os0014_signature"] = int(len(like))
    cols = ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "added", "local_median", "local_scatter", "deficit", "r", "z",
            "ruwe", "ipd_frac_multi_peak", "duplicated_source", "dr2_duplicated_source", "phot_variable_flag", "clean",
            "phot_g_n_obs", "dr2_phot_g_n_obs"]
    cand.sort_values("deficit")[cols].to_csv(WORK / "missing_transits.csv", index=False)
    (WORK / "missing_transits.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
