"""Figures for the OS-0014 article on alanshortz.com. From the repo root:

    uv run --with astropy python docs/writing/os0014_article/figures.py

Reads the same tables as the Research Note's receipts (docs/papers/rnaas_os0014/data, cut from cases/OS-0014) and three
SkyMapper DR4 image cutouts (images/, fetched from the public SkyMapper image service, 100 s i-band exposures,
0.05 deg on a side, centred on the star). Writes out/: each chart in a light and a dark version.
"""
import os
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

H = "docs/writing/os0014_article/"
D = "docs/papers/rnaas_os0014/data/"
O = H + "out/"
os.makedirs(O, exist_ok=True)
RA, DEC = 278.275875, -36.120292
THEMES = {
    "light": dict(bg="#fbfbfa", ink="#151515", ink2="#464644", ink3="#6a6a66", rule="#d9d9d4",
                  s=["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]),
    "dark": dict(bg="#111213", ink="#e9e9e4", ink2="#bdbdb7", ink3="#9a9a94", rule="#34353a",
                 s=["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181"]),
}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "svg.fonttype": "path", "svg.hashsalt": "os0014"})


def date(mjd):
    return datetime(1858, 11, 17) + timedelta(days=float(mjd))


def style(ax, t):
    ax.set_facecolor(t["bg"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(t["rule"])
    ax.tick_params(colors=t["ink3"], labelcolor=t["ink2"], length=3)
    ax.grid(True, axis="y", color=t["rule"], lw=0.6, alpha=0.7)
    ax.set_axisbelow(True)


def save(fig, name, t, theme):
    fig.savefig(f"{O}{name}-{theme}.svg", facecolor=t["bg"], bbox_inches="tight", pad_inches=0.15, metadata={"Date": None})
    if os.environ.get("PREVIEW"):
        fig.savefig(f"{os.environ['PREVIEW']}/{name}-{theme}.png", facecolor=t["bg"], bbox_inches="tight", pad_inches=0.15, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- 1. the star in three exposures
def triptych():
    frames = [("images/sm_i_57473.734.fits", "26 March 2016"), ("images/sm_i_57898.632.fits", "25 May 2017"),
              ("images/sm_i_57973.578.fits", "8 August 2017")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.35), facecolor="#0b0b0c")
    half = 75                                                    # pixels: a 75-arcsec-wide view at 0.5 arcsec per pixel
    for ax, (f, label) in zip(axes, frames):
        h = fits.open(H + f)[0]
        d = h.data.astype(float)
        x, y = (float(v) for v in WCS(h.header).all_world2pix(RA, DEC, 0))
        cut = d[int(round(y)) - half:int(round(y)) + half + 1, int(round(x)) - half:int(round(x)) + half + 1]
        med = np.nanmedian(d)
        sd = 1.48 * np.nanmedian(np.abs(d - med))
        ax.imshow(np.arcsinh((cut - med) / sd / 4), origin="lower", cmap="gray", vmin=-0.6, vmax=5.2, interpolation="lanczos")
        for dx, dy in ((1, 0), (0, 1)):                           # two ticks beside the position, never over it
            ax.plot([half + 9 * dx, half + 22 * dx], [half + 9 * dy, half + 22 * dy], color="#ffd34d", lw=1.6)
        ax.set_title(label, color="#e9e9e4", fontsize=14, pad=8)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#34353a")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.02, wspace=0.03)
    fig.savefig(O + "three-exposures.png", dpi=150, facecolor="#0b0b0c")
    plt.close(fig)


# ---------------------------------------------------------------- 2. the light curve, per cent of normal light
def lightcurve(theme):
    t = THEMES[theme]
    c = dict(zip(["ASAS-SN", "ATLAS", "SkyMapper", "NEOWISE", "Gaia"], t["s"]))
    fig, ax = plt.subplots(figsize=(7.4, 5.0), facecolor=t["bg"])
    style(ax, t)
    pct = lambda dm: 100 * 10 ** (-0.4 * np.asarray(dm, float))   # noqa: E731

    a = pd.read_csv(D + "asassn.csv")
    det = a[a.flag.isna()]
    lim = a[a.flag == "upper_limit"]
    v0 = det[det.t_mjd < 57829].mag.median()
    ax.scatter([date(x) for x in det.t_mjd], pct(det.mag - v0), s=26, color=c["ASAS-SN"], ec=t["bg"], lw=0.6, zorder=4, label="ASAS-SN (ground)")
    ax.scatter([date(x) for x in lim.t_mjd], pct(lim.mag - v0), s=42, marker="v", fc="none", ec=c["ASAS-SN"], lw=1.2, zorder=3,
               label="ASAS-SN: not seen, fainter than this")

    at = pd.read_csv(D + "atlas.csv")
    at = at[at.band.isin(["ATLAS_c", "ATLAS_o"]) & at.flag.isna()]
    xs, ys = [], []
    for b in ("ATLAS_c", "ATLAS_o"):
        x = at[at.band == b]
        n = x[x.t_mjd.between(58119, 58484)].flux_ujy.median()
        g = x.assign(night=np.floor(x.t_mjd)).groupby("night").agg(t=("t_mjd", "mean"), f=("flux_ujy", "median"))
        g = g[(g.f > 0) & (g.t < 57928)]                          # later nights are saturated and flagged
        xs += list(g.t); ys += list(100 * g.f / n)
    ax.scatter([date(x) for x in xs], ys, s=40, marker="s", color=c["ATLAS"], ec=t["bg"], lw=0.6, zorder=5, label="ATLAS (ground, Hawaii)")

    sm = pd.read_csv(D + "skymapper.csv")
    xs, ys = [], []
    for b in "gri":
        x = sm[sm.band == b]
        n = x[x.t_mjd < 57800].mag.median()
        xs += list(x.t_mjd); ys += list(pct(x.mag - n))
    ax.scatter([date(x) for x in xs], ys, s=52, marker="D", color=c["SkyMapper"], ec=t["bg"], lw=0.6, zorder=6, label="SkyMapper (ground, Australia)")

    nw = pd.read_csv(D + "neowise_exp.csv")
    x = nw[nw.band == "W1"]
    n = x[x.t_mjd < 57800].mag.median()
    ax.scatter([date(v) for v in x.t_mjd], pct(x.mag - n), s=34, marker="^", color=c["NEOWISE"], ec=t["bg"], lw=0.6, zorder=5, label="NEOWISE (orbit, infrared)")

    g = pd.read_csv(D + "gaia_dr4_epoch_photometry.csv")
    g["mjd"] = g.g_obs_time + 55197.0
    n = g[g.mjd < 57800].g_mag.median()
    ax.scatter([date(v) for v in g.mjd], pct(g.g_mag - n), s=170, marker="*", color=c["Gaia"], ec=t["bg"], lw=0.6, zorder=7, label="Gaia (orbit), released 2 Dec 2026")

    ax.set_yscale("log")
    ax.set_ylim(0.12, 220)
    ax.set_yticks([100, 10, 1, 0.3])
    ax.set_yticklabels(["100%", "10%", "1%", "0.3%"])
    ax.minorticks_off()
    ax.set_xlim(datetime(2017, 2, 1), datetime(2017, 8, 15))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_ylabel("Share of the star's normal light", color=t["ink2"])
    ax.set_xlabel("2017", color=t["ink2"])
    note = dict(color=t["ink2"], fontsize=10.5, ha="center")
    ax.annotate("loses 92%\nin six days", (date(57834.5), 30), xytext=(date(57808), 2.6), arrowprops=dict(arrowstyle="-", color=t["ink3"], lw=0.8), **note)
    ax.annotate("under 1% of its light for about two months", (date(57883), 0.34), xytext=(date(57883), 0.165), **note)
    ax.annotate("back within\nthree weeks", (date(57925), 30), xytext=(date(57954), 2.6), arrowprops=dict(arrowstyle="-", color=t["ink3"], lw=0.8), **note)
    leg = ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=2, frameon=False, fontsize=10, handletextpad=0.3, columnspacing=1.6)
    for txt in leg.get_texts():
        txt.set_color(t["ink2"])
    save(fig, "light-curve", t, theme)


# ---------------------------------------------------------------- 3. how big: to scale
def scale(theme):
    t = THEMES[theme]
    fig, ax = plt.subplots(figsize=(7.4, 1.9), facecolor=t["bg"])
    ax.set_facecolor(t["bg"])
    star_d = 1.6          # million km: a 1.15 solar-radius star
    width = 75.0          # million km: 12 km/s for 72 days, the least a straight-edged occulter can be
    ax.add_patch(plt.Rectangle((0, -2.2), width, 4.4, color=t["ink3"], alpha=0.55, lw=0))
    ax.add_patch(plt.Circle((width + 5.5, 0), star_d / 2, color=t["s"][3], lw=0))
    ax.annotate("", (width, -4.2), (0, -4.2), arrowprops=dict(arrowstyle="<->", color=t["ink2"], lw=1))
    ax.text(width / 2, -6.6, "what crossed it: at least 75 million km across", ha="center", color=t["ink2"], fontsize=10.5)
    ax.text(width + 5.5, 3.6, "the star\n1.6 million km", ha="center", color=t["ink2"], fontsize=10.5)
    ax.annotate("", (width + 4.2, 0), (width + 0.6, 0), arrowprops=dict(arrowstyle="->", color=t["ink"], lw=1.4))
    ax.text(width / 2, 0, "moving at 12 km per second or faster", ha="center", va="center", color=t["ink"], fontsize=10.5)
    ax.set_xlim(-1, width + 12); ax.set_ylim(-8.5, 8.5)
    ax.set_aspect("equal"); ax.axis("off")
    save(fig, "scale", t, theme)


# ---------------------------------------------------------------- 4. the infrared colour since
def infrared(theme):
    t = THEMES[theme]
    v = pd.read_csv(D + "neowise.csv")
    w1, w2 = v[v.band == "W1"].sort_values("t_mjd"), v[v.band == "W2"].sort_values("t_mjd")
    m = pd.merge_asof(w1[["t_mjd", "mag"]], w2[["t_mjd", "mag"]], on="t_mjd", tolerance=10, direction="nearest", suffixes=("1", "2")).dropna()
    m = m[~m.t_mjd.between(57831, 57933)]
    fig, ax = plt.subplots(figsize=(7.4, 3.2), facecolor=t["bg"])
    style(ax, t)
    ax.axvspan(date(57831), date(57933), color=t["ink3"], alpha=0.25, lw=0)
    ax.plot([date(x) for x in m.t_mjd], m.mag1 - m.mag2, color=t["s"][0], lw=2, marker="o", ms=6, mec=t["bg"], mew=1)
    ax.text(date(57945), ax.get_ylim()[1] * 0.97, "the event", color=t["ink2"], fontsize=10.5, va="top")
    ax.set_ylabel("Infrared colour (W1 − W2, mag)\nhigher is redder", color=t["ink2"])
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    save(fig, "infrared", t, theme)


def og():
    """The share card: before and during, 1200 x 630."""
    fig = plt.figure(figsize=(12, 6.3), facecolor="#0b0b0c")
    half = 70
    for i, (f, label) in enumerate([("images/sm_i_57473.734.fits", "26 March 2016"), ("images/sm_i_57898.632.fits", "25 May 2017")]):
        ax = fig.add_axes([0.035 + 0.48 * i, 0.05, 0.45, 0.72])
        h = fits.open(H + f)[0]
        d = h.data.astype(float)
        x, y = (float(v) for v in WCS(h.header).all_world2pix(RA, DEC, 0))
        cut = d[int(round(y)) - 55:int(round(y)) + 56, int(round(x)) - half:int(round(x)) + half + 1]
        med = np.nanmedian(d)
        sd = 1.48 * np.nanmedian(np.abs(d - med))
        ax.imshow(np.arcsinh((cut - med) / sd / 4), origin="lower", cmap="gray", vmin=-0.6, vmax=5.2, interpolation="lanczos", aspect="auto")
        for dx, dy in ((1, 0), (0, 1)):
            ax.plot([half + 9 * dx, half + 22 * dx], [55 + 9 * dy, 55 + 22 * dy], color="#ffd34d", lw=2)
        ax.text(4, 4, label, color="#e9e9e4", fontsize=15, va="bottom")
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color("#34353a")
    fig.text(0.035, 0.88, "A star went dark for three months in 2017", color="#f2f2ee", fontsize=30, fontweight="bold", va="center")
    fig.savefig(O + "og.png", dpi=100, facecolor="#0b0b0c")
    plt.close(fig)


triptych()
og()
for th in THEMES:
    lightcurve(th); scale(th); infrared(th)
print(sorted(os.listdir(O)))
