"""Completeness of a crowded-field star catalogue predicted from the catalogue itself, and scored against artificial stars.

An artificial-star test injects fake stars into an image and reruns the photometry: it gives, for a star of known
magnitude at a known place, whether it comes back, how much too bright, and with what scatter. This module holds the
arithmetic for two things done in hunts/H-0027.

1. Reading published artificial-star tables: `curve` (completeness in magnitude bins), `crossing` (the 50% or 90%
   magnitude), `kernel_table` (offset, scatter, outliers, asymmetry of the recovered stars), `calibration_error`.

2. A transparent crowding-limit formula, fitted to artificial stars of some fields and applied to others. Its inputs
   come from any star catalogue of the field through `DensityMap`: around a position, n(<m), the surface density of
   catalogued stars brighter than magnitude m; V(>m), the sum of squared fluxes of the fainter ones per arcsec²; and F,
   the summed flux per arcsec². Then

       noise²(f) = s0² + c1·F + Ac·V(>m)
       P(recovered) = p0 · exp(−Ab·n(<m)) · Φ( ln( f / (k·noise) ) / w )
       scatter = sqrt(floor² + (a·1.086·noise/f)²),   median offset = −b·1.086·(noise/f)²

   s0 is sky and read noise, c1·F the photon noise of the starlight, Ac·V confusion by fainter stars in an effective
   area Ac (Olsen, Blum & Rigaut 2003 with the constant fitted instead of assumed), and exp(−Ab·n) the chance that no
   brighter star lies within the area Ab. `olsen_sigma` is the 2003 rule itself, with nothing fitted.

Fluxes are in units of a star of magnitude 25 (`flux`), areas in arcsec², densities per arcsec².

How well it does (hunts/H-0027, preregistered, 2026-11-29): badly. Fitted to PHAT's artificial stars in five M31 fields
and applied to the sixth, the 50% magnitude is wrong by 0.27 mag in the median (bar: 0.15); carried to M33 it is wrong
by 0.56 mag, worse than borrowing the nearest field's curve (0.34); it misses by 0.23 mag even on the fields it was
fitted to, because the fit drives the sky and confusion terms to zero; and its scatter is off by a factor of three. It
does beat the 2003 rule with nothing fitted (2.8 mag) and the nearest field inside M31 (0.89). Gradient boosting on the
same catalogues reached 0.17 mag on M33. Use this module to read artificial-star tables and to see how a field's
crowding is measured; do not use its predicted limits for science.

What this is not. The fitted numbers belong to one reduction (camera, filter, exposure, photometry code and its
settings): `Formula.trained_on` names it and `Domain` records the range of inputs the training stars covered.
Outside that range `in_domain` is False and a card must say "extrapolated: do not trust". The formula is one band at a
time; real catalogues that require several bands lose stars it does not know about. Nothing here calls the network.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray
from scipy import ndimage, optimize, special

MAG0 = 25.0
POGSON = 1.0857362


def flux(mag: ArrayLike) -> NDArray[np.float64]:
    """Flux in units of a magnitude-25 star."""
    return 10.0 ** (-0.4 * (np.asarray(mag, float) - MAG0))


# ---------------------------------------------------------------- reading artificial-star results

def curve(mag: ArrayLike, value: ArrayLike, step: float = 0.25, min_n: int = 30) -> pd.DataFrame:
    """Mean of `value` (a recovered flag, or a predicted probability) in bins of `mag`: columns mag (bin centre), n,
    completeness, e (binomial error). Bins with fewer than `min_n` stars are left out."""
    mag, value = np.asarray(mag, float), np.asarray(value, float)
    ok = np.isfinite(mag) & np.isfinite(value)
    if not ok.any():
        return pd.DataFrame(columns=["mag", "n", "completeness", "e"])
    b = np.floor(mag[ok] / step).astype(int)
    g = pd.DataFrame({"b": b, "v": value[ok]}).groupby("b").v.agg(["size", "mean"])
    g = g[g["size"] >= min_n]
    c = g["mean"].values
    return pd.DataFrame({"mag": (g.index.values + 0.5) * step, "n": g["size"].values, "completeness": c,
                         "e": np.sqrt(np.maximum(c * (1 - c), 1.0 / g["size"].values) / g["size"].values)})


def crossing(mag: ArrayLike, completeness: ArrayLike, level: float = 0.5, hi: float = 0.6, lo: float = 0.4) -> float:
    """The magnitude where completeness first falls through `level`, going faintward, by linear interpolation.

    NaN when the curve never exceeds `hi` or never falls below `lo` (for level 0.5; the two margins scale with `level`):
    such a curve has no measurable limit and saying so is better than extrapolating one."""
    m, c = np.asarray(mag, float), np.asarray(completeness, float)
    o = np.argsort(m)
    m, c = m[o], c[o]
    up, down = level + (hi - 0.5), level - (0.5 - lo)
    if len(m) < 2 or np.nanmax(c) < min(up, 0.999) or np.nanmin(c) > down:
        return float("nan")
    for i in range(1, len(m)):
        if c[i - 1] >= level > c[i]:
            return float(m[i - 1] + (c[i - 1] - level) / (c[i - 1] - c[i]) * (m[i] - m[i - 1]))
    return float("nan")


def calibration_error(p: ArrayLike, y: ArrayLike, bins: int = 10) -> tuple[float, pd.DataFrame]:
    """Mean |predicted − observed| over `bins` equal-count bins of the predicted probability, and the table behind it."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    o = np.argsort(p, kind="stable")
    rows = [{"predicted": float(p[i].mean()), "observed": float(y[i].mean()), "n": int(len(i))} for i in np.array_split(o, bins) if len(i)]
    t = pd.DataFrame(rows)
    return float(np.average(np.abs(t.predicted - t.observed), weights=t.n)), t


def kernel_table(mag: ArrayLike, dmag: ArrayLike, step: float = 0.5, min_n: int = 200) -> pd.DataFrame:
    """Offset and scatter of recovered stars (output minus input) in bins of input magnitude: median, robust scatter
    (half the 16th to 84th percentile range), asymmetry ((p84 − p50) / (p50 − p16)), and the fraction beyond 0.3 mag."""
    mag, dmag = np.asarray(mag, float), np.asarray(dmag, float)
    ok = np.isfinite(mag) & np.isfinite(dmag)
    d = pd.DataFrame({"b": np.floor(mag[ok] / step).astype(int), "d": dmag[ok]})
    rows = []
    for b, g in d.groupby("b"):
        if len(g) < min_n:
            continue
        p16, p50, p84 = np.percentile(g.d, [16, 50, 84])
        rows.append({"mag": (b + 0.5) * step, "n": len(g), "offset": float(p50), "scatter": float((p84 - p16) / 2),
                     "asymmetry": float((p84 - p50) / max(p50 - p16, 1e-6)), "gross": float((g.d.abs() > 0.3).mean())})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- what the catalogue says about crowding

class DensityMap:
    """The luminosity function of catalogued stars around every position of a field.

    Built from a star catalogue in tangent-plane arcsec (`x`, `y`) and one band's magnitudes. The field is cut into
    cells of `cell` arcsec, smoothed over (2·`smooth` + 1)² cells, and in each cell the stars are counted in magnitude
    steps of `mag_step`. `at(x, y, mag)` then returns, for each query, n(<mag) per arcsec², V(>mag) (sum of squared
    fluxes of fainter stars per arcsec², in units of a magnitude-25 star) and F (summed flux per arcsec²).

    The catalogue is itself incomplete near its limit, so V and F are lower limits there; with a luminosity function
    rising slower than flux falls (true of giant branches) the squared-flux sum is carried by the stars just fainter
    than `mag`, and the loss is small until `mag` is within about half a magnitude of the catalogue's own limit.
    """

    def __init__(self, x: ArrayLike, y: ArrayLike, mag: ArrayLike, cell: float = 2.0, smooth: int = 1, mag_step: float = 0.25) -> None:
        x, y, mag = np.asarray(x, float), np.asarray(y, float), np.asarray(mag, float)
        ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(mag)
        x, y, mag = x[ok], y[ok], mag[ok]
        if len(x) < 10:
            raise ValueError("a density map needs a catalogue; fewer than 10 stars with a position and a magnitude were given")
        self.cell, self.mag_step = float(cell), float(mag_step)
        self.x0, self.y0 = float(x.min()), float(y.min())
        self.nx, self.ny = int((x.max() - self.x0) // cell) + 1, int((y.max() - self.y0) // cell) + 1
        self.m0 = float(np.floor(mag.min() / mag_step) * mag_step)
        nk = int((mag.max() - self.m0) // mag_step) + 1
        ix, iy = ((x - self.x0) // cell).astype(int), ((y - self.y0) // cell).astype(int)
        ik = np.minimum(((mag - self.m0) // mag_step).astype(int), nk - 1)
        shape = (self.nx, self.ny, nk)
        flat = np.ravel_multi_index((ix, iy, ik), shape)
        f = flux(mag)
        size = (2 * smooth + 1, 2 * smooth + 1, 1)
        area = cell * cell

        def grid(w: NDArray[np.float64] | None) -> NDArray[np.float64]:
            h = np.bincount(flat, weights=w, minlength=int(np.prod(shape))).reshape(shape).astype(float)
            return np.maximum(ndimage.uniform_filter(h, size=size, mode="nearest"), 0.0) / area      # the filter leaves −1e-17s

        n, v = grid(None), grid(f * f)
        zero = np.zeros((self.nx, self.ny, 1))
        # index k of the third axis is the magnitude edge m0 + k·step: stars brighter than it, squared flux fainter than it
        self._n = np.concatenate([zero, np.cumsum(n, axis=2)], axis=2)
        self._v = np.concatenate([np.cumsum(v[:, :, ::-1], axis=2)[:, :, ::-1], zero], axis=2)
        self._f = grid(f).sum(axis=2)
        self.n_stars = int(len(x))

    def at(self, x: ArrayLike, y: ArrayLike, mag: ArrayLike) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
        """n(<mag), V(>mag) and F at each position; positions outside the map take the nearest edge cell."""
        x, y, mag = np.asarray(x, float), np.asarray(y, float), np.asarray(mag, float)
        ix = np.clip(((x - self.x0) // self.cell).astype(int), 0, self.nx - 1)
        iy = np.clip(((y - self.y0) // self.cell).astype(int), 0, self.ny - 1)
        nk = self._n.shape[2] - 1
        u = np.clip(np.nan_to_num((mag - self.m0) / self.mag_step, nan=0.0), 0.0, float(nk))      # a missing magnitude is the caller's to drop
        k = np.minimum(u.astype(int), nk - 1)
        t = u - k
        n = self._n[ix, iy, k] * (1 - t) + self._n[ix, iy, k + 1] * t
        v = self._v[ix, iy, k] * (1 - t) + self._v[ix, iy, k + 1] * t
        return n, v, self._f[ix, iy]

    def covered(self, x: ArrayLike, y: ArrayLike) -> NDArray[np.bool_]:
        """Whether each position lies inside the mapped rectangle."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        return (x >= self.x0) & (x < self.x0 + self.nx * self.cell) & (y >= self.y0) & (y < self.y0 + self.ny * self.cell)


# ---------------------------------------------------------------- the formula

@dataclass
class Domain:
    """The range of inputs the training stars covered (1st to 99th percentile), in the units the formula uses."""
    mag: tuple[float, float] = (float("nan"), float("nan"))
    log_n: tuple[float, float] = (float("nan"), float("nan"))
    log_v: tuple[float, float] = (float("nan"), float("nan"))
    log_f: tuple[float, float] = (float("nan"), float("nan"))


@dataclass
class Formula:
    """The fitted numbers of the crowding-limit formula for one band of one reduction."""
    s0: float                   # sky and read noise, in flux units of a magnitude-25 star
    c1: float                   # photon noise of starlight: noise² per unit of F
    ac: float                   # confusion area for fainter stars, arcsec²
    ab: float                   # blending area for brighter stars, arcsec²
    p0: float = 1.0             # recovery of a bright isolated star
    w: float = 0.3              # width of the roll-off in ln(S/N)
    k: float = 4.0              # S/N at half recovery (fixed, not fitted)
    a: float = 1.0              # scatter in units of 1.086·noise/f
    floor: float = 0.01         # scatter of a bright isolated star, mag
    b: float = 0.0              # median offset = −b·1.086·(noise/f)²
    band: str = ""
    trained_on: str = ""
    domain: Domain = field(default_factory=Domain)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=1)

    @classmethod
    def from_json(cls, text: str) -> Formula:
        d = json.loads(text)
        d["domain"] = Domain(**{k: tuple(v) for k, v in d.get("domain", {}).items()})
        return cls(**d)

    def scaled_to_psf(self, ratio: float, s0: float, band: str) -> Formula:
        """The same formula for a camera whose PSF is `ratio` times wider: both crowding areas grow as ratio², the sky
        term `s0` must be given (it is the camera's own), everything else is kept. An assumption, tested in H-0027 (B5)."""
        return Formula(s0=s0, c1=self.c1, ac=self.ac * ratio ** 2, ab=self.ab * ratio ** 2, p0=self.p0, w=self.w, k=self.k, a=self.a,
                       floor=self.floor, b=self.b, band=band, trained_on=f"{self.trained_on}; crowding areas scaled by {ratio:.2f}² from {self.band}",
                       domain=Domain())


def noise(p: Formula, v: ArrayLike, f_total: ArrayLike) -> NDArray[np.float64]:
    """The formula's noise for a star whose fainter neighbours have squared-flux density `v` in starlight `f_total`."""
    return np.sqrt(p.s0 ** 2 + p.c1 * np.asarray(f_total, float) + p.ac * np.asarray(v, float))


def recovery(p: Formula, mag: ArrayLike, n: ArrayLike, v: ArrayLike, f_total: ArrayLike) -> NDArray[np.float64]:
    """Probability that a star of magnitude `mag` is recovered, given the catalogue's n(<mag), V(>mag) and F there."""
    snr = flux(mag) / noise(p, v, f_total)
    return p.p0 * np.exp(-p.ab * np.asarray(n, float)) * special.ndtr(np.log(snr / p.k) / p.w)


def scatter(p: Formula, mag: ArrayLike, v: ArrayLike, f_total: ArrayLike) -> NDArray[np.float64]:
    """Predicted scatter (mag) of recovered stars."""
    return np.sqrt(p.floor ** 2 + (p.a * POGSON * noise(p, v, f_total) / flux(mag)) ** 2)


def offset(p: Formula, mag: ArrayLike, v: ArrayLike, f_total: ArrayLike) -> NDArray[np.float64]:
    """Predicted median of output minus input (mag) for recovered stars; negative is too bright."""
    return -p.b * POGSON * (noise(p, v, f_total) / flux(mag)) ** 2


def olsen_sigma(mag: ArrayLike, v: ArrayLike, fwhm: float) -> NDArray[np.float64]:
    """Olsen, Blum & Rigaut (2003): the magnitude error from fluctuations of fainter stars in one resolution element of
    area (π/4)·fwhm². Their rule of thumb puts the crowding limit where this reaches 0.1 mag. Nothing is fitted."""
    return POGSON * np.sqrt(np.pi / 4 * fwhm ** 2 * np.asarray(v, float)) / flux(mag)


def _domain(mag: NDArray, n: NDArray, v: NDArray, f_total: NDArray) -> Domain:
    def rng(a: NDArray) -> tuple[float, float]:
        lo, hi = np.percentile(a, [1, 99])
        return float(lo), float(hi)
    return Domain(mag=rng(mag), log_n=rng(np.log10(n + 1e-4)), log_v=rng(np.log10(v + 1e-8)), log_f=rng(np.log10(f_total + 1e-6)))


def fit_recovery(mag: ArrayLike, n: ArrayLike, v: ArrayLike, f_total: ArrayLike, recovered: ArrayLike, k: float = 4.0,
                 band: str = "", trained_on: str = "", fixed: dict[str, float] | None = None) -> Formula:
    """Maximum-likelihood fit of s0, c1, Ac, Ab, p0 and w to recovered flags. `fixed` pins any of them (by name)."""
    mag, n, v, f_total = (np.asarray(a, float) for a in (mag, n, v, f_total))
    y = np.asarray(recovered, float)
    fixed = dict(fixed or {})
    names = [q for q in ("s0", "c1", "ac", "ab", "p0", "w") if q not in fixed]
    f = flux(mag)
    # starting point: sky noise from the magnitude where half the stars come back; areas of a 0.1 arcsec beam
    m_half = float(np.median(mag[(y == 0)])) if (y == 0).any() else float(mag.max())
    start = {"s0": float(flux(m_half)) / k, "c1": 1e-4, "ac": 0.02, "ab": 0.02, "p0": 0.97, "w": 0.3}

    def unpack(theta: NDArray) -> dict[str, float]:
        q = dict(fixed)
        for name, t in zip(names, theta, strict=True):
            q[name] = float(special.expit(t)) if name == "p0" else float(np.exp(t))
        return q

    def nll(theta: NDArray) -> float:
        q = unpack(theta)
        nz = np.sqrt(q["s0"] ** 2 + q["c1"] * f_total + q["ac"] * v)
        p = q["p0"] * np.exp(-q["ab"] * n) * special.ndtr(np.log(f / (k * nz)) / q["w"])
        p = np.clip(p, 1e-6, 1 - 1e-6)
        return float(-(y * np.log(p) + (1 - y) * np.log1p(-p)).mean())

    x0 = np.array([special.logit(start[q]) if q == "p0" else np.log(start[q]) for q in names])
    best = min((optimize.minimize(nll, x0 + d, method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-4, "fatol": 1e-8})
                for d in (0.0, 1.0, -1.0)), key=lambda r: r.fun)
    q = unpack(best.x)
    return Formula(s0=q["s0"], c1=q["c1"], ac=q["ac"], ab=q["ab"], p0=q["p0"], w=q["w"], k=k, band=band, trained_on=trained_on,
                   domain=_domain(mag, n, v, f_total))


def fit_kernel(p: Formula, mag: ArrayLike, v: ArrayLike, f_total: ArrayLike, dmag: ArrayLike, step: float = 0.5, min_n: int = 200) -> Formula:
    """Fit a, floor and b to the offset and scatter of recovered stars (output minus input), binned by predicted
    noise-to-signal so that crowded and sparse stars of one magnitude are not averaged together. Returns a new Formula."""
    mag, v, f_total, dmag = (np.asarray(a, float) for a in (mag, v, f_total, dmag))
    ok = np.isfinite(dmag)
    x = np.log10(POGSON * noise(p, v[ok], f_total[ok]) / flux(mag[ok]))
    d = pd.DataFrame({"b": np.floor(x / (step * 0.4)).astype(int), "x": x, "d": dmag[ok]})
    rows = []
    for _, g in d.groupby("b"):
        if len(g) >= min_n:
            p16, p50, p84 = np.percentile(g.d, [16, 50, 84])
            rows.append((10 ** float(g.x.median()), p50, (p84 - p16) / 2, len(g)))
    if len(rows) < 3:
        return p
    s, off, sc, cnt = (np.array(c, float) for c in zip(*rows, strict=True))
    wts = np.sqrt(cnt)
    (a2, fl2), _ = optimize.nnls(np.c_[s ** 2, np.ones_like(s)] * wts[:, None], sc ** 2 * wts)
    b = float(-POGSON * (off * s ** 2 * wts).sum() / (s ** 4 * wts).sum())       # offset = −b·s²/1.086, least squares
    out = Formula(**{**asdict(p), "domain": p.domain})
    out.a, out.floor, out.b = float(np.sqrt(a2)), float(np.sqrt(fl2)), b
    return out


def in_domain(p: Formula, mag: ArrayLike, n: ArrayLike, v: ArrayLike, f_total: ArrayLike) -> NDArray[np.bool_]:
    """Whether each query lies inside the range of inputs the training stars covered. False means extrapolated."""
    d = p.domain
    mag, n, v, f_total = (np.asarray(a, float) for a in (mag, n, v, f_total))
    if not np.isfinite(d.mag[0]):
        return np.zeros(mag.shape, bool)
    return ((mag >= d.mag[0]) & (mag <= d.mag[1]) & (np.log10(n + 1e-4) <= d.log_n[1]) & (np.log10(v + 1e-8) <= d.log_v[1])
            & (np.log10(f_total + 1e-6) >= d.log_f[0]) & (np.log10(f_total + 1e-6) <= d.log_f[1]))


# ---------------------------------------------------------------- a card for a catalogue

def card(p: Formula, x: ArrayLike, y: ArrayLike, mag: ArrayLike, classes: int = 3, mag_step: float = 0.25, cell: float = 2.0,
         fainter_by: float = 2.5) -> dict:
    """A completeness card for a catalogue: for the whole field and for `classes` equal-area classes of local crowding,
    the predicted completeness curve, its 50% and 90% magnitudes, and the offset and scatter along it.

    The curve at magnitude m is the formula averaged over the field's cells (weighted by area, not by stars: it answers
    "a star of magnitude m put anywhere in this class", as an artificial-star test does). It runs from the brightest
    catalogued star to `fainter_by` mag beyond the catalogue's faintest. Each row carries `extrapolated`: True when
    more than a tenth of the cells there are outside the training domain. The limits carry the same flag.
    """
    dm = DensityMap(x, y, mag, cell=cell, mag_step=mag_step)
    gx, gy = np.meshgrid(dm.x0 + (np.arange(dm.nx) + 0.5) * cell, dm.y0 + (np.arange(dm.ny) + 0.5) * cell, indexing="ij")
    gx, gy = gx.ravel(), gy.ravel()
    mags = np.arange(np.floor(np.nanmin(np.asarray(mag, float))), np.nanmax(np.asarray(mag, float)) + fainter_by, mag_step)
    ref = float(np.nanpercentile(np.asarray(mag, float), 50))
    n_ref, _, _ = dm.at(gx, gy, np.full(gx.shape, ref))
    edges = np.quantile(n_ref, np.linspace(0, 1, classes + 1))
    cls = np.clip(np.searchsorted(edges, n_ref, side="right") - 1, 0, classes - 1)
    rows, limits = [], []
    for name, sel in [("all", np.ones(len(gx), bool))] + [(f"crowding {i + 1} of {classes}", cls == i) for i in range(classes)]:
        cs, ex = [], []
        for m in mags:
            mm = np.full(int(sel.sum()), m)
            n, v, ft = dm.at(gx[sel], gy[sel], mm)
            pr = recovery(p, mm, n, v, ft)
            out = float(1 - in_domain(p, mm, n, v, ft).mean())
            cs.append(float(pr.mean()))
            ex.append(out > 0.1)
            rows.append({"class": name, "mag": float(m), "completeness": cs[-1], "offset": float(np.median(offset(p, mm, v, ft))),
                         "scatter": float(np.median(scatter(p, mm, v, ft))), "outside_domain": out, "extrapolated": bool(out > 0.1)})
        lim = {"class": name, "cells": int(sel.sum()), "n_ref_per_arcsec2": float(np.median(n_ref[sel]))}
        for level in (0.5, 0.9):
            mx = crossing(mags, cs, level)
            near = int(np.argmin(np.abs(mags - mx))) if np.isfinite(mx) else -1
            lim[f"m{int(level * 100)}"] = mx
            lim[f"m{int(level * 100)}_extrapolated"] = bool(ex[near]) if near >= 0 else True
        limits.append(lim)
    t = pd.DataFrame(rows)
    return {"table": t, "limits": pd.DataFrame(limits), "band": p.band, "trained_on": p.trained_on, "n_stars": dm.n_stars,
            "reference_mag": ref, "valid_mag": p.domain.mag, "any_extrapolated": bool(t.extrapolated.any())}
