"""Referee: the target's full DR2/DR3 bookkeeping rows and every source near it. Mirror (ARI) via oddsky.data.gaia.adql."""
import pandas as pd, time
from oddsky.data import gaia
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 99); pd.set_option("display.max_rows", 200)
SID, RA, DEC = 6733428488637673984, 278.27585, -36.12034
OUT = "cases/OS-0014/reviews/gaia-2026-11-28/"
d3 = gaia.adql(f"SELECT * FROM gaiadr3.gaia_source WHERE source_id={SID}")
print(d3.attrs.get("archive")); d3.T.to_csv(OUT + "target_dr3_row.csv"); time.sleep(1)
d2 = gaia.adql(f"SELECT * FROM gaiadr2.gaia_source WHERE source_id={SID}"); d2.T.to_csv(OUT + "target_dr2_row.csv"); time.sleep(1)
keys3 = [c for c in d3.columns if any(k in c for k in ("matched", "visib", "dupl", "n_obs", "ipd_", "ruwe", "astrometric_", "phot_g_", "phot_bp_n", "phot_rp_n", "phot_proc", "rv_", "radial", "pm", "parallax", "ref_epoch", "phot_bp_rp_excess", "non_single", "solution_id"))]
print("DR3\n", d3[keys3].T.to_string())
keys2 = [c for c in d2.columns if any(k in c for k in ("matched", "visib", "dupl", "n_obs", "astrometric_", "phot_g_", "phot_bp_n", "phot_rp_n", "phot_proc", "radial", "pm", "parallax", "phot_bp_rp_excess"))]
print("DR2\n", d2[keys2].T.to_string())
for sch, extra in (("gaiadr3", "matched_transits, new_matched_transits, matched_transits_removed, visibility_periods_used, ipd_frac_multi_peak"), ("gaiadr2", "matched_observations, visibility_periods_used")):
    time.sleep(1)
    n = gaia.adql(f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_g_n_obs, duplicated_source, astrometric_params_solved, {extra}, "
                  f"DISTANCE(POINT('ICRS',{RA},{DEC}), POINT('ICRS',ra,dec))*3600 AS sep FROM {sch}.gaia_source "
                  f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    n = n.sort_values("sep"); n.to_csv(OUT + f"near15_{sch}.csv", index=False); print(sch, "within 15 arcsec\n", n.to_string())
time.sleep(1)
try:
    nb = gaia.adql(f"SELECT * FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id={SID} OR dr2_source_id={SID}")
    print("dr2_neighbourhood\n", nb.to_string())
except Exception as e:
    print("dr2_neighbourhood unavailable:", e)
