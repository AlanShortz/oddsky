"""Injection-recovery (oddsky.analysis.injection) and the H-0025 fade detector (oddsky.sky.neowise_fade)."""

import numpy as np
import pandas as pd
import pytest

from oddsky.analysis import injection as inj
from oddsky.sky import neowise_fade as nf

N_EP = 20


def make_frames(n_stars=30, n_frames=10, w1=11.0, w2=11.0, seed=0):
    """Quiet stars: N_EP epochs 182 days apart, n_frames good frames each over one day, 0.02 mag noise."""
    rng = np.random.default_rng(seed)
    star = np.repeat(np.arange(n_stars), N_EP * n_frames)
    ep = np.tile(np.repeat(np.arange(N_EP), n_frames), n_stars)
    mjd = 56700.0 + 182.0 * ep + np.tile(np.linspace(0, 1, n_frames), n_stars * N_EP)
    n = star.size
    return pd.DataFrame({"star": star, "ep": ep, "mjd": mjd, "w1": w1 + rng.normal(0, 0.02, n),
                         "w2": w2 + rng.normal(0, 0.02, n), "s1": 50.0, "s2": 50.0, "g1": True, "g2": True, "nbx": False})


def run(frames, n_stars=30, **kw):
    va = nf.visit_arrays(frames, n_stars, N_EP)
    return nf.detect(va, np.ones((n_stars, N_EP), dtype=bool), np.zeros(n_stars), **kw)


def test_trapezoid_shape():
    t = np.array([-60.0, -49.0, -40.0, 0.0, 40.0, 45.0, 51.0])
    d = inj.trapezoid(t, 0.0, 100.0, 2.0, edge=0.1)
    assert d == pytest.approx([0, 0.2, 2, 2, 2, 1, 0])
    assert inj.trapezoid(t, 0.0, 100.0, 2.0, edge=0.0) == pytest.approx([0, 2, 2, 2, 2, 2, 0])
    with pytest.raises(ValueError):
        inj.trapezoid(t, 0.0, -1.0, 2.0)


def test_dim_scales_snr_and_leaves_untouched_points_alone():
    rng = np.random.default_rng(1)
    mag, snr = np.full(20000, 11.0), np.full(20000, 50.0)
    delta = np.r_[np.zeros(10000), np.full(10000, 2.5)]
    m, s = inj.dim(mag, snr, delta, rng)
    assert np.all(m[:10000] == 11.0) and np.all(s[:10000] == 50.0)
    assert s[10000:] == pytest.approx(5.0)
    assert np.median(m[10000:]) == pytest.approx(13.5, abs=0.01)
    assert np.std(m[10000:]) == pytest.approx(np.sqrt((1.0857 / 5) ** 2 - (1.0857 / 50) ** 2), rel=0.05)
    with pytest.raises(ValueError):
        inj.dim(mag, snr, -delta - 1, rng)


def test_gather_repeats_objects():
    rows, trial = inj.gather([0, 3, 5], [3, 2, 4], [2, 0, 2])
    assert rows.tolist() == [5, 6, 7, 8, 0, 1, 2, 5, 6, 7, 8]
    assert trial.tolist() == [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 2]


def test_binomial_interval_known_values():
    lo, hi = inj.binomial_interval([0, 10, 5], [10, 10, 10], cl=0.90)
    assert lo[0] == 0 and hi[0] == pytest.approx(1 - 0.05 ** 0.1)      # 0 of 10: upper limit 0.259
    assert hi[1] == 1 and lo[1] == pytest.approx(0.05 ** 0.1)
    assert lo[2] < 0.5 < hi[2] and lo[2] == pytest.approx(1 - hi[2])
    lo0, hi0 = inj.binomial_interval(0, 0)
    assert (float(lo0), float(hi0)) == (0.0, 1.0)
    with pytest.raises(ValueError):
        inj.binomial_interval(3, 2)


def test_recovery_table():
    t = pd.DataFrame({"d": [1, 1, 1, 2, 2], "recovered": [True, False, True, False, False]})
    r = inj.recovery(t, ["d"])
    assert r["n"].tolist() == [3, 2] and r["k"].tolist() == [2, 0]
    assert r["eff"].tolist() == pytest.approx([2 / 3, 0.0]) and r["lo"].iloc[1] == 0.0


def test_quiet_stars_are_searched_and_hold_no_event():
    out = run(make_frames())
    assert out["parent"].all() and not out["event"].any()
    assert not run(make_frames(), mirror=True)["event"].any()


def test_a_one_epoch_fade_is_found_and_a_minority_of_bad_frames_is_not():
    f = make_frames()
    deep = (f.star == 3) & (f.ep == 8)
    f.loc[deep, ["w1", "w2"]] += 1.5                                     # every frame deep: an occultation
    few = (f.star == 5) & (f.ep == 8) & (f.mjd - f.mjd.where(few_first := (f.ep == 8)).min() < 0.25)
    assert few_first.any()
    f.loc[few, ["w1", "w2"]] += 2.0                                      # three frames of ten deep: an artifact
    out = run(f)
    assert out.index[out["event"]].tolist() == [3]
    assert out.loc[3, "depth1"] == pytest.approx(1.5, abs=0.06) and out.loc[3, "n_down"] == 1


def test_a_vanished_star_is_found_only_where_it_was_expected():
    f = make_frames()
    f = f[~(((f.star == 4) | (f.star == 6)) & (f.ep == 9))]
    va = nf.visit_arrays(f, 30, N_EP)
    expected = np.ones((30, N_EP), dtype=bool)
    expected[6, 9] = False                                               # nobody nearby was observed either
    out = nf.detect(va, expected, np.zeros(30))
    assert out.index[out["event"]].tolist() == [4] and out.loc[4, "n_dark"] == 1


def test_a_star_seen_in_rejected_frames_did_not_vanish():
    f = make_frames()
    f.loc[(f.star == 4) & (f.ep == 9), ["g1", "g2"]] = False             # flagged, but at its normal brightness
    out = run(f)
    assert not out["event"].any() and out.loc[4, "n_unmeasured"] == 1


def test_edge_and_repeating_events_are_refused():
    f = make_frames()
    f.loc[(f.star == 1) & (f.ep == 1), ["w1", "w2"]] += 1.5              # fewer than three quiet epochs before
    f.loc[(f.star == 2) & f.ep.isin([5, 12]), ["w1", "w2"]] += 1.5       # two dips seven epochs apart
    f.loc[(f.star == 7) & f.ep.isin([5, 7]), ["w1", "w2"]] += 1.5        # two dips with a normal epoch between
    f.loc[(f.star == 8) & (f.ep == 5), "w1"] += 1.5                      # one band only
    assert not run(f)["event"].any()


def test_mirror_finds_brightenings_only():
    f = make_frames()
    f.loc[(f.star == 3) & (f.ep == 8), ["w1", "w2"]] -= 1.5
    assert not run(f)["event"].any()
    assert run(f, mirror=True).index[run(f, mirror=True)["event"]].tolist() == [3]


def test_expected_epochs_follow_the_neighbours():
    rng = np.random.default_rng(2)
    f = make_frames(n_stars=40)
    f = f[~((f.star < 20) & (f.ep == 4))]                                # the western half missed epoch 4
    va = nf.visit_arrays(f, 40, N_EP)
    ra = np.r_[10.0 + rng.uniform(0, 0.05, 20), 10.5 + rng.uniform(0, 0.05, 20)]
    dec = rng.uniform(0, 0.05, 40)
    exp = nf.expected_epochs(ra, dec, np.ones(40, dtype=bool), va)
    assert not exp[:20, 4].any() and exp[20:, 4].all() and exp[:, 5].all()
    assert not nf.detect(va, exp, np.zeros(40))["event"].any()


def test_neowise_trials_recover_deep_long_events_and_not_null_ones():
    f = make_frames(n_stars=5).drop(columns="star")
    starts, counts = np.arange(5) * N_EP * 10, np.full(5, N_EP * 10)
    rng = np.random.default_rng(3)
    trials = pd.DataFrame({"star": [0, 1, 2, 3, 4, 0], "t_mid": 56700.0 + 182.0 * 9.5,
                           "duration": [400.0, 400.0, 400.0, 5.0, 400.0, 400.0],
                           "depth": [2.0, 6.0, 0.0, 2.0, 0.2, 2.0], "chroma": [1.0, 1.0, 1.0, 1.0, 1.0, 0.05]})
    out = inj.neowise_trials(f, starts, counts, np.ones((5, N_EP), dtype=bool), np.zeros(5), trials, rng)
    #        grey 2 mag  vanished  nothing  between visits  too shallow  W2 hardly dims
    assert out["event"].tolist() == [True, True, False, False, False, False]
    assert out.loc[0, "n_down"] == 2 and out.loc[1, "n_dark"] == 2
