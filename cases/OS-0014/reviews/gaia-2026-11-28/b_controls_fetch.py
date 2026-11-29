"""Referee: a larger, different control sample. 16 cones of 1 deg radius over the sky, every star with DR3 G 11.5-13.5,
DR2 and DR3 bookkeeping columns. Sequential, one query per release per cone, to the ARI mirror via oddsky.data.gaia.adql."""
import time, sys
from pathlib import Path
import pandas as pd
from oddsky.data import gaia
OUT = Path("cases/OS-0014/reviews/gaia-2026-11-28/controls"); OUT.mkdir(parents=True, exist_ok=True)
FIELDS = [(278.27585, -36.12034), (280, -30), (100, 10), (60, 40), (200, -50), (150, -55), (300, 30), (20, 60), (240, -40),
          (330, 50), (120, -30), (255, -20), (290, -10), (185, 25), (45, -20), (10, -70), (220, 10),
          # second batch, low latitude, to find more stars with duplicated_source true
          (285, -20), (265, -45), (275, -42), (283, -39), (272, -33), (292, -25), (90, 25), (110, -15), (135, -45), (250, -50), (310, 40), (0, 60),
          (75, 35), (160, -60), (230, -55), (305, 15)]
R = 1.0
for i, (ra, dec) in enumerate(FIELDS):
    f3, f2 = OUT / f"f{i:02d}_dr3.csv", OUT / f"f{i:02d}_dr2.csv"
    cone = f"1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra},{dec},{R}))"
    try:
        if not f3.exists():
            d3 = gaia.adql("SELECT source_id, ra, dec, phot_g_mean_mag, phot_g_n_obs, phot_bp_n_obs, phot_rp_n_obs, matched_transits, new_matched_transits, "
                           "matched_transits_removed, astrometric_matched_transits, astrometric_n_obs_al, astrometric_n_good_obs_al, visibility_periods_used, "
                           "duplicated_source, ruwe, ipd_frac_multi_peak, ipd_frac_odd_win, phot_variable_flag, pm "
                           f"FROM gaiadr3.gaia_source WHERE {cone} AND phot_g_mean_mag BETWEEN 11.5 AND 13.5", timeout=600)
            d3.to_csv(f3, index=False); time.sleep(2)
        if not f2.exists() and i < 2:   # DR2 cones take ~4 min each at the mirror: after two fields, DR2 rows are fetched by id only where needed (b3_dr2_by_id.py)
            d2 = gaia.adql("SELECT source_id, ra, dec, phot_g_mean_mag, phot_g_n_obs, phot_bp_n_obs, matched_observations, astrometric_matched_observations, "
                           "astrometric_n_obs_al, visibility_periods_used, duplicated_source "
                           f"FROM gaiadr2.gaia_source WHERE {cone} AND phot_g_mean_mag BETWEEN 11.2 AND 13.8", timeout=600)
            d2.to_csv(f2, index=False); time.sleep(2)
        print(i, ra, dec, len(pd.read_csv(f3)), len(pd.read_csv(f2)) if f2.exists() else "dr2 by id", flush=True)
    except Exception as e:
        print(i, ra, dec, "UNAVAILABLE", repr(e)[:300], flush=True)
