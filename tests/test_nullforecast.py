"""The persistence null on stars whose answer is known. Offline: synthetic data only."""

import math

import numpy as np
import pandas as pd
import pytest

from oddsky.analysis import nullforecast as nf
from oddsky.case.model import Check

SIGMA = 0.02


def flat_star(nights: int = 2000, per_night: int = 4, seed: int = 1) -> pd.DataFrame:
    """A constant star with white noise, `per_night` points a night."""
    rng = np.random.default_rng(seed)
    t = np.repeat(np.arange(nights, dtype=float), per_night) + np.tile(np.linspace(0.0, 0.2, per_night), nights)
    return pd.DataFrame({"t_mjd": t, "mag": 12.0 + rng.normal(0, SIGMA, len(t)), "err": SIGMA,
                         "band": "V", "flag": ""})


def eclipser(days: int = 3000, period: float = 100.0, width: float = 4.0, depth: float = 0.5,
             seed: int = 2) -> pd.DataFrame:
    """One point a night; a box eclipse of `depth` mag centred on every multiple of `period`."""
    rng = np.random.default_rng(seed)
    t = np.arange(days, dtype=float) + 0.3
    phase = (t + period / 2) % period - period / 2
    mag = 12.0 + rng.normal(0, 0.01, len(t)) + depth * (np.abs(phase) < width / 2)
    return pd.DataFrame({"t_mjd": t, "mag": mag, "err": 0.01, "band": "V", "flag": ""})


def test_placements_keep_geometry_and_stay_inside_the_span():
    c = Check(series="X:V", start=1000, end=1030, baseline=(900, 960), op=">", value=0.1)
    ps = nf.placements(c, (0.0, 990.0))
    assert ps and all(p.end - p.start == 30 and p.start - p.baseline[0] == 100 for p in ps)
    assert all(p.baseline[0] >= 0 and p.end <= 990 for p in ps)
    assert [round(c.start - p.start) for p in ps[:3]] == [45, 60, 75]  # step = half a window; k=1,2 overhang
    short = Check(series="X:V", start=1000, end=1002, op=">", value=0.1)
    assert round(short.start - nf.placements(short, (0.0, 990.0))[0].start) == 15  # step floor of 5 days
    assert nf.placements(c, (950.0, 990.0)) == []


def test_flat_star_fading_forecast_has_null_near_zero():
    df = flat_star()
    c = Check(series="X:V", start=2010, end=2040, statistic="median", baseline=(1940, 2000), op=">", value=3 * SIGMA)
    null = nf.persistence_null(c, df, cutoff=2000)
    assert null.n > 100 and null.k_true == 0
    assert null.p0 == pytest.approx(1 / (null.n + 2)) and null.p0 < 0.01


def test_flat_star_quiet_forecast_has_null_near_one():
    df = flat_star()
    c = Check(series="X:V", start=2010, end=2040, statistic="amplitude", op="<", value=5 * SIGMA)
    null = nf.persistence_null(c, df, cutoff=2000)
    assert null.n > 100 and null.p0 > 0.99


def test_periodic_eclipse_timing_forecast_beats_the_null_but_a_wide_window_does_not():
    df = eclipser()
    # Next eclipse is centred on day 3000. A 10-day window on it, against a quiet stretch before it.
    tight = Check(series="X:V", start=2995, end=3005, statistic="faintest", baseline=(2955, 2985), op=">", value=0.25)
    null = nf.persistence_null(tight, df, cutoff=2990)
    assert null.n > 300
    assert 0.08 < null.p0 < 0.22  # about (window + eclipse) / period = 0.14
    # A correct forecast at 0.9 that comes true earns credit against this null.
    assert nf.realised_bits([0.9], [null.p0], [1]) > 2
    assert nf.expected_bits(0.9, null.p0) > 1.5
    # A window as long as the period always holds an eclipse: persistence already says yes.
    wide = Check(series="X:V", start=2995, end=3095, statistic="faintest", op=">", value=12.25)
    wnull = nf.persistence_null(wide, df, cutoff=2990)
    assert wnull.p0 > 0.9
    assert nf.expected_bits(0.97, wnull.p0) < 0.1 < nf.expected_bits(0.9, null.p0)


def test_cutoff_hides_later_data_and_too_few_placements_give_no_null():
    df = flat_star(nights=400)
    df.loc[df.t_mjd >= 300, "mag"] += 1.0  # the star fades after the cutoff
    c = Check(series="X:V", start=310, end=340, statistic="median", baseline=(240, 290), op=">", value=0.5)
    assert nf.persistence_null(c, df, cutoff=300).k_true == 0
    assert nf.persistence_null(c, df).k_true > 0  # without a cutoff the fade leaks in
    long = Check(series="X:V", start=310, end=410, statistic="median", op=">", value=0.5)
    null = nf.persistence_null(long, df, cutoff=300)
    assert null.p0 is None and null.n < 5 and "placements" in null.reason
    assert nf.persistence_null(c, df, cutoff=-1).p0 is None


def test_sparse_placements_are_dropped_not_counted():
    df = flat_star(nights=600)
    df = df[(df.t_mjd % 100) < 50]  # half of every 100 days has no data
    c = Check(series="X:V", start=610, end=620, statistic="median", op="<", value=12.5)
    null = nf.persistence_null(c, df, cutoff=600)
    assert null.n_unresolvable > 20 and null.k_true == null.n


def test_scores():
    assert nf.brier([1, 0.5], [1, 0]) == pytest.approx(0.125)
    assert nf.skill([0.9, 0.1], [0.5, 0.5], [1, 0]) == pytest.approx(1 - 0.01 / 0.25)
    assert math.isnan(nf.skill([0.9], [1.0], [1]))
    assert nf.realised_bits([0.5, 0.5], [0.25, 0.5], [1, 0]) == pytest.approx(1.0)
    assert nf.realised_bits([0.0], [0.5], [1]) == -math.inf
    assert nf.expected_bits(0.7, 0.7) == 0
    assert nf.expected_bits(1.0, 0.5) == pytest.approx(1.0)
    assert nf.expected_bits(0.5, 0.25) == pytest.approx(0.5 * math.log2(2) + 0.5 * math.log2(0.5 / 0.75))


def test_clustered_bootstrap_resamples_stars_not_forecasts():
    stars = ["a"] * 50 + ["b"] * 50
    x = np.array([0.0] * 50 + [1.0] * 50)
    lo, hi, bad = nf.clustered_bootstrap(stars, lambda i: float(x[i].mean()), n_resamples=2000)
    # Two stars: a resample is aa, ab or bb, so the mean is 0, 0.5 or 1 and the interval is the full range.
    # Resampling the 100 forecasts instead would give about (0.42, 0.58).
    assert (lo, hi, bad) == (0.0, 1.0, 0)
    again = nf.clustered_bootstrap(stars, lambda i: float(x[i].mean()), n_resamples=2000)
    assert again == (lo, hi, bad)  # seeded
    _, _, bad = nf.clustered_bootstrap(stars, lambda i: float("nan") if x[i].mean() == 0 else 1.0, n_resamples=2000)
    assert 300 < bad < 700
