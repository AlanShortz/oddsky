"""Poisson rate limits with an uncertain exposure. Offline: numbers only."""

import math

import numpy as np
import pytest

from oddsky.analysis import ratelimit as rl


def test_zero_events_is_the_textbook_limit():
    assert rl.poisson_upper_limit(0, 0.90) == pytest.approx(-math.log(0.10), rel=1e-12)
    assert rl.poisson_upper_limit(0, 0.90) == pytest.approx(2.303, abs=5e-4)
    assert rl.poisson_upper_limit(0, 0.95) == pytest.approx(2.996, abs=5e-4)
    assert rl.rate_upper_limit(0, 4.0) == pytest.approx(2.302585 / 4.0, rel=1e-6)


def test_one_and_more_events():
    # Gehrels 1986, Table 1 (one-sided 90%): 3.890, 5.322, 6.681
    for n, mu in [(1, 3.890), (2, 5.322), (3, 6.681)]:
        assert rl.poisson_upper_limit(n, 0.90) == pytest.approx(mu, abs=1e-3)
    assert rl.poisson_lower_limit(0) == 0.0
    assert rl.poisson_lower_limit(1, 0.90) == pytest.approx(-math.log(0.90), rel=1e-9)
    assert rl.rate_upper_limit(1, 2.0) == pytest.approx(3.890 / 2.0, abs=1e-3)


def test_zero_exposure_excludes_nothing():
    assert rl.rate_upper_limit(0, 0.0) == math.inf
    assert rl.marginal_upper_limit(0, [0.0, 0.0]) == math.inf
    # 20% of the draws blind: a 90% limit cannot be reached, an 75% one can
    e = np.array([0.0, 5.0, 5.0, 5.0, 5.0])
    assert rl.marginal_upper_limit(0, e, 0.90) == math.inf
    assert math.isfinite(rl.marginal_upper_limit(0, e, 0.75))


def test_weighted_exposure_sums_and_broadcasts():
    w = np.array([2.0, 3.0, 5.0])
    assert rl.weighted_exposure(w, [1.0, 0.5, 0.0])[0] == pytest.approx(3.5)
    draws = np.array([[1.0, 1.0, 1.0], [0.0, 0.0, 0.2]])
    assert rl.weighted_exposure(w, draws) == pytest.approx([10.0, 1.0])
    with pytest.raises(ValueError):
        rl.weighted_exposure(w, [1.2, 0.5, 0.0])
    with pytest.raises(ValueError):
        rl.weighted_exposure([-1.0], [0.5])


def test_single_draw_matches_classical():
    for n in (0, 1, 3):
        assert rl.marginal_upper_limit(n, [7.0]) == pytest.approx(rl.rate_upper_limit(n, 7.0),
                                                                 rel=1e-8)


def test_limit_loosens_as_efficiency_uncertainty_grows():
    rng = np.random.default_rng(5)
    base = 10.0
    z = rng.normal(size=40000)
    limits = []
    for sigma in (0.0, 0.1, 0.3, 0.6):
        # lognormal with the MEAN held at `base`, so only the spread changes
        e = base * np.exp(sigma * z - 0.5 * sigma**2)
        e *= base / e.mean()
        limits.append(rl.marginal_upper_limit(0, e))
    assert limits[0] == pytest.approx(2.302585 / base, rel=1e-6)
    assert limits == sorted(limits)
    assert limits[-1] > 1.2 * limits[0]
    for n in (1, 2):
        e = base * np.exp(0.6 * z - 0.18)
        e *= base / e.mean()
        assert rl.marginal_upper_limit(n, e) > rl.rate_upper_limit(n, base)


def test_bayes_flat_prior_equals_classical_for_known_exposure():
    for n in (0, 1, 2):
        assert rl.bayes_upper_limit(n, [3.0], prior="flat") == pytest.approx(
            rl.rate_upper_limit(n, 3.0), rel=2e-3)


def test_bayes_jeffreys_is_tighter_than_flat():
    flat = rl.bayes_upper_limit(0, [3.0], prior="flat")
    jeff = rl.bayes_upper_limit(0, [3.0], prior="jeffreys")
    # Jeffreys, n = 0: Gamma(1/2) posterior, 90% quantile 1.353 / E
    assert jeff == pytest.approx(1.3528 / 3.0, rel=2e-2)
    assert jeff < flat


def test_bayes_with_ceiling_returns_the_prior_when_blind():
    assert rl.prior_upper_limit(0.90, "flat", 1.0) == pytest.approx(0.90)
    assert rl.prior_upper_limit(0.90, "jeffreys", 1.0) == pytest.approx(0.81)
    assert rl.bayes_upper_limit(0, [1e-6], rate_max=1.0) == pytest.approx(0.90, abs=1e-3)
    assert rl.bayes_upper_limit(0, [1e-6], prior="jeffreys", rate_max=1.0) == pytest.approx(
        0.81, abs=5e-3)
    # a strong search is unaffected by the ceiling
    assert rl.bayes_upper_limit(0, [100.0], rate_max=1.0) == pytest.approx(0.0230259, rel=2e-3)
    with pytest.raises(ValueError):
        rl.bayes_upper_limit(0, [0.0, 1.0])


def test_beta_efficiency_draws_and_seed():
    a = rl.beta_efficiency([5, 0], [10, 20], 4000, np.random.default_rng(1))
    b = rl.beta_efficiency([5, 0], [10, 20], 4000, np.random.default_rng(1))
    c = rl.beta_efficiency([5, 0], [10, 20], 4000, np.random.default_rng(2))
    assert a.shape == (4000, 2)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)
    assert a[:, 0].mean() == pytest.approx(6 / 12, abs=0.01)
    assert a[:, 1].mean() == pytest.approx(1 / 22, abs=0.005)
    assert np.all((a >= 0) & (a <= 1))
    with pytest.raises(ValueError):
        rl.beta_efficiency([11], [10], 5, np.random.default_rng(0))


def test_lognormal_factor_has_median_one():
    f = rl.lognormal_factor(0.2, 50001, np.random.default_rng(3))
    assert np.median(f) == pytest.approx(1.0, abs=0.01)
    assert np.std(np.log10(f)) == pytest.approx(0.2, abs=0.005)
    assert np.all(rl.lognormal_factor(0.0, 10, np.random.default_rng(3)) == 1.0)


def test_rate_limit_is_reproducible_and_flags_the_uninformative():
    def run(seed: int, scale: float) -> rl.RateLimit:
        rng = np.random.default_rng(seed)
        eps = rl.beta_efficiency([30, 4], [100, 100], 5000, rng)
        e = rl.weighted_exposure(np.array([2.0, 6.0]) * scale, eps)
        return rl.rate_limit(0, e * rl.lognormal_factor(0.2, 5000, rng), rate_max=1.0)

    assert run(23, 1.0) == run(23, 1.0)
    assert run(23, 1.0) != run(24, 1.0)
    weak = run(23, 1.0)  # exposure about 0.9: nothing excluded
    assert weak.exposure_median == pytest.approx(0.9, abs=0.15)
    assert not weak.informative
    assert weak.marginal > 1.0
    assert weak.bayes == pytest.approx(weak.prior_only, abs=0.12)
    strong = run(23, 50.0)
    assert strong.informative
    assert strong.classical < strong.marginal < 0.2
    assert strong.exposure_lo < strong.exposure_median < strong.exposure_hi


def test_transformed_limit_for_a_fraction_of_all_collapses():
    def odds(f):
        return f / (1.0 - f)

    # 6 successful SNe (known), no failed one: mu = f/(1-f) * 6 = 2.303 -> f = 0.277
    classical, bayes = rl.transformed_upper_limit(0, [6.0], odds)
    assert classical == pytest.approx(2.302585 / (6.0 + 2.302585), rel=1e-6)
    assert 0.0 < bayes < 1.0
    # an identity transform reproduces the linear case
    c2, b2 = rl.transformed_upper_limit(0, [6.0], lambda f: f)
    assert c2 == pytest.approx(rl.rate_upper_limit(0, 6.0), rel=1e-6)
    assert b2 == pytest.approx(rl.bayes_upper_limit(0, [6.0], rate_max=1.0), rel=1e-6)
    # no sensitivity: f/(1-f) diverges at 1, so the classical limit is always finite but near 1
    c3, _ = rl.transformed_upper_limit(0, [0.01], odds)
    assert 0.99 < c3 < 1.0
    c4, _ = rl.transformed_upper_limit(0, [0.5], lambda f: f)
    assert c4 == math.inf


def test_bad_arguments():
    with pytest.raises(ValueError):
        rl.poisson_upper_limit(-1)
    with pytest.raises(ValueError):
        rl.poisson_upper_limit(0, 1.0)
    with pytest.raises(ValueError):
        rl.marginal_upper_limit(0, [-1.0])
    with pytest.raises(ValueError):
        rl.bayes_upper_limit(0, [1.0], prior="haldane")
