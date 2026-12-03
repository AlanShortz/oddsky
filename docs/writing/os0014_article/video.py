"""A short video for social posts: the star in SkyMapper images as a cursor sweeps through the 2017 light curve.
From the repo root:

    uv run --with astropy python docs/writing/os0014_article/video.py

Writes out/vanishing.mp4 (1080 x 1350, H.264, about 12 s). Needs ffmpeg. Same data as figures.py.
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
from matplotlib.animation import FFMpegWriter

H = "docs/writing/os0014_article/"
D = "docs/papers/rnaas_os0014/data/"
O = H + "out/"
RA, DEC = 278.275875, -36.120292
BG, INK, INK2, INK3, RULE = "#0b0b0c", "#f2f2ee", "#c9c9c2", "#8e8e88", "#2c2d31"
COL = {"ASAS-SN": "#3987e5", "ATLAS": "#d95926", "SkyMapper": "#199e70", "NEOWISE": "#c98500", "Gaia": "#e0609a"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})


def date(mjd):
    return datetime(1858, 11, 17) + timedelta(days=float(mjd))


def cutout(f, half=60):
    h = fits.open(H + "images/" + f)[0]
    d = h.data.astype(float)
    x, y = (float(v) for v in WCS(h.header).all_world2pix(RA, DEC, 0))
    c = d[int(round(y)) - half:int(round(y)) + half + 1, int(round(x)) - half:int(round(x)) + half + 1]
    med = np.nanmedian(d); sd = 1.48 * np.nanmedian(np.abs(d - med))
    return np.arcsinh((c - med) / sd / 4)


frames = [("sm_i_57473.734.fits", "26 Mar 2016: normal"), ("sm_i_57898.632.fits", "25 May 2017: 0.4% left"),
          ("sm_i_57973.578.fits", "8 Aug 2017: back")]
imgs = [cutout(f) for f, _ in frames]

pct = lambda dm: 100 * 10 ** (-0.4 * np.asarray(dm, float))  # noqa: E731
pts = []
a = pd.read_csv(D + "asassn.csv"); det = a[a.flag.isna()]; lim = a[a.flag == "upper_limit"]; v0 = det[det.t_mjd < 57829].mag.median()
pts += [("ASAS-SN", t, p, "o") for t, p in zip(det.t_mjd, pct(det.mag - v0))]
pts += [("ASAS-SN", t, p, "v") for t, p in zip(lim.t_mjd, pct(lim.mag - v0))]
at = pd.read_csv(D + "atlas.csv"); at = at[at.band.isin(["ATLAS_c", "ATLAS_o"]) & at.flag.isna()]
for b in ("ATLAS_c", "ATLAS_o"):
    x = at[at.band == b]; n = x[x.t_mjd.between(58119, 58484)].flux_ujy.median()
    g = x.assign(night=np.floor(x.t_mjd)).groupby("night").agg(t=("t_mjd", "mean"), f=("flux_ujy", "median"))
    g = g[(g.f > 0) & (g.t < 57928)]
    pts += [("ATLAS", t, 100 * f / n, "s") for t, f in zip(g.t, g.f)]
sm = pd.read_csv(D + "skymapper.csv")
for b in "gri":
    x = sm[sm.band == b]; n = x[x.t_mjd < 57800].mag.median()
    pts += [("SkyMapper", t, p, "D") for t, p in zip(x.t_mjd, pct(x.mag - n))]
nw = pd.read_csv(D + "neowise_exp.csv"); x = nw[nw.band == "W1"]; n = x[x.t_mjd < 57800].mag.median()
pts += [("NEOWISE", t, p, "^") for t, p in zip(x.t_mjd, pct(x.mag - n))]
g = pd.read_csv(D + "gaia_dr4_epoch_photometry.csv"); g["mjd"] = g.g_obs_time + 55197.0; n = g[g.mjd < 57800].g_mag.median()
pts += [("Gaia", t, p, "*") for t, p in zip(g.mjd, pct(g.g_mag - n))]
pts = [p for p in pts if 57785 <= p[1] <= 57975]

fig = plt.figure(figsize=(7.2, 9.0), facecolor=BG)
axi = fig.add_axes([0.14, 0.43, 0.72, 0.5]); axi.set_facecolor(BG)
axl = fig.add_axes([0.13, 0.08, 0.8, 0.29]); axl.set_facecolor(BG)
fig.text(0.5, 0.965, "A Sun-sized star, 2017", color=INK, fontsize=21, fontweight="bold", ha="center", va="center")
im = axi.imshow(imgs[0], origin="lower", cmap="gray", vmin=-0.6, vmax=5.2, interpolation="lanczos")
c = imgs[0].shape[0] // 2
for dx, dy in ((1, 0), (0, 1)):
    axi.plot([c + 9 * dx, c + 24 * dx], [c + 9 * dy, c + 24 * dy], color="#ffd34d", lw=2.4)
axi.set_xticks([]); axi.set_yticks([])
for s in axi.spines.values(): s.set_color(RULE)
cap = axi.text(0.03, 0.04, frames[0][1], transform=axi.transAxes, color=INK, fontsize=15, va="bottom",
               bbox=dict(facecolor=BG, alpha=0.6, edgecolor="none", pad=4))
axi.text(0.97, 0.04, "SkyMapper", transform=axi.transAxes, color=INK3, fontsize=10, ha="right", va="bottom")

scat = {}
for src, t, p, m in pts:
    key = (src, m)
    scat.setdefault(key, [[], []])
    scat[key][0].append(date(t)); scat[key][1].append(p)
artists = []
for (src, m), (xs, ys) in scat.items():
    kw = dict(fc="none", ec=COL[src], lw=1.2) if m == "v" else dict(color=COL[src], ec=BG, lw=0.5)
    xn = np.array([mdates.date2num(v) for v in xs]); sc = axl.scatter(xs, ys, s=110 if m == "*" else 30, marker=m, zorder=4, **kw)
    artists.append((xn, np.array(ys), sc))
axl.set_yscale("log"); axl.set_ylim(0.15, 220); axl.set_yticks([100, 10, 1, 0.3]); axl.set_yticklabels(["100%", "10%", "1%", "0.3%"]); axl.minorticks_off()
t0, t1 = datetime(2017, 2, 1), datetime(2017, 8, 20)
axl.set_xlim(t0, t1); axl.xaxis.set_major_locator(mdates.MonthLocator()); axl.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
for s in ("top", "right"): axl.spines[s].set_visible(False)
for s in ("left", "bottom"): axl.spines[s].set_color(RULE)
axl.tick_params(colors=INK3, labelcolor=INK2); axl.grid(True, axis="y", color=RULE, lw=0.6)
axl.set_ylabel("Share of normal light", color=INK2)
cursor = axl.axvline(t0, color=INK, lw=1.2, alpha=0.8)
fig.text(0.5, 0.012, "ASAS-SN · ATLAS · SkyMapper · NEOWISE · Gaia DR4", color=INK3, fontsize=10.5, ha="center")

FPS, SWEEP, HOLD = 30, 9.0, 2.0
N = int(FPS * (SWEEP + HOLD))
n0, n1 = mdates.date2num(t0), mdates.date2num(t1)
gone, back = mdates.date2num(datetime(2017, 4, 1)), mdates.date2num(datetime(2017, 6, 28))


def frame(i):
    tc = n0 + (n1 - n0) * min(1.0, i / (FPS * SWEEP))
    cursor.set_xdata([tc, tc])
    for xn, ys, sc in artists:
        keep = xn <= tc
        sc.set_offsets(np.column_stack([xn[keep], ys[keep]]) if keep.any() else np.empty((0, 2)))
    k = 0 if tc < gone else (1 if tc < back else 2)
    im.set_data(imgs[k]); cap.set_text(frames[k][1])
    return []


os.makedirs(O, exist_ok=True)
w = FFMpegWriter(fps=FPS, codec="libx264", bitrate=4000, extra_args=["-pix_fmt", "yuv420p", "-movflags", "+faststart"])
with w.saving(fig, O + "vanishing.mp4", dpi=150):
    for i in range(N):
        frame(i); w.grab_frame(facecolor=BG)
print("wrote", O + "vanishing.mp4", N, "frames")
