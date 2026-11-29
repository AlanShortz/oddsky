"""H-0021 step 9: the stars the DR4 forecast is about (predictions/dr4_targets.csv). Run once, before sealing.

Four arms, each a seeded random draw of up to 300 from clean primary stars that DR3 did NOT flag as variable (so no
light curve of them is public before DR4), with 0.5 < BP-RP < 2.0 (outside it the calibration is not resolved; see
README). "Changed" means |z| > 5 and |r| > 5 mmag. A star whose mean changed by r between nested intervals must scatter
by at least A_min = |r| / sqrt((n3-n2)/n2); q = r / (A sqrt((n3-n2)/n2)) is the change as a fraction of what the star's
own scatter A allows.

    slow        changed, 0.6 <= |q| <= 1.2: most of the star's variability is one move between the two intervals
    fast        changed, |q| < 0.5: the means differ by little more than independent variations make them (all 270)
    impossible  changed, A < 0.7 A_min: the catalogue difference cannot be a nested mean of this star's brightness
    control     |z| < 1

    uv run python hunts/H-0021/scripts/09_forecast_targets.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
N, SEED = 300, 21


def main() -> None:
    s = pd.read_parquet(HERE / "work" / "stars.parquet")
    p = s[s.primary & (s.phot_variable_flag != "VARIABLE") & s.bp_rp.between(0.5, 2.0) & np.isfinite(s.z)].copy()
    n2, n3 = p.dr2_phot_g_n_obs.astype(float), p.phot_g_n_obs.astype(float)
    p["a_obs"] = np.sqrt(np.clip(p.s3 ** 2 - p.sigma_phot ** 2, 0, None))
    p["a_min"] = p.r.abs() / np.sqrt((n3 - n2) / n2)
    big = (p.z.abs() > 5) & (p.r.abs() > 0.005)
    arms = {"slow": p[big & (p.a_obs >= 0.7 * p.a_min) & p.q.abs().between(0.6, 1.2)],
            "fast": p[big & (p.a_obs >= 0.7 * p.a_min) & (p.q.abs() < 0.5)],
            "impossible": p[big & (p.a_obs < 0.7 * p.a_min)], "control": p[p.z.abs() < 1]}
    counts = {k: int(len(v)) for k, v in arms.items()}
    out = pd.concat([v.sample(min(N, len(v)), random_state=SEED).assign(arm=k) for k, v in arms.items()])
    cols = ["source_id", "arm", "ra", "dec", "phot_g_mean_mag", "bp_rp", "r", "z", "q", "s3", "sigma_phot", "a_obs", "a_min",
            "phot_g_n_obs", "dr2_phot_g_n_obs"]
    out[cols].sort_values(["arm", "source_id"]).to_csv(HERE / "predictions" / "dr4_targets.csv", index=False)
    summary = {"population": int(len(p)), "arm_populations": counts,
               "drawn": out.arm.value_counts().to_dict(),
               "changed": int(big.sum()), "changed_and_possible": int((big & (p.a_obs >= 0.7 * p.a_min)).sum()),
               "median_abs_r_mmag": {k: 1e3 * float(out[out.arm == k].r.abs().median()) for k in arms},
               "median_abs_q": {k: float(out[out.arm == k].q.abs().median()) for k in arms},
               "frac_r_positive": {k: float((out[out.arm == k].r > 0).mean()) for k in arms}}
    (HERE / "work" / "forecast_targets.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
