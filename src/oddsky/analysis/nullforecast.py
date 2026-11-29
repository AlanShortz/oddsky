"""Would the forecast also have passed if nothing new happened? A persistence null for a Check.

A sealed prediction that comes true is evidence for its hypothesis only if it could have failed.
"The median stays brighter than 16.4" is no test of a star that has been brighter than 16.4 for
ten years. This module measures that: it slides a Check's whole geometry (window, and baseline if
any, with their offset fixed) back through the data the forecaster could see, grades every
placement with the grader the real prediction will meet (`oddsky.tools.evaluate`), and reports
the fraction that came out true. That fraction, with a Laplace correction, is p0: the probability
a forecaster who knows only "the star keeps doing what it did" would give.

What it is not. It is one null of many: it knows nothing of periods, trends or physics, so a
correct timing forecast of a periodic eclipse beats it (as it should), and a star caught
mid-event at the cutoff has a past that does not look like its present. Placements overlap
(the step is half a window), so `n` is a count of placements, not of independent trials, and p0
is less certain than (k + 1) / (n + 2) suggests. Fewer than `min_placements` gradeable placements
give no null at all, never a guess.

Everything here is pure: frames and numbers in, numbers out, no I/O.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..case.model import Check, Resolution

Grader = Callable[[Check, Callable[[str], pd.DataFrame]], Resolution]

MIN_STEP_DAYS = 5.0
MIN_PLACEMENTS = 5


@dataclass(frozen=True)
class Null:
    """The persistence null of one Check.

    p0 is None when no null is available; `reason` then says why. n counts gradeable placements,
    k_true those that came out true, n_unresolvable those dropped for too few points.
    """

    p0: float | None
    n: int = 0
    k_true: int = 0
    n_unresolvable: int = 0
    step: float | None = None
    span: tuple[float, float] | None = None
    reason: str = ""


def shift_check(check: Check, days: float) -> Check:
    """The same Check moved `days` later (negative = earlier): window and baseline move together."""
    base = tuple(x + days for x in check.baseline) if check.baseline else None
    return check.model_copy(update={"start": check.start + days, "end": check.end + days,
                                    "baseline": base})


def placements(check: Check, span: tuple[float, float], min_step: float = MIN_STEP_DAYS) -> list[Check]:
    """Every earlier placement of the Check that fits inside `span` = (first, last) time of the data.

    Shifts are -(k * step), k = 1, 2, ..., step = max(window length / 2, min_step). A placement is
    kept when its window and its baseline both lie entirely inside the span. The Check's own
    placement (k = 0) is never included: it is the thing being forecast.
    """
    step = max((check.end - check.start) / 2.0, min_step)
    lo = min(check.start, check.baseline[0]) if check.baseline else check.start
    hi = max(check.end, check.baseline[1]) if check.baseline else check.end
    first, last = span
    out = []
    k = max(1, math.ceil((hi - last) / step))
    while lo - k * step >= first:
        if hi - k * step <= last:
            out.append(shift_check(check, -k * step))
        k += 1
    return out


def persistence_null(check: Check, data: pd.DataFrame, cutoff: float | None = None, *,
                     min_placements: int = MIN_PLACEMENTS, min_step: float = MIN_STEP_DAYS,
                     grade: Grader | None = None) -> Null:
    """p0 for `check` from the usable points of its series (`data`: columns t_mjd, mag, ...).

    Only rows with t_mjd < cutoff are used (all rows when cutoff is None). Unresolvable
    placements are dropped; with fewer than `min_placements` left there is no null.
    Otherwise p0 = (k_true + 1) / (n + 2).
    """
    if grade is None:
        from ..tools import evaluate as grade  # late: tools imports this package
    df = data if cutoff is None else data[data.t_mjd < cutoff]
    if df.empty:
        return Null(p0=None, reason="no data before the cutoff")
    df = df.sort_values("t_mjd", kind="stable")
    t = df.t_mjd.to_numpy(float)
    span = (float(t[0]), float(t[-1]))
    step = max((check.end - check.start) / 2.0, min_step)
    n = k_true = n_unres = 0
    for c in placements(check, span, min_step):
        # Hand the grader only the rows this placement can touch; it selects from them as usual.
        lo = min(c.start, c.baseline[0]) if c.baseline else c.start
        hi = max(c.end, c.baseline[1]) if c.baseline else c.end
        part = df.iloc[np.searchsorted(t, lo, "left"):np.searchsorted(t, hi, "right")]
        r = grade(c, lambda _series, _part=part: _part)
        if r.outcome == "unresolvable":
            n_unres += 1
            continue
        n += 1
        k_true += r.outcome == "true"
    if n < min_placements:
        return Null(p0=None, n=n, k_true=int(k_true), n_unresolvable=n_unres, step=step, span=span,
                    reason=f"only {n} gradeable placements before the cutoff (need {min_placements})")
    return Null(p0=(k_true + 1) / (n + 2), n=n, k_true=int(k_true), n_unresolvable=n_unres,
                step=step, span=span)


def brier(p: Sequence[float], outcome: Sequence[float]) -> float:
    """Mean squared error of stated probabilities against outcomes (1 = true, 0 = false)."""
    p_, o_ = np.asarray(p, float), np.asarray(outcome, float)
    return float(np.mean((p_ - o_) ** 2)) if len(p_) else float("nan")


def skill(p: Sequence[float], p0: Sequence[float], outcome: Sequence[float]) -> float:
    """Brier skill against the null: 1 - BS(p) / BS(p0). 0 = no better, negative = worse; nan if BS(p0) = 0."""
    ref = brier(p0, outcome)
    return 1.0 - brier(p, outcome) / ref if ref > 0 else float("nan")


def realised_bits(p: Sequence[float], p0: Sequence[float], outcome: Sequence[float]) -> float:
    """Total evidence the outcomes gave for the forecaster over the null: sum of log2(P(outcome) / P0(outcome)).

    A forecast that put probability 0 on what happened makes this minus infinity.
    """
    p_, q_, o_ = np.asarray(p, float), np.asarray(p0, float), np.asarray(outcome, float)
    num, den = np.where(o_ == 1, p_, 1 - p_), np.where(o_ == 1, q_, 1 - q_)
    with np.errstate(divide="ignore"):
        return float(np.sum(np.log2(num) - np.log2(den))) if len(p_) else 0.0


def expected_bits(p: float, p0: float) -> float:
    """What the test is expected to tell us if the forecaster is right: KL(p || p0) in bits.

    p * log2(p / p0) + (1 - p) * log2((1 - p) / (1 - p0)). Zero when the forecast equals the null:
    then the outcome, whichever way it goes, cannot tell the hypothesis from persistence.
    """
    def term(a: float, b: float) -> float:
        return 0.0 if a == 0 else (math.inf if b == 0 else a * math.log2(a / b))

    return term(p, p0) + term(1 - p, 1 - p0)


def clustered_bootstrap(clusters: Sequence[Hashable], stat: Callable[[np.ndarray], float], *,
                        n_resamples: int = 10_000, seed: int = 22,
                        interval: float = 0.90) -> tuple[float, float, int]:
    """Percentile interval of `stat` when whole clusters (stars), not rows, are resampled.

    `clusters[i]` labels row i; `stat` takes an array of row indices (with repeats) and returns a
    number. Returns (low, high, number of resamples where stat was not finite); those are left out.
    """
    labels = np.asarray(clusters, dtype=object)
    names = list(dict.fromkeys(labels.tolist()))
    rows = [np.flatnonzero(labels == c) for c in names]
    if not names:
        return (float("nan"), float("nan"), 0)
    rng = np.random.default_rng(seed)
    vals = np.empty(n_resamples)
    for i in range(n_resamples):
        pick = rng.integers(0, len(names), len(names))
        vals[i] = stat(np.concatenate([rows[j] for j in pick]))
    ok = np.isfinite(vals)
    if not ok.any():
        return (float("nan"), float("nan"), int((~ok).sum()))
    a = (1 - interval) / 2
    lo, hi = np.quantile(vals[ok], [a, 1 - a])
    return (float(lo), float(hi), int((~ok).sum()))
