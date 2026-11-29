"""Referee: the numbers quoted in the report, from controls_dr3only.csv and dr2_by_id.csv."""
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 99)
D = "cases/OS-0014/reviews/gaia-2026-11-28/"; SID = 6733428488637673984
a = pd.read_csv(D + "controls_dr3only.csv"); d2 = pd.read_csv(D + "dr2_by_id.csv")
m = a.merge(d2, left_on="source_id", right_on="dr2_source_id", how="left")
m["dr2_dup"] = m.dr2_duplicated_source.astype(str).str.lower().isin(["true", "1", "1.0"]); m["same"] = m.dr2_matched_observations.notna()
t = m[m.source_id == SID].iloc[0]; c = m[(m.source_id != SID) & (m.exp_new >= 6)]
low = c.ratio <= 0.375
print("controls:", len(c), "in", c.field.nunique(), "fields | ratio <= 0.375:", int(low.sum()), f"({low.mean():.5f})")
print("of those, matched_transits_removed > 0:", int((low & (c.matched_transits_removed > 0)).sum()), "| min removed among them:", int(c[low].matched_transits_removed.min()),
      "| ipd_frac_multi_peak > 10:", int((low & (c.ipd_frac_multi_peak > 10)).sum()), "| no 5/6-parameter solution (ruwe null):", int((low & c.ruwe.isna()).sum()))
clean = c[c.matched_transits_removed == 0]
print("controls with matched_transits_removed == 0 (like the target):", len(clean), f"({len(clean)/len(c):.4f}) | ratio <= 0.375:", int((clean.ratio <= 0.375).sum()), "| ratio <= 0.5:", int((clean.ratio <= 0.5).sum()),
      "| lowest ratios:", np.round(np.sort(clean.ratio.values)[:8], 3))
print("   95% upper limit on the rate (rule of three):", round(3 / len(clean), 6))
print(clean.nsmallest(8, "ratio")[["field", "source_id", "phot_g_mean_mag", "new", "exp_new", "ratio", "matched_transits", "dup3", "ruwe", "ipd_frac_multi_peak", "visibility_periods_used"]].round(3).to_string())
d = c[c.dup3]
print("\nduplicated_source true in DR3:", len(d), f"({len(d)/len(c):.5f}); per field min/median/max rate:", np.round(c.groupby("field").dup3.mean().quantile([0, .5, 1]).values, 4))
print("   target field (f00) rate:", int(c[c.field == "f00"].dup3.sum()), "of", int((c.field == "f00").sum()))
ft = d[d.same & ~d.dr2_dup]; tt = d[d.same & d.dr2_dup]; new = d[~d.same]
print("   same id and DR2 flag false (F->T, the target's case):", len(ft), f"({len(ft)/len(c):.5f}) | T->T:", len(tt), "| id not in DR2:", len(new))
for name, s in [("F->T", ft), ("T->T", tt), ("new id", new), ("not duplicated", c[~c.dup3])]:
    print(f"   {name:15s} n={len(s):6d} ratio quantiles 1/10/50/90: {np.round(s.ratio.quantile([.01, .1, .5, .9]).values, 2)}  min ratio {s.ratio.min():.2f}  ratio<=0.375: {int((s.ratio <= 0.375).sum())}  ratio<=0.6: {int((s.ratio <= 0.6).sum())}"
          f"  removed>0: {(s.matched_transits_removed > 0).mean():.3f}")
print("   F->T with matched_transits_removed == 0:", int((ft.matched_transits_removed == 0).sum()), "| their min ratio:", round(ft[ft.matched_transits_removed == 0].ratio.min(), 2))
print("\nvisibility periods: target", t.visibility_periods_used, "| phot_short target", t.phot_short, "| controls in f00 with phot_short >= 19:", round((c[c.field == "f00"].phot_short >= 19).mean(), 4))
f0 = c[c.field == "f00"]; near = f0[np.hypot((f0.ra - t.ra) * np.cos(np.radians(t.dec)), f0.dec - t.dec) < 0.25]
print("f00 within 0.25 deg of target: n", len(near), "visibility_periods_used:", near.visibility_periods_used.value_counts().sort_index().to_dict(), "| new:", near.new.value_counts().sort_index().to_dict())
