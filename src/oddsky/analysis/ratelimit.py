"""From "we searched and found n" to a limit on a rate: exposure, efficiency and Poisson limits.

A search that finds nothing says something only once its sensitivity is written down. The number
that carries it is the efficiency-weighted exposure E: the count the search would have recorded if
the rate were one per unit (one event per star per year, or "every core collapse fails"). With E
in hand, n observed events limit the rate r through N ~ Poisson(r * E).

Three limits are offered, because they answer slightly different questions:

- `poisson_upper_limit` / `rate_upper_limit`: the classical (Garwood) limit for a known exposure.
  Zero events at 90% give the textbook 2.303 / E.
- `marginal_upper_limit`: the same construction with the exposure uncertain. Given Monte Carlo
  draws E_i (from `beta_efficiency`, `lognormal_factor`, or anything else), it returns the rate at
  which the coverage probability averaged over the draws, mean_i P(N <= n | r * E_i), falls to
  1 - cl (the Cousins & Highland 1992 prescription). By Jensen's inequality it is never tighter
  than the limit at the mean exposure.
- `bayes_upper_limit`: the posterior quantile of r for a stated prior ("flat" in r, or "jeffreys",
  r^-1/2), with the same draws marginalised, and an optional physical ceiling `rate_max` (a
  fraction cannot exceed 1). With a flat prior, no ceiling and a known exposure it equals the
  classical limit. With a ceiling, an uninformative search returns the prior's own quantile
  (0.9 * rate_max at 90% for a flat prior): compare against `prior_upper_limit` before calling
  the result a constraint.

`transformed_upper_limit` covers the case where the expected count is not linear in the
parameter, e.g. f / (1 - f) when the exposure is normalised to events that did *not* fail.

Everything here is pure: numbers and arrays in, numbers out, no I/O. Randomness enters only
through an explicit `numpy.random.Generator`.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize, stats

FloatArray = NDArray[np.float64]

PRIORS = ("flat", "jeffreys")


def _check_cl(cl: float) -> None:
    if not 0.0 < cl < 1.0:
        raise ValueError(f"confidence level must be in (0, 1), got {cl}")


def _check_n(n: int) -> None:
    if n < 0 or int(n) != n:
        raise ValueError(f"observed count must be a non-negative integer, got {n}")


def _exposures(exposure: ArrayLike) -> FloatArray:
    e = np.atleast_1d(np.asarray(exposure, dtype=float)).ravel()
    if e.size == 0 or not np.all(np.isfinite(e)) or np.any(e < 0):
        raise ValueError("exposures must be finite and non-negative")
    return e


def poisson_upper_limit(n: int, cl: float = 0.90) -> float:
    """Classical one-sided upper limit on a Poisson mean after observing `n` events.

    The Garwood (1936) limit: the mean mu at which P(N <= n | mu) = 1 - cl, equal to half the
    `cl` quantile of chi-squared with 2(n + 1) degrees of freedom. n = 0 gives -ln(1 - cl):
    2.303 at 90%, 2.996 at 95%.
    """
    _check_n(n)
    _check_cl(cl)
    return float(0.5 * stats.chi2.ppf(cl, 2 * (n + 1)))


def poisson_lower_limit(n: int, cl: float = 0.90) -> float:
    """Classical one-sided lower limit on a Poisson mean after observing `n` events.

    The mean at which P(N >= n | mu) = 1 - cl; zero when n = 0.
    """
    _check_n(n)
    _check_cl(cl)
    if n == 0:
        return 0.0
    return float(0.5 * stats.chi2.ppf(1.0 - cl, 2 * n))


def weighted_exposure(rate_weight: ArrayLike, efficiency: ArrayLike) -> FloatArray:
    """Efficiency-weighted exposure, summed over the last axis.

    `rate_weight` is, per unit searched (galaxy, field, star), the number of events expected at
    unit rate with perfect efficiency (e.g. core collapses per year times years searched).
    `efficiency` is the probability that such an event is found, in [0, 1]. The two broadcast, so
    `efficiency` may carry a leading axis of Monte Carlo draws; the result then has one exposure
    per draw.
    """
    w = np.asarray(rate_weight, dtype=float)
    eps = np.asarray(efficiency, dtype=float)
    if np.any(w < 0) or not np.all(np.isfinite(w)):
        raise ValueError("rate weights must be finite and non-negative")
    if np.any(eps < 0) or np.any(eps > 1) or not np.all(np.isfinite(eps)):
        raise ValueError("efficiencies must lie in [0, 1]")
    return np.atleast_1d(np.sum(w * eps, axis=-1)).astype(float)


def beta_efficiency(
    recovered: ArrayLike,
    injected: ArrayLike,
    size: int,
    rng: np.random.Generator,
    prior: tuple[float, float] = (1.0, 1.0),
) -> FloatArray:
    """Posterior draws of efficiencies measured by injection: k recovered of n injected.

    Each cell is Beta(k + a, n - k + b) with prior Beta(a, b) (uniform by default). Returns an
    array of shape (size, *cells). A cell with n = 0 returns the prior, which is rarely what a
    limit should rest on: set unmeasured cells to zero upstream instead.
    """
    k = np.asarray(recovered, dtype=float)
    n = np.asarray(injected, dtype=float)
    if np.any(k < 0) or np.any(k > n):
        raise ValueError("need 0 <= recovered <= injected")
    a, b = prior
    return rng.beta(k + a, n - k + b, size=(size, *k.shape)).astype(float)


def lognormal_factor(sigma_dex: float, size: int, rng: np.random.Generator) -> FloatArray:
    """Draws of a multiplicative factor with median 1 and a scatter of `sigma_dex` dex."""
    if sigma_dex < 0:
        raise ValueError("sigma_dex must be non-negative")
    return np.power(10.0, rng.normal(0.0, sigma_dex, size)).astype(float)


def rate_upper_limit(n: int, exposure: float, cl: float = 0.90) -> float:
    """Classical upper limit on a rate for a known exposure: `poisson_upper_limit(n) / exposure`.

    Infinite when the exposure is zero.
    """
    if exposure < 0:
        raise ValueError("exposure must be non-negative")
    mu = poisson_upper_limit(n, cl)
    return math.inf if exposure == 0 else mu / exposure


def coverage(n: int, rate: float, exposure: ArrayLike) -> float:
    """P(N <= n) at `rate`, averaged over exposure draws: the quantity a limit sets to 1 - cl."""
    e = _exposures(exposure)
    return float(np.mean(stats.poisson.cdf(n, rate * e)))


def marginal_upper_limit(n: int, exposure: ArrayLike, cl: float = 0.90) -> float:
    """Upper limit on a rate with the exposure's uncertainty marginalised (Cousins & Highland).

    `exposure` holds Monte Carlo draws of the efficiency-weighted exposure. Returns the rate r
    with mean_i P(N <= n | r * E_i) = 1 - cl. A single draw reproduces `rate_upper_limit`.
    Infinite if a fraction of at least 1 - cl of the draws has zero exposure: then no rate,
    however large, is excluded at that level.
    """
    _check_n(n)
    _check_cl(cl)
    e = _exposures(exposure)
    if np.mean(e == 0) >= 1.0 - cl:
        return math.inf
    target = 1.0 - cl

    def g(r: float) -> float:
        return float(np.mean(stats.poisson.cdf(n, r * e))) - target

    hi = poisson_upper_limit(n, cl) / float(np.mean(e))
    for _ in range(200):
        if g(hi) < 0:
            break
        hi *= 2.0
    else:  # pragma: no cover - guarded by the zero-exposure test above
        return math.inf
    return float(optimize.brentq(g, 0.0, hi, xtol=1e-12 * hi, rtol=1e-10))


def _posterior_cdf(
    n: int,
    exposure: FloatArray,
    prior: str,
    transform: Callable[[FloatArray], FloatArray],
    lo: float,
    hi: float,
    grid: int,
) -> tuple[FloatArray, FloatArray]:
    """Posterior CDF of a parameter x in [lo, hi] with expected count transform(x) * E."""
    if prior not in PRIORS:
        raise ValueError(f"prior must be one of {PRIORS}, got {prior!r}")
    # midpoints: avoids the integrable r^-1/2 singularity of the Jeffreys prior at 0
    edges = np.linspace(lo, hi, grid + 1)
    x = 0.5 * (edges[:-1] + edges[1:])
    t = transform(x)
    like = np.empty_like(x)
    step = max(1, 2_000_000 // exposure.size)  # bounds memory at about 16 MB per block
    for a in range(0, x.size, step):
        mu = t[a : a + step, None] * exposure[None, :]
        # Poisson(n | mu) without its constant 1/n!, which the normalisation removes
        like[a : a + step] = np.mean(np.exp(-mu) * mu**n, axis=1)
    weight = np.ones_like(x) if prior == "flat" else 1.0 / np.sqrt(np.maximum(x - lo, 1e-300))
    dens = like * weight
    total = dens.sum()
    if not total > 0:
        raise ValueError("posterior has no mass on the grid")
    return edges[1:], np.cumsum(dens) / total


def _identity(x: FloatArray) -> FloatArray:
    return x


def bayes_upper_limit(
    n: int,
    exposure: ArrayLike,
    cl: float = 0.90,
    prior: str = "flat",
    rate_max: float | None = None,
    grid: int = 4000,
) -> float:
    """Bayesian upper limit (posterior quantile `cl`) on a rate, exposure marginalised.

    Posterior: p(r) proportional to prior(r) * mean_i Poisson(n | r * E_i) on [0, rate_max].
    `prior` is "flat" (uniform in r; for n = 0 and a known exposure the limit equals the classical
    2.303 / E at 90%) or "jeffreys" (r^-1/2; tighter at small n). Without `rate_max` the grid runs
    far enough to hold the posterior (at least 99.99% of a known-exposure posterior at the smallest
    non-zero exposure draw, which must then exist). With `rate_max`, remember that a search with
    no sensitivity returns `prior_upper_limit(cl, prior, rate_max)`.
    """
    _check_n(n)
    _check_cl(cl)
    e = _exposures(exposure)
    if rate_max is None:
        pos = e[e > 0]
        if pos.size < e.size:
            raise ValueError("zero-exposure draws need a rate_max: the posterior is improper")
        e_lo = float(np.quantile(pos, 0.001))
        hi = float(stats.gamma.ppf(0.9999, n + 1)) / e_lo
    else:
        if rate_max <= 0:
            raise ValueError("rate_max must be positive")
        hi = float(rate_max)
    xs, cdf = _posterior_cdf(n, e, prior, _identity, 0.0, hi, grid)
    return float(np.interp(cl, cdf, xs))


def prior_upper_limit(cl: float = 0.90, prior: str = "flat", rate_max: float = 1.0) -> float:
    """The `cl` quantile of the prior alone on [0, rate_max]: what no data at all would give."""
    _check_cl(cl)
    if prior == "flat":
        return cl * rate_max
    if prior == "jeffreys":
        return cl**2 * rate_max
    raise ValueError(f"prior must be one of {PRIORS}, got {prior!r}")


def transformed_upper_limit(
    n: int,
    exposure: ArrayLike,
    transform: Callable[[FloatArray], FloatArray],
    cl: float = 0.90,
    lo: float = 0.0,
    hi: float = 1.0,
    prior: str = "flat",
    grid: int = 4000,
) -> tuple[float, float]:
    """Limits on a parameter x when the expected count is transform(x) * E, not x * E.

    Example: with the exposure normalised to the *successful* supernovae a sample produced, the
    expected number of failed ones is f / (1 - f) * E, and `transform = lambda f: f / (1 - f)`.
    `transform` must be non-decreasing on [lo, hi]. Returns (marginalised classical limit,
    Bayesian limit for `prior` on [lo, hi]). The classical limit is `math.inf` when even x = hi is
    not excluded at `cl`.
    """
    _check_n(n)
    _check_cl(cl)
    e = _exposures(exposure)
    xs, cdf = _posterior_cdf(n, e, prior, transform, lo, hi, grid)
    bayes = float(np.interp(cl, cdf, xs))
    target = 1.0 - cl

    def g(x: float) -> float:
        mu = float(transform(np.array([x]))[0]) * e
        return float(np.mean(stats.poisson.cdf(n, mu))) - target

    top = hi - (hi - lo) * 1e-9
    classical = math.inf if g(top) >= 0 else float(optimize.brentq(g, lo, top, xtol=1e-12))
    return classical, bayes


@dataclass(frozen=True)
class RateLimit:
    """One search turned into a statement about a rate.

    `exposure_*` summarise the Monte Carlo draws: the expected count at unit rate. `classical` is
    the limit at the median exposure, `marginal` the classical limit with the exposure's
    uncertainty folded in, `bayes` the posterior quantile for `prior` on [0, rate_max] and
    `prior_only` what that prior gives with no data. `informative` is False when the marginal
    limit lies at or beyond `rate_max`: the search then excludes nothing physical, and `bayes`
    is the prior speaking.
    """

    n: int
    cl: float
    exposure_median: float
    exposure_lo: float
    exposure_hi: float
    classical: float
    marginal: float
    bayes: float | None
    prior: str
    prior_only: float | None
    rate_max: float | None
    informative: bool


def rate_limit(
    n: int,
    exposure: ArrayLike,
    cl: float = 0.90,
    prior: str = "flat",
    rate_max: float | None = None,
) -> RateLimit:
    """All three limits for `n` events and exposure draws; `exposure_lo/hi` are 16% and 84%."""
    e = _exposures(exposure)
    med = float(np.median(e))
    marginal = marginal_upper_limit(n, e, cl)
    has_zero = bool(np.any(e == 0))
    blind = rate_max is None and has_zero
    bayes = None if blind else bayes_upper_limit(n, e, cl, prior, rate_max)
    return RateLimit(
        n=n,
        cl=cl,
        exposure_median=med,
        exposure_lo=float(np.quantile(e, 0.16)),
        exposure_hi=float(np.quantile(e, 0.84)),
        classical=rate_upper_limit(n, med, cl),
        marginal=marginal,
        bayes=bayes,
        prior=prior,
        prior_only=None if rate_max is None else prior_upper_limit(cl, prior, rate_max),
        rate_max=rate_max,
        informative=math.isfinite(marginal) and (rate_max is None or marginal < rate_max),
    )
