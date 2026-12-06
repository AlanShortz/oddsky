"""Figure 1 of the H-0028 research note. usage (repo root): uv run python docs/papers/rnaas_h0028/figure1.py
Writes figure1.pdf, figure1.png and dbf_figure1.csv (the data behind the figure) next to this file."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

D = "docs/papers/rnaas_h0028/"
e = pd.read_csv(D + "data/efficiency.csv")
e = e[(e.cut == "by_mag") & (e.residual == 0.03)]
g = pd.read_csv(D + "data/os0041_gaia_g.csv")
g = g[g.band == "G"]
quiet = (g.t_mjd < 57800) | (g.t_mjd > 58150)
g = g.assign(rel=10 ** (-0.4 * (g.mag - g[quiet].mag.median())))
sc = pd.read_csv(D + "data/os0041_gaia_scans.csv")
gap = sc[sc.absent & sc.mjd0.between(57800, 57930)]
a = pd.read_csv(D + "data/os0041_atlas_raw.csv")
a = a[(a.F == "o") & (a.dujy > 0) & (a.chi_n < 10) & (a.mag5sig > 17)]
a = a.assign(night=np.floor(a.mjd))
base = a[(a.mjd < 57800) | (a.mjd > 58200)].ujy.median()
an = a.groupby("night").ujy.median().reset_index().assign(rel=lambda x: x.ujy / base)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.4))
mags = ["13-15", "15-17", "17-18", "18-19", "19-20"]
rows = []
for m, c in zip(mags, plt.cm.viridis(np.linspace(0, 0.78, len(mags))), strict=True):
    x = e[e.mag == m].sort_values("duration")
    ax1.errorbar(x.duration, x.found_weak, fmt="o-", ms=3, color=c, label=f"G {m}")
    rows += [dict(panel="a", series=f"G {m}", x=d, y=v) for d, v in zip(x.duration, x.found_weak, strict=True)]
ax1.set_xscale("log")
ax1.set_xlabel("duration of injected event (days)")
ax1.set_ylabel("fraction recovered")
ax1.set_ylim(-0.02, 1)
ax1.legend(fontsize=7, frameon=False)
ax1.set_title("(a) completeness, 3% of normal brightness", fontsize=9)
w = (57650, 58320)
gg = g[g.t_mjd.between(*w)]
ax2.plot(gg.t_mjd, gg.rel, "o", ms=4, color="k", label="Gaia DR4 G")
ax2.plot(an[an.night.between(*w)].night, an[an.night.between(*w)].rel, "o", ms=4, mfc="none", color="tab:orange", label="ATLAS o")
for t in gap.mjd0:
    ax2.axvline(t, ymin=0, ymax=0.06, color="tab:blue", lw=1.5)
ax2.plot([], [], "|", color="tab:blue", label="Gaia scan, no transit")
ax2.set_xlabel("MJD")
ax2.set_ylabel("flux / normal")
ax2.set_ylim(-0.2, 1.2)
ax2.legend(fontsize=7, frameon=False, loc="lower right")
ax2.set_title("(b) Gaia DR4 1833311158287283584", fontsize=9)
fig.tight_layout()
fig.savefig(D + "figure1.pdf")
fig.savefig(D + "figure1.png", dpi=200)
rows += [dict(panel="b", series="Gaia DR4 G", x=t, y=v) for t, v in zip(gg.t_mjd, gg.rel, strict=True)]
rows += [dict(panel="b", series="ATLAS o nightly median", x=t, y=v) for t, v in zip(an.night, an.rel, strict=True) if w[0] <= t <= w[1]]
rows += [dict(panel="b", series="Gaia scan with no transit", x=t, y=np.nan) for t in gap.mjd0]
pd.DataFrame(rows).to_csv(D + "dbf_figure1.csv", index=False)
