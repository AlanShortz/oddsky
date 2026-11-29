"""Referee: GOST predictions vs catalogue counts for the target and nearest controls; visibility-period arithmetic."""
import glob, numpy as np, pandas as pd
D = "cases/OS-0014/reviews/gaia-2026-11-28/"
DR2_END, DR3_END = 57531.0, 57901.0   # 2016-05-23 and 2017-05-28 (checked: MJD 57531 = 2016-05-23, 57901 = 2017-05-28)
m = pd.read_csv("cases/OS-0014/data/external/gaia_bookkeeping.csv").set_index("source_id")
def periods(t, gap=4.0):
    t = np.sort(np.asarray(t)); return 0 if len(t) == 0 else 1 + int((np.diff(t) > gap).sum())
def load(f):
    g = pd.read_csv(f, skipinitialspace=True); g.columns = [c.strip() for c in g.columns]
    return (g["ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]"] - 2400000.5).values, g
rows = []
for f in sorted(glob.glob(D + "gost/gost_*.csv")):
    sid = int(f.split("_")[-1][:-4]); t, g = load(f); r = m.loc[sid]
    rows.append(dict(sid=sid, G=round(r.phot_g_mean_mag, 2), sep_arcmin=round(r.sep_deg * 60, 2), gost_dr2=(t <= DR2_END).sum(), cat_dr2=r.matched_observations,
                     gost_added=((t > DR2_END) & (t <= DR3_END)).sum(), cat_added=r.added_transits, gost_dr3=(t <= DR3_END).sum(), cat_dr3=r.matched_transits,
                     gost_vp_dr2=periods(t[t <= DR2_END]), gost_vp_dr3=periods(t[t <= DR3_END]), dup3=r.duplicated_source))
pd.DataFrame(rows).to_csv(D + "gost_vs_catalogue.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
t, g = load(D + "gost/gost_6733428488637673984.csv")
t0, _ = load("cases/OS-0014/data/external/gost_2014_2020.csv")
print("target: referee GOST n =", len(t), "investigator n =", len(t0), "max |dt| d =", np.abs(np.sort(t) - np.sort(t0)).max() if len(t) == len(t0) else "DIFFERENT LENGTH")
print("all predicted transits to DR3 end (MJD, FoV, CCD row, zeta rad, period index):")
tt = np.sort(t[t <= DR3_END + 30]); per = np.concatenate([[0], np.cumsum(np.diff(tt) > 4)])
gg = g.assign(mjd=t).sort_values("mjd")
for x, p in zip(tt, per):
    row = gg[gg.mjd == x].iloc[0]
    print(f"  {x:10.3f}  P{p + 1:02d}  {row.iloc[9]}  row {row.iloc[6]}  zeta {row.iloc[7]:+.5f}", "  <DR2" if x <= DR2_END else ("  DR3 yr" if x <= DR3_END else "  after DR3"))
# how many ways can "20 transits in 13 periods, 17 in 11 before" arise?
pre = tt[tt <= DR2_END]; add = tt[(tt > DR2_END) & (tt <= DR3_END)]
print("GOST periods to DR2 end:", periods(pre), "of", len(pre), "transits; to DR3 end:", periods(tt[tt <= DR3_END]), "of", (tt <= DR3_END).sum())
import itertools
ok = []
for k in range(0, 4):                       # k of the 3 newly matched transits come from the added year, 3-k from before DR2 end (only 1 unmatched there)
    if 3 - k > len(pre) - 17: continue
    for combo in itertools.combinations(range(len(add)), k):
        # visibility periods = old 11 (assume the 17 DR2 transits span 11) + new periods among chosen
        newp = periods(add[list(combo)]) if k else 0
        if 11 + newp == 13: ok.append([round(float(add[i]), 2) for i in combo])
print("added-year subsets of size k (with 3-k from the DR2 era) that give exactly 13 periods:", len(ok))
for o in ok: print("   ", o)

from math import comb
# a static cause (binary, neighbour) would lose transits at random among all 27 predicted: 7 are missing (27-20), at most 1 of them before the DR2 cutoff
p = (comb(9, 6) * comb(18, 1) + comb(9, 7)) / comb(27, 7)
print(f"P(at least 6 of 7 randomly lost transits fall among the 9 of the added year) = {p:.5f}")
