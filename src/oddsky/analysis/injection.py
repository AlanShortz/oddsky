"""Injection and recovery: what fraction of events of a given kind would a search have found?

A search has a result only when it says what it would have found (docs/failures.yaml, `no_sensitivity_statement`).
The way to say it is to put synthetic events into real light curves, at their real dates and with their real noise,
run the same detection code and cuts, and count. This module holds the parts that do not depend on the survey:

- `trapezoid`: the dimming of an occultation in magnitudes as a function of time;
- `dim`: apply a dimming to measured magnitudes and signal-to-noise ratios, with the extra noise a fainter source has;
- `gather`: build a batch of trial light curves from a table of real ones without a Python loop;
- `binomial_interval` and `recovery`: recovered fractions with exact (Clopper-Pearson) intervals;

and one survey-specific driver, `neowise_trials`, which runs `oddsky.sky.neowise_fade.detect` on injected NEOWISE
frames. Everything is pure: arrays in, arrays out; randomness enters only through a `numpy.random.Generator`.

What the frame model does not do: it scales each frame's signal-to-noise with the flux and drops a measurement
that falls below the detector's limit, but it does not re-run source detection or the association of a faint,
noisier position with its catalogue source. Depths that leave a star near the detection limit are therefore the
least certain part of any efficiency computed here.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray
from scipy import stats

from ..sky import neowise_fade as nf

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


def trapezoid(t: ArrayLike, t_mid: ArrayLike, duration: ArrayLike, depth: ArrayLike, edge: float = 0.1) -> FloatArray:
    """Dimming in magnitudes at times `t` of an event centred on `t_mid` that lasts `duration` in all.

    Ingress and egress each take a fraction `edge` of the duration (linear in magnitude); the floor is `depth`.
    Arguments broadcast, so one call serves many events.
    """
    if not 0.0 <= edge <= 0.5:
        raise ValueError("edge must lie in [0, 0.5]")
    t, t_mid, duration, depth = (np.asarray(x, dtype="float64") for x in (t, t_mid, duration, depth))
    if np.any(duration <= 0):
        raise ValueError("duration must be positive")
    x = 0.5 - np.abs(t - t_mid) / duration          # 0 at either end of the event, 0.5 at its middle
    ramp = np.ones_like(x) if edge == 0 else np.clip(x / edge, 0.0, 1.0)
    return np.where(x > 0, ramp, 0.0) * depth


def dim(mag: ArrayLike, snr: ArrayLike, delta: ArrayLike, rng: np.random.Generator) -> tuple[FloatArray, FloatArray]:
    """Magnitudes and signal-to-noise ratios after dimming each point by `delta` magnitudes.

    The noise of a frame is taken as fixed in flux (background-limited), so the ratio falls with the flux and the
    magnitude gains Gaussian noise of variance (1.0857 / snr_new)^2 - (1.0857 / snr_old)^2. Points with no dimming
    are returned unchanged; a missing magnitude or ratio stays missing.
    """
    mag, snr, delta = (np.asarray(x, dtype="float64") for x in (mag, snr, delta))
    if np.any(delta < 0):
        raise ValueError("delta must be non-negative (this models dimming only)")
    new_snr = snr * 10.0 ** (-0.4 * delta)
    with np.errstate(divide="ignore", invalid="ignore"):
        var = (1.0857 / new_snr) ** 2 - (1.0857 / snr) ** 2
    sigma = np.sqrt(np.clip(np.nan_to_num(var, nan=0.0, posinf=0.0), 0.0, 25.0))
    return mag + delta + rng.normal(0.0, 1.0, size=mag.shape) * sigma, new_snr


def gather(starts: ArrayLike, counts: ArrayLike, pick: ArrayLike) -> tuple[IntArray, IntArray]:
    """Row numbers of a batch of trials drawn from a table whose rows are grouped by object.

    Object i owns rows starts[i] .. starts[i] + counts[i] - 1. `pick` lists the object of each trial (repeats
    allowed). Returns (rows, trial): the rows to take, and the trial each belongs to.
    """
    starts, counts, pick = (np.asarray(x, dtype=np.int64) for x in (starts, counts, pick))
    n = counts[pick]
    trial = np.repeat(np.arange(pick.size, dtype=np.int64), n)
    first = np.cumsum(n) - n
    rows = np.repeat(starts[pick], n) + (np.arange(int(n.sum()), dtype=np.int64) - np.repeat(first, n))
    return rows, trial


def binomial_interval(k: ArrayLike, n: ArrayLike, cl: float = 0.68) -> tuple[FloatArray, FloatArray]:
    """Exact (Clopper-Pearson) central interval for a fraction k of n. With n = 0 the interval is [0, 1]."""
    if not 0.0 < cl < 1.0:
        raise ValueError("cl must lie in (0, 1)")
    k, n = np.asarray(k, dtype="float64"), np.asarray(n, dtype="float64")
    if np.any(k < 0) or np.any(k > n):
        raise ValueError("need 0 <= k <= n")
    a = (1.0 - cl) / 2.0
    with np.errstate(invalid="ignore"):
        lo = np.where(k > 0, stats.beta.ppf(a, k, n - k + 1), 0.0)
        hi = np.where(k < n, stats.beta.ppf(1.0 - a, k + 1, n - k), 1.0)
    return np.nan_to_num(lo, nan=0.0), np.nan_to_num(hi, nan=1.0)


def recovery(trials: pd.DataFrame, by: Sequence[str], flag: str = "recovered", cl: float = 0.68) -> pd.DataFrame:
    """Recovered fraction per cell of `by`, with its binomial interval: columns n, k, eff, lo, hi."""
    g = trials.groupby(list(by), observed=True)[flag].agg(n="size", k="sum").reset_index()
    lo, hi = binomial_interval(g["k"], g["n"], cl)
    return g.assign(eff=g["k"] / g["n"], lo=lo, hi=hi)


def neowise_trials(frames: pd.DataFrame, starts: ArrayLike, counts: ArrayLike, expected: NDArray[np.bool_],
                   multi_frac: ArrayLike, trials: pd.DataFrame, rng: np.random.Generator,
                   cuts: nf.FadeCuts = nf.CUTS, edge: float = 0.1) -> pd.DataFrame:
    """Run the H-0025 detector on NEOWISE frames with one synthetic occultation per trial.

    `frames` holds real stars' frames grouped by star (columns mjd, ep, w1, w2, s1, s2, g1, g2, nbx); star i owns
    rows starts[i] .. starts[i] + counts[i] - 1, and row i of `expected` (stars x epochs) and of `multi_frac`.
    `trials` has one row per trial: `star`, `t_mid` (MJD), `duration` (days), `depth` (mag in W1) and `chroma`
    (the W2 depth as a fraction of the W1 depth; 1 is grey). A depth of zero leaves the star as observed, which
    is how the unaltered false-alarm rate is measured with the same code. Returns the detector's row per trial.
    """
    pick = trials["star"].to_numpy(dtype=np.int64)
    rows, trial = gather(starts, counts, pick)
    f = frames.iloc[rows].reset_index(drop=True)
    f["star"] = trial
    d1 = trapezoid(f["mjd"].to_numpy(), trials["t_mid"].to_numpy()[trial], trials["duration"].to_numpy()[trial],
                   trials["depth"].to_numpy()[trial], edge)
    d2 = d1 * trials["chroma"].to_numpy()[trial]
    f["w1"], f["s1"] = dim(f["w1"], f["s1"], d1, rng)
    f["w2"], f["s2"] = dim(f["w2"], f["s2"], d2, rng)
    va = nf.visit_arrays(f, len(trials), expected.shape[1], cuts)
    return nf.detect(va, np.asarray(expected)[pick], np.asarray(multi_frac, dtype="float64")[pick], cuts)
