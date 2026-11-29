"""The release-difference instrument on simulated stars: what z and q do for quiet, fast and slow stars."""

import numpy as np

from oddsky.analysis import releasediff as rd

SIG = 0.004


def _many(mag_of_t, n=400, seed=0, **kw):
    rng = np.random.default_rng(seed)
    sims = [rd.simulate_pair(mag_of_t(rng), sigma_ccd=SIG, rng=rng, **kw) for _ in range(n)]
    out = {k: np.array([s[k] for s in sims]) for k in sims[0]}
    out = {k: v[out["n_short"] > 30] for k, v in out.items()}
    out["z"] = rd.significance(out["r"], SIG, out["n_short"], out["n_long"], 0.0)
    out["q"] = rd.slowness(out["r"], out["s_long"], SIG, out["n_short"], out["n_long"])
    return out


def test_quiet_star_has_unit_z_and_no_q():
    s = _many(lambda rng: (lambda t: np.zeros_like(t)))
    assert 0.85 < s["z"].std() < 1.15 and abs(s["z"].mean()) < 0.15
    assert np.isnan(s["q"]).mean() > 0.95            # nothing to apportion


def test_fast_variable_is_small_in_q_whatever_its_amplitude():
    for amp in (0.05, 0.5):
        def star(rng, a=amp):
            phase = rng.uniform(0, 6.28)
            return lambda t: a * np.sin(2 * np.pi * t / 0.57 + phase)

        s = _many(star)
        q = s["q"][np.isfinite(s["q"])]
        assert len(q) > 300 and np.all(np.abs(q) <= 1.0)
        assert 0.10 < q.std() < 0.26                 # 1/sqrt(30 transits) = 0.18
    # ... while z, which knows only the measurement noise, is large: the change of the mean is real, it is just not slow
    assert np.median(np.abs(s["z"])) > 10


def test_linear_trend_and_step_approach_their_limits():
    trend = _many(lambda rng: (lambda t: 0.05 * t / 365.25))
    assert 0.78 < np.nanmedian(trend["q"]) < 0.90    # sqrt(3 f (1 - f)) = 0.83 for f = 668/1038
    assert np.allclose(np.median(trend["r"]), rd.trend_to_difference(0.05), rtol=0.15)
    step = _many(lambda rng: (lambda t: np.where(t > 668.0, 0.1, 0.0)))
    assert np.nanmedian(step["q"]) > 0.97 and np.nanmax(step["q"]) < 1.01   # the bound, up to measurement noise
    fade = _many(lambda rng: (lambda t: -0.05 * t / 365.25))
    assert np.nanmedian(fade["q"]) < -0.80           # the sign is the direction: negative r is a brightening


def test_slow_trend_under_the_noise_is_seen_by_z_only():
    s = _many(lambda rng: (lambda t: 0.004 * t / 365.25), n=600)   # 4 mmag/yr against 4 mmag per observation
    assert np.median(s["z"]) > 4 and np.isnan(s["q"]).mean() > 0.9


def test_calibration_removes_a_magnitude_and_colour_term_and_a_sky_term():
    rng = np.random.default_rng(1)
    n = 40000
    g, col, grp = rng.uniform(12, 15, n), rng.uniform(0.4, 2.0, n), rng.integers(0, 20, n)
    true = rng.normal(0, 0.002, n)
    true[:50] += 0.05                                 # fifty stars that really changed
    m = true + (-0.010 + 0.003 * (g - 13) + 0.004 * col) + 0.001 * (grp - 10)
    use = np.ones(n, bool)
    r = m - rd.calibrate(m, g, col, grp, use)
    assert abs(np.median(r)) < 2e-4 and abs(np.corrcoef(r[50:], g[50:])[0, 1]) < 0.02
    assert abs(np.corrcoef(r[50:], grp[50:])[0, 1]) < 0.02
    assert np.median(r[:50]) > 0.045                  # the real changes survive the calibration


def test_c_star_is_zero_on_the_locus():
    x = np.array([0.2, 1.0, 3.0, 4.5])
    locus = rd.c_star(x, np.zeros(4)) * -1
    assert np.allclose(rd.c_star(x, locus), 0.0)
    assert rd.sigma_c_star(np.array([12.0, 15.0]))[1] > rd.sigma_c_star(np.array([12.0, 15.0]))[0] > 0.005
