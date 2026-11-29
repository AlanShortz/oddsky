"""A superseded catalogue is an epoch.

Two releases of one survey that average a star's brightness over nested intervals (Gaia DR2: the first 22 months; DR3: the
first 34) differ, for each star, by how its mean brightness in the added interval departs from the earlier mean. With the
scatter the later release reports, that separates three things for stars that have no published light curve: nothing
changed; the star varies, but quickly (the two means agree as well as its scatter allows); the star changed slowly (the
means disagree by nearly as much as its scatter permits).

    r   the difference of the two catalogue magnitudes, after removing what changed in the calibration
    z   r against measurement noise: is the change real?
    q   r against the largest difference the star's own scatter allows, between -1 and 1: is its variability slow?

Derived and tested on Gaia DR2 against DR3 in hunt H-0021, where it FAILED its preregistered check against the stars'
own transits (rank correlation 0.63 where 0.8 was required). What that hunt and its referee found:

- z selects sampled fast variability and differences between the two pipelines, not slow change. Do not select on z.
- A difference larger than the star's scatter allows (|q| > 1, `Q_VALID`) is not a nested mean: such stars agreed with
  their own transits 51-60% of the time. Use |q| <= 1 only.
- For stars without a published light curve, a ground test registered beforehand (T5) confirmed the sign of the
  difference for 83% of stars within the bound and 46% of stars outside it. q did not rank stars within the bound.
  The forecast in hunts/H-0021/predictions is graded by Gaia DR4; read its grade before relying on any of this.
- Catalogue means are weighted means, the published flux error behaves like a clipped estimate (for 15% of variables
  the scatter it implies is under half the rms of the star's transits), and counting CCD observations where transits
  are meant makes |q| about 5% too large. Pass transit counts where a release publishes them.

The functions take arrays, so they apply to any pair of nested releases with mean fluxes, flux errors and counts.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .stats import robust_std

OBS_PER_TRANSIT = 9.0  # Gaia: CCD observations in one field-of-view transit (astrometric field), on average
Q_VALID = 1.0          # |q| above this cannot be a difference of nested means (Cauchy-Schwarz); H-0021's E1 puts the break here


def c_star(bp_rp: np.ndarray, excess: np.ndarray) -> np.ndarray:
    """Corrected BP/RP flux excess factor C* (Riello et al. 2021, eq. 6 and Table 2): zero for an isolated point source."""
    x = np.asarray(bp_rp, float)
    f = np.where(x < 0.5, 1.154360 + 0.033772 * x + 0.032277 * x ** 2,
                 np.where(x < 4.0, 1.162004 + 0.011464 * x + 0.049255 * x ** 2 - 0.005879 * x ** 3,
                          1.057572 + 0.140537 * x))
    return np.asarray(excess, float) - f


def sigma_c_star(g: np.ndarray) -> np.ndarray:
    """The scatter of C* for well-behaved sources at magnitude G (Riello et al. 2021, eq. 18)."""
    return 0.0059898 + 8.817481e-12 * np.asarray(g, float) ** 7.618399


def per_obs_scatter(flux: np.ndarray, flux_error: np.ndarray, n_obs: np.ndarray) -> np.ndarray:
    """Scatter of single observations in magnitudes, from a mean flux, its error and the number of observations."""
    return 1.0857 * np.sqrt(np.asarray(n_obs, float)) * np.asarray(flux_error, float) / np.asarray(flux, float)


def binned_quantile(x: np.ndarray, y: np.ndarray, width: float, q: float, min_n: int = 30) -> np.ndarray:
    """For each element, the q-quantile of y among elements in its bin of x (bins of the given width). Bins with fewer
    than min_n elements take the value of the nearest bin that has enough."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    b = np.floor(x / width).astype(int)
    s = pd.DataFrame({"b": b, "y": y}).groupby("b").y.agg(["size", lambda v: np.nanquantile(v, q)])
    s.columns = ["n", "q"]
    good = s[s.n >= min_n]
    if good.empty:
        return np.full(x.shape, np.nanquantile(y, q))
    centres = good.index.to_numpy()
    nearest = centres[np.abs(b[:, None] - centres[None, :]).argmin(axis=1)] if len(centres) < 5000 else b
    return good.q.reindex(nearest).to_numpy()


def calibrate(m: np.ndarray, g: np.ndarray, colour: np.ndarray, group: np.ndarray, use: np.ndarray,
              dg: float = 0.1, dc: float = 0.1, min_n: int = 50) -> np.ndarray:
    """The part of the catalogue difference m that is calibration, not the star: the median of m over the stars in `use`
    in cells of magnitude and colour (a cell with fewer than min_n stars takes the median of its whole magnitude row),
    plus the median of what remains in each group (a patch of sky that shares a scanning pattern). Returned for every
    star, including those not in `use`."""
    d = pd.DataFrame({"m": np.asarray(m, float), "ig": np.floor(np.asarray(g, float) / dg).astype(int),
                      "ic": np.floor(np.asarray(colour, float) / dc).astype("int64"), "grp": np.asarray(group),
                      "use": np.asarray(use, bool)})
    u = d[d.use]
    cell = u.groupby(["ig", "ic"]).m.agg(["size", "median"])
    row = u.groupby("ig").m.median()
    c = d.join(cell, on=["ig", "ic"])
    c_gc = np.where(c["size"].fillna(0).to_numpy() >= min_n, c["median"].to_numpy(), d.ig.map(row).to_numpy())
    c_gc = np.where(np.isfinite(c_gc), c_gc, np.nanmedian(u.m))
    rest = d.m.to_numpy() - c_gc
    sky = pd.Series(rest[d.use.to_numpy()]).groupby(u.grp.to_numpy()).median()
    return c_gc + d.grp.map(sky).fillna(0.0).to_numpy()


def noise_floor(r: np.ndarray, v_phot: np.ndarray, quiet: np.ndarray, g: np.ndarray, width: float = 0.5) -> np.ndarray:
    """What the measurement-noise term does not explain, per magnitude bin: (robust scatter of r among quiet stars)^2
    minus their median v_phot, floored at zero. This is where changes of processing between the releases end up."""
    r, v, g = np.asarray(r, float), np.asarray(v_phot, float), np.asarray(g, float)
    b = np.floor(g / width).astype(int)
    f2 = np.zeros_like(r)
    for k in np.unique(b):
        sel = (b == k) & np.asarray(quiet, bool) & np.isfinite(r)
        if sel.sum() >= 30:
            f2[b == k] = max(robust_std(r[sel]) ** 2 - np.median(v[sel]), 0.0)
        else:
            f2[b == k] = np.nan
    return f2


def significance(r, sigma_phot, n_short, n_long, floor2) -> np.ndarray:
    """z: the change of the mean against measurement noise (and the floor). Is the change real?"""
    v = np.asarray(sigma_phot, float) ** 2 * (1.0 / np.asarray(n_short, float) - 1.0 / np.asarray(n_long, float))
    return np.asarray(r, float) / np.sqrt(v + np.asarray(floor2, float))


def slowness(r, s_long, sigma_phot, n_short, n_long, detect: float = 1.5) -> np.ndarray:
    """q in [-1, 1]: the change of the mean as a fraction of the largest change the star's own variability allows.

    If x_i are the per-transit magnitudes of the long release, with population variance A^2, and the short release is
    the mean of the first N_short of them, then (mean_long - mean_short)^2 <= A^2 (N_long - N_short)/N_short
    (Cauchy-Schwarz), with equality for a step at the boundary. A linear trend gives sqrt(3 f (1 - f)), with f the short
    interval as a fraction of the long: 0.87 at f = 1/2, 0.83 for Gaia DR2 in DR3. Independent variations give an rms of
    1/sqrt(N_long) in transits. n_short and n_long should be transits; CCD counts make |q| about 5% high for Gaia. NaN where the star's scatter is not detectably above the measurement noise (s_long <= detect x
    sigma_phot): there is no variability to apportion."""
    s, sp = np.asarray(s_long, float), np.asarray(sigma_phot, float)
    n2, n3 = np.asarray(n_short, float), np.asarray(n_long, float)
    a2 = s ** 2 - sp ** 2
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.asarray(r, float) / np.sqrt(a2 * (n3 - n2) / n2)
    return np.where((s > detect * sp) & (n3 > n2), q, np.nan)


def trend_to_difference(slope_per_yr: float, t_short_d: float = 668.0, t_long_d: float = 1038.0) -> float:
    """The difference of means (long minus short) for a linear change, uniform sampling: slope x (T_long - T_short)/2."""
    return slope_per_yr * (t_long_d - t_short_d) / 2.0 / 365.25


def simulate_pair(mag_of_t, n_transits_long: int = 30, t_short_d: float = 668.0, t_long_d: float = 1038.0,
                  sigma_ccd: float = 0.004, rng: np.random.Generator | None = None) -> dict:
    """One star as two nested releases would publish it. `mag_of_t` maps days to magnitudes. Transits fall uniformly
    over the long interval, each with OBS_PER_TRANSIT observations of noise sigma_ccd. Returns the quantities the
    functions above take (the difference of mean magnitudes, per-observation scatter of the long release, counts)."""
    rng = rng or np.random.default_rng()
    t = np.sort(rng.uniform(0.0, t_long_d, n_transits_long))
    k = int(OBS_PER_TRANSIT)
    obs_t = np.repeat(t, k)
    obs = np.asarray(mag_of_t(obs_t), float) + rng.normal(0.0, sigma_ccd, obs_t.size)
    short = obs_t <= t_short_d
    return {"r": float(obs.mean() - obs[short].mean()), "s_long": float(obs.std()), "n_long": int(obs.size),
            "n_short": int(short.sum())}
