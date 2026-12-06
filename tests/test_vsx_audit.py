"""H-0029: the period audit's verdicts on synthetic Gaia-like light curves."""

import numpy as np

from oddsky.sky import vsx_audit as va

ZP = 25.6874


def gaia_times(seed: int = 1, visits: int = 45) -> np.ndarray:
    rng = np.random.default_rng(seed)
    v = np.sort(rng.uniform(0, 2000, visits))
    return np.sort(np.concatenate([v, v + 106.5 / 1440]))


def star(t, period, amp, kind="sin", noise=0.01, seed=2):
    rng = np.random.default_rng(seed)
    ph = (t / period) % 1
    if kind == "sin":
        m = 15 + amp / 2 * np.sin(2 * np.pi * ph)
    elif kind == "ea":
        m = 15 + amp * np.exp(-0.5 * ((ph - 0.5) / 0.04) ** 2) + 0.4 * amp * np.exp(-0.5 * (np.minimum(ph, 1 - ph) / 0.04) ** 2)
    else:
        m = np.full_like(t, 15.0)
    m = m + rng.normal(0, noise, len(t))
    f = 10 ** (-0.4 * (m - ZP))
    return f, f * noise / 1.0857


def test_precision():
    assert va.period_precision("0.368650000000") == 1e-5
    assert va.period_precision("41.001000000000") == 1e-3
    assert va.period_precision("343.000000000000") == 1.0


def test_confirms_a_right_period():
    t = gaia_times()
    f, e = star(t, 0.3712, 0.3)
    r = va.audit(t, f, e, 0.3712, "0.3712")
    assert r.verdict == "CONFIRMED"
    assert abs(r.period_dr4 - 0.3712) < 1e-4


def test_eclipsing_binary_at_half_period_is_confirmed():
    t = gaia_times()
    f, e = star(t, 2.8173, 0.6, "ea")
    assert va.audit(t, f, e, 2.8173, "2.8173").verdict == "CONFIRMED"


def test_contradicts_a_wrong_period_and_labels_a_daily_alias():
    t = gaia_times()
    true = 0.2537
    f, e = star(t, true, 0.4)
    wrong = 1 / (1 / true + 1.0)             # one cycle per day away: the ground-based alias
    r = va.audit(t, f, e, wrong, f"{wrong:.6f}")
    assert r.verdict == "CONTRADICTED", r
    assert r.daily_alias == -1
    assert abs(1 / r.f_best - true) < 1e-3


def test_noise_is_not_confirmed_or_contradicted():
    t = gaia_times()
    bad = 0
    for k, p in enumerate((0.31234, 1.7171, 5.4321, 0.0912, 12.345)):
        f, e = star(t, 1.0, 0.0, "none", seed=10 + k)
        bad += va.audit(t, f, e, p, f"{p}").verdict in ("CONFIRMED", "CONTRADICTED")
    assert bad == 0


def test_too_few_points():
    t = gaia_times(visits=8)
    f, e = star(t, 0.5, 0.3)
    assert va.audit(t, f, e, 0.5, "0.5").verdict == "UNTESTABLE"
