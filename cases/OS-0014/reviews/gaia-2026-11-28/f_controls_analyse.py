"""Referee: base rates in the larger control sample (b_controls_fetch.py). For each star: transits gained DR2->DR3 against the
median gain of its 30 nearest neighbours in the same sample. Writes controls_table.csv, prints the rates."""
import glob, sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 99); pd.set_option("display.max_rows", 300)
D = "cases/OS-0014/reviews/gaia-2026-11-28/"; SID = 6733428488637673984
def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
allf = []
for f3 in sorted(glob.glob(D + "controls/f*_dr3.csv")):
    f2 = f3.replace("_dr3", "_dr2")
    try: d3, d2 = pd.read_csv(f3), pd.read_csv(f2)
    except Exception: continue
    d2 = d2.add_prefix("dr2_")
    m = d3.merge(d2, left_on="source_id", right_on="dr2_source_id", how="left")
    m["same_id"] = m.dr2_source_id.notna()
    m["dr2_source_id"] = m.dr2_source_id.where(m.same_id, 0).astype("int64")   # same-id rows are exact (equal to source_id)
    m.loc[m.same_id, "dr2_source_id"] = m.loc[m.same_id, "source_id"]
    # DR3 stars with no same-id DR2 partner: nearest DR2 star within 1 arcsec and 0.5 mag
    miss = m.index[~m.same_id]
    if len(miss) and len(d2):
        tr = cKDTree(xyz(d2.dr2_ra.values, d2.dr2_dec.values)); dist, j = tr.query(xyz(m.loc[miss, "ra"].values, m.loc[miss, "dec"].values))
        okm = (np.degrees(dist) * 3600 < 1.0) & (np.abs(d2.dr2_phot_g_mean_mag.values[j] - m.loc[miss, "phot_g_mean_mag"].values) < 0.5)
        for c in d2.columns: m.loc[miss[okm], c] = d2[c].values[j[okm]]
    m["has_dr2"] = m.dr2_matched_observations.notna()
    m["field"] = f3.split("/")[-1][:3]
    m = m[m.has_dr2].copy()
    m["gain"] = m.matched_transits - m.dr2_matched_observations
    tr = cKDTree(xyz(m.ra.values, m.dec.values)); k = min(31, len(m)); dist, j = tr.query(xyz(m.ra.values, m.dec.values), k=k)
    g = m.gain.values[j[:, 1:]]
    m["exp_gain"] = np.median(g, axis=1); m["nn_radius_deg"] = np.degrees(dist[:, -1])
    allf.append(m)
a = pd.concat(allf, ignore_index=True)
a["deficit"] = a.exp_gain - a.gain; a["ratio"] = a.gain / a.exp_gain
a["dup3"] = a.duplicated_source.astype(str).str.lower().isin(["true", "1", "1.0"]); a["dup2"] = a.dr2_duplicated_source.astype(str).str.lower().isin(["true", "1", "1.0"])
a["cat"] = np.select([~a.dup2 & ~a.dup3, ~a.dup2 & a.dup3, a.dup2 & ~a.dup3], ["F->F", "F->T", "T->F"], "T->T")
a["phot_short"] = a.astrometric_n_obs_al - a.phot_g_n_obs          # AL CCD observations in astrometry not in the G mean
a["bp_short"] = a.matched_transits - a.phot_bp_n_obs
a["g_ccd_gain"] = a.phot_g_n_obs - a.dr2_phot_g_n_obs
a["vp_gain"] = a.visibility_periods_used - a.dr2_visibility_periods_used
a["dr2_source_id"] = a.dr2_source_id.astype("int64")   # ids stay integers (19 digits do not fit a float)
a.to_csv(D + "controls_table.csv", index=False)
t = a[a.source_id == SID].iloc[0]; c = a[a.source_id != SID]
print("fields:", a.field.nunique(), "stars with a DR2 partner:", len(a), "| same id:", int(a.same_id.sum()))
print("target row:", t[["gain", "exp_gain", "deficit", "ratio", "cat", "new_matched_transits", "matched_transits_removed", "phot_short", "bp_short", "g_ccd_gain", "vp_gain", "nn_radius_deg"]].to_dict())
print("\nper field: n, median gain, dup categories")
print(c.groupby("field").agg(n=("gain", "size"), med_gain=("gain", "median"), FT=("cat", lambda s: (s == "F->T").sum()), TT=("cat", lambda s: (s == "T->T").sum()), TF=("cat", lambda s: (s == "T->F").sum())).to_string())
print("\ncategory counts:", c.cat.value_counts().to_dict())
c = c[c.exp_gain >= 4]   # fields where a year added enough transits for the test to mean something
print("after requiring expected gain >= 4:", len(c), c.cat.value_counts().to_dict())
for name, s in [("all", c), ("F->F", c[c.cat == "F->F"]), ("F->T", c[c.cat == "F->T"]), ("T->T", c[c.cat == "T->T"]), ("T->F", c[c.cat == "T->F"]), ("any dup3", c[c.dup3])]:
    if len(s) == 0: print(name, "n=0"); continue
    print(f"{name:9s} n={len(s):6d}  ratio<=1/3: {int((s.ratio <= 1/3).sum()):4d} ({(s.ratio <= 1/3).mean():.4f})  deficit>=6: {int((s.deficit >= 6).sum()):4d} ({(s.deficit >= 6).mean():.4f})  "
          f"deficit>=3: {(s.deficit >= 3).mean():.4f}  deficit quantiles 5/25/50/75/95/99: {np.round(s.deficit.quantile([.05, .25, .5, .75, .95, .99]).values, 1)}")
ft = c[c.cat == "F->T"]
print("\nF->T stars: deficit distribution", ft.deficit.round().value_counts().sort_index().to_dict())
print("F->T stars: ratio quantiles", np.round(ft.ratio.quantile([.1, .25, .5, .75, .9]).values, 2))
print("\nnew_matched_transits == gain:", (c.new_matched_transits == c.gain).mean().round(4), "| new - removed == gain:", ((c.new_matched_transits - c.matched_transits_removed) == c.gain).mean().round(4),
      "| matched_transits_removed > 0:", (c.matched_transits_removed > 0).mean().round(4))
print("\nphot_short (astrometric_n_obs_al - phot_g_n_obs): target", t.phot_short, "| controls quantiles 5/25/50/75/95/99:", c.phot_short.quantile([.05, .25, .5, .75, .95, .99]).values,
      "| frac >= target:", (c.phot_short >= t.phot_short).mean().round(4))
f0 = c[(c.field == "f00")]
print("   same, target field only: quantiles", f0.phot_short.quantile([.05, .25, .5, .75, .95, .99]).values, "frac >= target:", (f0.phot_short >= t.phot_short).mean().round(4), "n", len(f0))
print("bp_short (matched_transits - phot_bp_n_obs): target", t.bp_short, "| controls", c.bp_short.quantile([.05, .25, .5, .75, .95, .99]).values, "frac >= target:", (c.bp_short >= t.bp_short).mean().round(4))
print("G CCD obs gained per transit gained: target", t.g_ccd_gain / t.gain, "| controls", (c.g_ccd_gain / c.gain.replace(0, np.nan)).quantile([.01, .05, .25, .5, .75, .95]).round(2).values)
print("vp_gain - (gain-based)? target vp_gain", t.vp_gain, "| target-field controls vp_gain", f0.vp_gain.value_counts().sort_index().to_dict())
print("\nstars with ratio<=1/3 and expected>=6 (the target's kind of deficit):")
w = c[(c.ratio <= 1/3) & (c.exp_gain >= 6)]
print(w[["field", "source_id", "phot_g_mean_mag", "gain", "exp_gain", "cat", "same_id", "ruwe", "ipd_frac_multi_peak", "phot_variable_flag", "new_matched_transits", "matched_transits_removed", "pm", "phot_short", "vp_gain"]].to_string())
