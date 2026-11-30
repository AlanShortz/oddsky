"""oddsky.analysis.completeness on small synthetic fields: no network, no files."""

import numpy as np
import pandas as pd
import pytest

from oddsky.analysis import completeness as cp
from oddsky.analysis import twiceseen

TRUE = cp.Formula(s0=0.05, c1=2e-4, ac=0.03, ab=0.02, p0=0.96, w=0.3, a=1.0, floor=0.01, b=0.5)


def field(rng, density, size=120.0, slope=0.35, m_lo=19.0, m_hi=27.5):
    """A star catalogue with `density` stars per arcsec² brighter than m_hi and a power-law luminosity function."""
    n = int(density * size * size)
    u = rng.random(n)
    mag = m_lo + np.log10(1 + u * (10 ** (slope * (m_hi - m_lo)) - 1)) / slope
    return rng.random(n) * size, rng.random(n) * size, mag


def artificial(rng, dm, n=20000, size=120.0, lo=20.0, hi=28.5):
    x, y, mag = rng.random(n) * size, rng.random(n) * size, lo + rng.random(n) * (hi - lo)
    nb, v, f = dm.at(x, y, mag)
    rec = rng.random(n) < cp.recovery(TRUE, mag, nb, v, f)
    dmag = np.where(rec, cp.offset(TRUE, mag, v, f) + cp.scatter(TRUE, mag, v, f) * rng.standard_normal(n), np.nan)
    return pd.DataFrame({"x": x, "y": y, "mag": mag, "n": nb, "v": v, "f": f, "recovered": rec, "dmag": dmag})


def test_curve_and_crossing():
    mag = np.repeat(np.arange(20.125, 26, 0.25), 200)
    rec = np.random.default_rng(0).random(len(mag)) < 1 / (1 + np.exp((mag - 24.0) / 0.2))
    c = cp.curve(mag, rec)
    assert abs(cp.crossing(c.mag, c.completeness) - 24.0) < 0.08
    assert abs(cp.crossing(c.mag, c.completeness, 0.9) - (24.0 - 0.2 * np.log(9))) < 0.12
    # a curve that never falls below 0.4, or never rises above 0.6, has no limit
    assert np.isnan(cp.crossing([20, 21, 22], [0.99, 0.97, 0.9]))
    assert np.isnan(cp.crossing([20, 21, 22], [0.5, 0.3, 0.1]))


def test_density_map_counts_what_is_there():
    rng = np.random.default_rng(1)
    x, y, mag = field(rng, 2.0)
    dm = cp.DensityMap(x, y, mag)
    n, v, f = dm.at(np.full(200, 60.0) + rng.normal(0, 20, 200), np.full(200, 60.0) + rng.normal(0, 20, 200), np.full(200, 25.0))
    assert abs(np.mean(n) / ((mag < 25.0).sum() / 120.0 ** 2) - 1) < 0.1
    assert abs(np.mean(v) / ((cp.flux(mag[mag > 25.0]) ** 2).sum() / 120.0 ** 2) - 1) < 0.1
    assert abs(np.mean(f) / (cp.flux(mag).sum() / 120.0 ** 2) - 1) < 0.25          # a few bright stars carry the flux
    # brighter threshold: fewer stars brighter, more squared flux fainter
    n2, v2, _ = dm.at([60.0], [60.0], [23.0])
    n3, v3, _ = dm.at([60.0], [60.0], [26.0])
    assert n2[0] < n3[0] and v2[0] > v3[0]
    assert not dm.covered([-5.0], [60.0])[0] and dm.covered([60.0], [60.0])[0]
    with pytest.raises(ValueError):
        cp.DensityMap([1.0], [1.0], [20.0])


def test_fit_recovers_a_planted_formula_and_transfers_to_a_denser_field():
    rng = np.random.default_rng(2)
    train = pd.concat([artificial(rng, cp.DensityMap(*field(rng, d))) for d in (0.3, 1.5, 6.0)])
    p = cp.fit_recovery(train.mag, train.n, train.v, train.f, train.recovered, band="X", trained_on="synthetic")
    p = cp.fit_kernel(p, train.mag[train.recovered], train.v[train.recovered], train.f[train.recovered], train.dmag[train.recovered])
    assert 0.9 < p.p0 <= 1.0 and 0.6 < p.a < 1.4 and p.b > 0
    test = artificial(rng, cp.DensityMap(*field(rng, 3.0)))           # a density between the training fields
    pred = cp.recovery(p, test.mag, test.n, test.v, test.f)
    ct, cm = cp.curve(test.mag, test.recovered), cp.curve(test.mag, pred)
    assert abs(cp.crossing(cm.mag, cm.completeness) - cp.crossing(ct.mag, ct.completeness)) < 0.1
    ece, table = cp.calibration_error(pred, test.recovered)
    assert ece < 0.03 and len(table) == 10
    rec = test[test.recovered & (test.mag > 24) & (test.mag < 25)]
    assert abs(np.median(cp.scatter(p, rec.mag, rec.v, rec.f)) / (np.subtract(*np.percentile(rec.dmag, [84, 16])) / 2) - 1) < 0.3
    assert cp.in_domain(p, test.mag, test.n, test.v, test.f).mean() > 0.8
    # and the crowded field has the brighter limit, as it must
    sparse, dense = train.iloc[:20000], train.iloc[40000:]
    cs, cd = cp.curve(sparse.mag, sparse.recovered), cp.curve(dense.mag, dense.recovered)
    assert cp.crossing(cs.mag, cs.completeness) > cp.crossing(cd.mag, cd.completeness) + 0.2


def test_json_round_trip_and_psf_scaling():
    full = cp.Formula(**{**TRUE.__dict__, "domain": cp.Domain(mag=(20.0, 27.0), log_n=(-2.0, 1.0), log_v=(-6.0, 0.0), log_f=(-1.0, 2.0))})
    assert cp.Formula.from_json(full.to_json()) == full
    q = TRUE.scaled_to_psf(1.5, s0=0.2, band="H")
    assert q.ac == pytest.approx(TRUE.ac * 2.25) and q.ab == pytest.approx(TRUE.ab * 2.25) and q.s0 == 0.2 and q.w == TRUE.w
    assert not cp.in_domain(q, [22.0], [0.1], [1e-3], [1.0])[0]       # a carried formula has no domain of its own


def test_olsen_rule_grows_with_crowding_and_faintness():
    assert cp.olsen_sigma(25.0, 1.0, 0.1) > cp.olsen_sigma(24.0, 1.0, 0.1)
    assert cp.olsen_sigma(25.0, 4.0, 0.1) == pytest.approx(2 * cp.olsen_sigma(25.0, 1.0, 0.1))
    # one magnitude-25 star per resolution element of 0.1 arcsec: the fluctuation is of order the star itself
    assert cp.olsen_sigma(25.0, 1 / (np.pi / 4 * 0.01), 0.1) == pytest.approx(cp.POGSON)


def test_card_flags_extrapolation_and_orders_classes():
    rng = np.random.default_rng(3)
    train = pd.concat([artificial(rng, cp.DensityMap(*field(rng, d))) for d in (0.3, 1.5)])
    p = cp.fit_recovery(train.mag, train.n, train.v, train.f, train.recovered, band="X", trained_on="synthetic")
    x, y, mag = field(rng, 1.0)
    keep = (rng.random(len(x)) < 0.25) | (x > 60)                     # a sparse half and a crowded half
    card = cp.card(p, x[keep], y[keep], mag[keep])
    lim = card["limits"].set_index("class")
    assert lim.loc["crowding 1 of 3", "m50"] > lim.loc["crowding 3 of 3", "m50"]
    assert {"completeness", "offset", "scatter", "extrapolated"} <= set(card["table"].columns)
    assert not lim.loc["all", "m50_extrapolated"]
    xd, yd, md = field(rng, 40.0, size=60.0)                          # far denser than anything trained on
    dense = cp.card(p, xd, yd, md)
    assert dense["any_extrapolated"]
    assert dense["limits"].set_index("class").loc["all", "m50_extrapolated"]


def test_kernel_table_reports_asymmetry_and_outliers():
    rng = np.random.default_rng(4)
    mag = np.full(5000, 24.2)
    d = np.where(rng.random(5000) < 0.1, -0.6, rng.normal(0, 0.05, 5000))        # a tenth blended half a magnitude bright
    t = cp.kernel_table(mag, d)
    assert len(t) == 1 and t.gross.iloc[0] == pytest.approx(0.1, abs=0.02) and t.asymmetry.iloc[0] < 0.9


def test_twiceseen_magnitude_tolerance_and_class_axis():
    rng = np.random.default_rng(5)
    n = 6000
    ra, dec = 10 + rng.random(n) * 0.03, 20 + rng.random(n) * 0.03
    mag = 20 + 6 * rng.random(n) ** 0.5
    colour = rng.normal(1.0, 0.5, n)
    truth = pd.DataFrame({"ra": ra, "dec": dec, "mag": mag, "colour": colour})
    seen = (mag < 25) & ~((colour > 1.3) & (mag > 23.5))              # the test catalogue loses red stars early
    test = truth[seen].copy()
    test["mag"] += rng.normal(0, 0.03, len(test))
    wrong = rng.random(len(test)) < 0.05                              # a twentieth are a different, much brighter star
    test.loc[wrong, "mag"] -= 2.0
    loose = twiceseen.quality(truth, test[["ra", "dec", "mag"]])
    strict = twiceseen.quality(truth, test[["ra", "dec", "mag"]], mag_tol=0.75, by="colour")
    assert strict["stars"].wrong.sum() == pytest.approx(wrong.sum(), rel=0.1)
    assert strict["n_matched"] < loose["n_matched"]
    t = strict["table"]
    red, blue = t[t.crowding == "colour 3 of 3"], t[t.crowding == "colour 1 of 3"]
    assert twiceseen.limit(t, 0.5, "colour 3 of 3")["mag"] < twiceseen.limit(t, 0.5, "colour 1 of 3")["mag"] - 0.5
    assert len(red) and len(blue) and "row" in strict["stars"]
