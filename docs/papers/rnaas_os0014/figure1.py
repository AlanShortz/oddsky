"""Figure 1 of the OS-0014 research note, from the case's data. Run from the repo root:

    uv run python docs/papers/rnaas_os0014/figure1.py

Writes figure1.png, figure1.pdf and dbf_figure1.csv (the data behind the figure: every plotted point).
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

C = "cases/OS-0014/data/"
D = "docs/papers/rnaas_os0014/"
T0, T1 = 57800.0, 57960.0          # the panel (a) window
PRE = 57800.0                      # "normal" = median before this date, per series
rows = []


def below(df, band, label, limit_ok=False):
    d = df[df.band == band]
    base = d[(d.flag == "") & (d.t_mjd < PRE)].mag.median()
    w = d[(d.t_mjd >= T0) & (d.t_mjd <= T1) & (d.flag.isin(["", "upper_limit"] if limit_ok else [""]))]
    for r in w.itertuples():
        rows.append({"panel": "a", "series": label, "mjd": r.t_mjd, "mag_below_normal": r.mag - base, "err": r.err,
                     "lower_limit": r.flag == "upper_limit", "normal_mag": base})
    return w.assign(dm=w.mag - base), base


fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 5.6))

asn, _ = below(pd.read_parquet(C + "asassn.parquet"), "V", "ASAS-SN V (Photometry Database)", limit_ok=True)
det, lim = asn[asn.flag == ""], asn[asn.flag == "upper_limit"]
a.errorbar(det.t_mjd, det.dm, det.err, fmt="o", ms=4, c="0.35", label="ASAS-SN V", zorder=2)
a.scatter(lim.t_mjd, lim.dm, marker="v", facecolors="none", edgecolors="0.35", s=28, label="ASAS-SN V, not detected (lower limit)", zorder=2)

at = pd.read_parquet(C + "atlas.parquet")
for band, col in (("ATLAS_o", "tab:orange"), ("ATLAS_c", "tab:cyan")):
    d = at[(at.band == band) & (at.flag == "") & at.t_mjd.between(T0, T1)]
    base = at[(at.band == band) & (at.flag == "") & at.t_mjd.between(58119, 58484)].flux_ujy.median()    # normal = the 2018 median, as in the text
    n = d.assign(night=np.floor(d.t_mjd)).groupby("night").agg(t=("t_mjd", "mean"), f=("flux_ujy", "median"))
    n = n[n.f > 0]
    dm = -2.5 * np.log10(n.f / base)
    a.scatter(n.t, dm, marker="s", s=22, c=col, label=f"ATLAS {band[-1]} (nightly)", zorder=3)
    rows += [{"panel": "a", "series": f"ATLAS {band[-1]} nightly", "mjd": t, "mag_below_normal": v, "err": np.nan, "lower_limit": False,
              "normal_mag": np.nan} for t, v in zip(n.t, dm, strict=True)]

sm = pd.read_parquet(C + "skymapper.parquet")
for band, col in (("g", "tab:green"), ("r", "tab:red"), ("i", "tab:brown"), ("v", "tab:purple")):
    d = sm[sm.band == band]
    base = d[d.t_mjd < PRE].mag.median()
    w = d[d.t_mjd.between(T0, T1) & (d.err < 0.2)]      # leaves out one poor v exposure (19.13 +/- 0.27), as the text does
    a.scatter(w.t_mjd, w.mag - base, marker="D", s=34, c=col, edgecolors="k", linewidths=0.4, label=f"SkyMapper {band}", zorder=4)
    rows += [{"panel": "a", "series": f"SkyMapper {band}", "mjd": r.t_mjd, "mag_below_normal": r.mag - base, "err": r.err, "lower_limit": False,
              "normal_mag": base} for r in w.itertuples()]

ga = pd.read_parquet(C + "gaia_epoch.parquet")
for band, col, mk in (("G", "k", "*"), ("BP", "tab:blue", "P"), ("RP", "crimson", "X")):
    w, _ = below(ga, band, f"Gaia DR4 {band}")
    a.scatter(w.t_mjd, w.dm, marker=mk, s=120 if mk == "*" else 46, c=col, edgecolors="w", linewidths=0.5, label=f"Gaia DR4 {band}", zorder=6)

nx = pd.read_parquet(C + "neowise_exp.parquet")
for band, col in (("W1", "goldenrod"), ("W2", "saddlebrown")):
    w, _ = below(nx, band, f"NEOWISE {band} single exposures")
    a.scatter(w.t_mjd, w.dm, marker="x", s=26, c=col, label=f"NEOWISE {band}", zorder=5)

a.axhline(0, color="k", lw=0.6)
a.set_xlim(T0, T1)
a.set_ylim(7.6, -0.6)
a.set_xlabel("MJD")
a.set_ylabel("magnitudes below normal")
ha, la = a.get_legend_handles_labels()
a.set_title("(a) the 2017 occultation", loc="left", fontsize=10)

nv = pd.read_parquet(C + "neowise.parquet")
w1, w2 = nv[nv.band == "W1"].sort_values("t_mjd"), nv[nv.band == "W2"].sort_values("t_mjd")
m = pd.merge_asof(w1[["t_mjd", "mag", "err"]], w2[["t_mjd", "mag", "err"]], on="t_mjd", tolerance=10.0, direction="nearest",
                  suffixes=("1", "2")).dropna()
m = m[~m.t_mjd.between(57831, 57933)]      # the visit inside the occultation is in panel (a)
yr = 2000.0 + (m.t_mjd - 51544.5) / 365.25
b.errorbar(yr, m.mag1, m.err1, fmt="o", ms=4, c="goldenrod", label="W1")
b.errorbar(yr, m.mag2, m.err2, fmt="s", ms=4, c="saddlebrown", label="W2")
b.set_ylabel("W1, W2  [mag]")
b.set_xlabel("year")
lo, hi = np.nanmedian(m.mag1) - 0.35, np.nanmedian(m.mag1) + 0.35
b.set_ylim(hi, lo)
b2 = b.twinx()
b2.plot(yr, m.mag1 - m.mag2, "k-", lw=1, marker=".", label="W1 − W2")
b2.set_ylabel("W1 − W2  [mag]")
b2.set_ylim(-0.25, 0.45)
b.axvspan(2000.0 + (57831 - 51544.5) / 365.25, 2000.0 + (57933 - 51544.5) / 365.25, color="0.85", zorder=0)
h1, l1 = b.get_legend_handles_labels()
h2, l2 = b2.get_legend_handles_labels()
b.legend(h1 + h2, l1 + l2, fontsize=8, loc="lower right")
b.set_title("(b) NEOWISE, per visit (grey: the occultation)", loc="left", fontsize=10)
rows += [{"panel": "b", "series": s, "mjd": t, "mag_below_normal": np.nan, "err": e, "lower_limit": False, "normal_mag": v}
         for s, col, ecol in (("NEOWISE W1 visit", "mag1", "err1"), ("NEOWISE W2 visit", "mag2", "err2"))
         for t, v, e in zip(m.t_mjd, m[col], m[ecol], strict=True)]

fig.tight_layout(rect=(0, 0.13, 1, 1))
fig.legend(ha, la, fontsize=7.5, ncol=7, loc="lower left", bbox_to_anchor=(0.03, 0.0), frameon=False, columnspacing=1.0)
fig.savefig(D + "figure1.png", dpi=200)
fig.savefig(D + "figure1.pdf")
out = pd.DataFrame(rows).rename(columns={"normal_mag": "normal_or_visit_mag"})
out.to_csv(D + "dbf_figure1.csv", index=False, float_format="%.5f")
print(out.groupby(["panel", "series"]).size().to_string())
