"""Referee: DR2 rows, by source id, for the control stars that matter (DR3 duplicated_source true, or a transit deficit like
the target's) in fields where no DR2 cone was fetched. Ids are read and sent as integers. One small query per 150 ids."""
import time, pandas as pd
from oddsky.data import gaia
D = "cases/OS-0014/reviews/gaia-2026-11-28/"
ids = [int(x) for x in open(D + "ids_for_dr2.txt").read().split()]
out = []
for k in range(0, len(ids), 150):
    chunk = ids[k:k + 150]
    df = gaia.adql("SELECT source_id, phot_g_mean_mag, phot_g_n_obs, matched_observations, visibility_periods_used, duplicated_source "
                   f"FROM gaiadr2.gaia_source WHERE source_id IN ({','.join(str(i) for i in chunk)})", timeout=300)
    out.append(df); time.sleep(2)
d2 = pd.concat(out, ignore_index=True).add_prefix("dr2_")
d2.to_csv(D + "dr2_by_id.csv", index=False)
a = pd.read_csv(D + "controls_dr3only.csv")
m = a[a.source_id.isin(ids)].merge(d2, left_on="source_id", right_on="dr2_source_id", how="left")
m["dr2_dup"] = m.dr2_duplicated_source.astype(str).str.lower().isin(["true", "1", "1.0"])
m["in_dr2_same_id"] = m.dr2_matched_observations.notna()
m["gain_true"] = m.matched_transits - m.dr2_matched_observations
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 99)
cols = ["field", "source_id", "phot_g_mean_mag", "new", "exp_new", "deficit", "gain_true", "matched_transits", "dup3", "in_dr2_same_id", "dr2_dup", "ruwe", "ipd_frac_multi_peak", "pm"]
print(m[cols].sort_values(["dup3", "deficit"]).round(2).to_string())
d = m[m.dup3 & (m.exp_new >= 6)]
ft = d[d.in_dr2_same_id & ~d.dr2_dup]
print("\nDR3 duplicated_source true (expected >= 6):", len(d), "| same id in DR2:", int(d.in_dr2_same_id.sum()), "| of those DR2 flag false (F->T):", len(ft), "| DR2 flag true (T->T):", int((d.in_dr2_same_id & d.dr2_dup).sum()))
print("F->T deficits (expected - new):", sorted(ft.deficit.tolist()))
print("F->T with deficit >= 5:", int((ft.deficit >= 5).sum()), "of", len(ft), "| all dup3-true with deficit >= 5:", int((d.deficit >= 5).sum()), "of", len(d))
