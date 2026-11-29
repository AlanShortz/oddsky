"""Referee: base rates over all control fields using DR3 columns only. Proxy for 'transits gained since DR2' is
new_matched_transits (transits newly incorporated into the source in the DR3 cycle); it is validated against the true
DR3-DR2 difference in the two fields that have DR2 rows (f_controls_analyse.py -> controls_table.csv).
Writes controls_dr3only.csv and ids_for_dr2.txt (stars whose DR2 row is then fetched by id)."""
import glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 99); pd.set_option("display.max_rows", 400)
D = "cases/OS-0014/reviews/gaia-2026-11-28/"; SID = 6733428488637673984
def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
fr = []
for f3 in sorted(glob.glob(D + "controls/f*_dr3.csv")):
    m = pd.read_csv(f3); m["field"] = f3.split("/")[-1][:3]
    m["new"] = m.new_matched_transits
    tr = cKDTree(xyz(m.ra.values, m.dec.values)); dist, j = tr.query(xyz(m.ra.values, m.dec.values), k=min(31, len(m)))
    m["exp_new"] = np.median(m.new.values[j[:, 1:]], axis=1); m["nn_radius_deg"] = np.degrees(dist[:, -1])
    fr.append(m)
a = pd.concat(fr, ignore_index=True)
a["deficit"] = a.exp_new - a.new; a["ratio"] = a.new / a.exp_new
a["dup3"] = a.duplicated_source.astype(str).str.lower().isin(["true", "1", "1.0"])
a["phot_short"] = a.astrometric_n_obs_al - a.phot_g_n_obs
a.to_csv(D + "controls_dr3only.csv", index=False)
t = a[a.source_id == SID].iloc[0]; c = a[(a.source_id != SID)]
print("fields", a.field.nunique(), "stars", len(c), "| target: new", t.new, "expected", t.exp_new, "deficit", t.deficit, "ratio", round(t.ratio, 3))
print(c.groupby("field").agg(n=("new", "size"), med_new=("new", "median"), dup3=("dup3", "sum"), nn_r=("nn_radius_deg", "median"), big=("deficit", lambda s: int((s >= 5).sum()))).to_string())
c = c[c.exp_new >= 6]
print("\nwith expected >= 6 (a deficit like the target's is possible):", len(c), "stars in", c.field.nunique(), "fields; dup3 true:", int(c.dup3.sum()), f"({c.dup3.mean():.5f})")
for name, s in [("all", c), ("dup3 false", c[~c.dup3]), ("dup3 true", c[c.dup3])]:
    print(f"{name:11s} n={len(s):6d}  ratio<=1/3: {int((s.ratio <= 1/3).sum()):4d} ({(s.ratio <= 1/3).mean():.5f})  ratio<=0.375 (target): {int((s.ratio <= 0.375).sum()):4d} ({(s.ratio <= 0.375).mean():.5f})  "
          f"deficit>=5: {int((s.deficit >= 5).sum()):4d} ({(s.deficit >= 5).mean():.5f})  deficit>=3: {(s.deficit >= 3).mean():.4f}")
d = c[c.dup3]
print("\ndup3-true stars: deficit distribution", d.deficit.round().value_counts().sort_index().to_dict())
print("dup3-true stars: ratio quantiles 10/25/50/75/90:", np.round(d.ratio.quantile([.1, .25, .5, .75, .9]).values, 2))
print("dup3-false stars: deficit quantiles 1/5/50/95/99/99.9:", np.round(c[~c.dup3].deficit.quantile([.01, .05, .5, .95, .99, .999]).values, 1))
w = c[(c.ratio <= 0.375) | c.dup3]
print("\nevery star with ratio <= 0.375, or dup3 true:")
print(w[["field", "source_id", "phot_g_mean_mag", "new", "exp_new", "matched_transits", "matched_transits_removed", "visibility_periods_used", "dup3", "ruwe", "ipd_frac_multi_peak", "phot_variable_flag", "pm", "phot_short", "ratio"]].sort_values(["dup3", "ratio"]).round(3).to_string())
ids = sorted(set(w.source_id.astype("int64")) | {SID})
open(D + "ids_for_dr2.txt", "w").write("\n".join(str(i) for i in ids) + "\n"); print(len(ids), "ids for the DR2 lookup")
# validation of the proxy where DR2 rows exist
try:
    v = pd.read_csv(D + "controls_table.csv")
    print("\nproxy check (fields with DR2 cones): new_matched_transits == DR3-DR2 gain in", round((v.new_matched_transits == v.gain).mean(), 4), "of", len(v),
          "; |difference| <= 1 in", round(((v.new_matched_transits - v.gain).abs() <= 1).mean(), 4), "; corr", round(np.corrcoef(v.new_matched_transits, v.gain)[0, 1], 3))
except Exception as e: print("no validation table", e)
