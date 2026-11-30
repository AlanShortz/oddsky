"""Absence photometry, offline: the classifier against a simulator that writes DR4-format tables, on the real scanning
pattern of OS-0014 (GOST export in the case directory)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from oddsky.analysis import absence as A

GOST = Path("cases/OS-0014/data/external/gost_2014_2020.csv")
OS14 = 6733428488637673984
RA, DEC, G = 278.27585, -36.12034, 12.455
EVENT = [57832.87, 57833.04, 57867.03, 57867.10, 57883.11, 57883.28, 57883.36]
DEEP = EVENT[2:]
SPAN = (56863.0, 58869.0)
# the star was 0.3-0.7% of normal in the deep phase (about 6 mag down) and a third down at the ingress pair
DIMMING = ((57832.5, 57833.5, 0.45), (57850.0, 57900.0, 6.0))
FAINT_NEIGHBOURS = [A.SimStar(6733428488629240064, 4.4, 40, 19.0), A.SimStar(6733428488632680576, 5.3, 150, 20.1),
                    A.SimStar(6733428488629262208, 5.7, 260, 19.1)]


def comparison(n_bright: int = 8) -> list:
    rng = np.random.default_rng(3)
    bright = [A.SimStar(6733400000000000000 + 1024 * i, float(rng.uniform(8, 55)), float(rng.uniform(0, 360)),
                        float(rng.uniform(11.5, 14))) for i in range(n_bright)]
    mid = [A.SimStar(6733500000000000000 + 1024 * i, float(rng.uniform(8, 55)), float(rng.uniform(0, 360)), m)
           for i, m in enumerate((16.2, 17.1, 17.8, 18.3, 18.7, 19.4, 19.8, 20.3))]
    return FAINT_NEIGHBOURS + bright + mid


@pytest.fixture(scope="module")
def gost() -> pd.DataFrame:
    return A.parse_gost(GOST.read_text())


def run(gost, **kw):
    cfg = A.SimConfig(dimming=DIMMING, comparison=comparison(), seed=14, **kw)
    tables = A.simulate(gost, A.SimStar(OS14, 0, 0, G), RA, DEC, cfg)
    lc, exp, rec = A.lightcurve_from_tables(tables, OS14, RA, DEC, gost, SPAN)
    return tables, lc, exp, rec


def at(lc, t):
    return lc.iloc[int(np.argmin(np.abs(lc.t_mjd - t)))]


def test_transit_id_round_trip_and_a_real_dr3_id():
    tid = A.encode_transit_id(57867.0271, 2, 5, 1234)
    d = A.decode_transit_id([tid]).iloc[0]
    assert abs(d.t_gaia_mjd - 57867.0271) < 1e-6 and d.fov == 2 and d.ccd_row == 5 and d.ac_pixel == 1234
    # Gaia DR3 627069249601005568, transit 19958084406789780, g_transit_time 1757.773200 (VizieR I/355/epphot)
    real = A.decode_transit_id([19958084406789780]).iloc[0]
    assert abs(real.t_gaia_mjd - (1757.7732 + A.GAIA_T0_MJD)) < 0.007      # light travel: at most 0.006 d
    assert real.fov in (1, 2) and 1 <= real.ccd_row <= 7
    assert A.onboard_g(64 * (21 - 18.5)) == 18.5


def test_gost_export_holds_the_seven_event_transits(gost):
    assert len(gost) == 51 and set(gost.fov) == {1, 2}
    for t in EVENT:
        assert np.abs(gost.t_mjd - t).min() < 0.01
    with pytest.raises(ValueError):
        A.parse_gost("<html>Preparing for Gaia DR4</html>\n")


def test_normalise_epoch_reads_dr4_dr3_and_vizier_and_keeps_rows_without_flux():
    dr4 = pd.DataFrame({"source_id": [1, 1], "transit_id": [A.encode_transit_id(57000.0, 1, 3, 5)] * 2,
                        "g_obs_time": [1803.0, 1804.0], "g_flux": [1e4, np.nan], "g_flux_error": [10.0, np.nan],
                        "g_mag": [15.0, np.nan], "g_n_obs": [9, 0]})
    e = A.normalise_epoch(dr4)
    assert len(e) == 2 and np.isfinite(e.mag).sum() == 1 and abs(e.t_mjd[0] - 57000.0) < 1e-9
    viz = pd.DataFrame({"Source": [1], "TransitID": [19958084406789780], "TimeG": [1757.7732], "FG": [25144.0],
                        "e_FG": [57.0], "Gmag": [14.686], "NG": [8]})
    assert abs(A.normalise_epoch(viz).mag_err[0] - 1.0857 * 57 / 25144) < 1e-6
    with pytest.raises(KeyError):
        A.normalise_epoch(pd.DataFrame({"x": [1]}))


def test_scan_limit():
    mags = [12, 13, 15, 17, 18.0, 18.5, 19.0, 19.2, 19.5, 20.0, 20.4]
    lim, n, how = A.scan_limit(mags, [True] * 9 + [False, False])
    assert how == "binned" and lim == 19.5 and n == 9
    assert A.scan_limit([12.0, 19.0], [True, True])[2] == "faintest"
    assert A.scan_limit([12.0, 19.0], [False, False])[2] == "none"
    # one lucky faint detection among misses does not set the limit
    lim, _, _ = A.scan_limit([18.0, 18.2, 18.4, 20.0, 20.1, 20.2, 20.3], [True, True, True, False, False, False, True])
    assert lim == 18.4


def test_os0014_unmatched_detections_are_measured_from_the_onboard_record(gost):
    tables, lc, exp, rec = run(gost, xm_mode="unmatched")
    assert rec["agree"] and rec["both"] == 51 and len(lc) == 51
    for t in EVENT[:2]:
        r = at(lc, t)
        assert r.cls == "matched_faint" and 0.3 < r.delta_mag < 0.6
    for t in DEEP:
        r = at(lc, t)
        assert r.cls == "unmatched_detection"
        assert abs(r.onboard_mag - (G + 6.0)) < 0.6 and 0 < r.onboard_mag_err < 0.5
        assert "calibrated" in r.note
        assert r.transit_id in set(tables["onboard_detection_af_xp"].transit_id)     # 17 digits, kept exact
    assert (lc.cls == "matched_normal").sum() == 51 - 7
    ev = A.events(lc, model=A.LossModel(0.05, 0.3))
    assert len(ev) == 1
    e = ev.iloc[0]
    assert e.n_transits == 7 and e.n_visits == 3 and e.n_absent == 0 and e.n_measured == 7
    assert abs(e.t_first - 57832.87) < 0.01 and abs(e.t_last - 57883.36) < 0.01
    assert 57690 < e.start_after < 57700 and e.end_before > 57900     # the bounds: last and next normal transit
    assert 5.4 < e.depth_max < 6.6 and np.isnan(e.p_mundane_run)       # measured, so not a lost-transit question
    s = A.summarise(lc, ev)
    assert s["unmatched_detection"] == 5 and s["n_events"] == 1 and s["have_onboard"]


def test_os0014_matched_and_second_source_and_no_flux_modes(gost):
    _, lc, _, _ = run(gost, xm_mode="ok")
    assert all(at(lc, t).cls == "matched_faint" and at(lc, t).delta_mag > 5 for t in DEEP)
    tables, lc, _, _ = run(gost, xm_mode="second_source")
    second = tables["second_source_id"]
    assert second and not len(tables["epoch_photometry"].get(second, []))
    for t in DEEP:
        r = at(lc, t)
        assert r.cls == "second_source" and r.other_source_id == str(second) and np.isnan(r.mag)
        assert abs(r.onboard_mag - (G + 6)) < 0.8        # the raw on-board value is carried along
    _, lc, _, _ = run(gost, xm_mode="second_source", second_has_photometry=True)
    assert all(at(lc, t).cls == "second_source" and abs(at(lc, t).mag - (G + 6)) < 0.3 for t in DEEP)
    assert len(A.events(lc)) == 1
    _, lc, _, _ = run(gost, xm_mode="no_flux")
    assert all(at(lc, t).cls == "matched_no_flux" for t in DEEP)


def test_os0014_without_the_onboard_table_absence_gets_a_limit_from_the_neighbours(gost):
    _, lc, _, _ = run(gost, xm_mode="unmatched", onboard=False)
    assert not lc.attrs["have_onboard"]
    for t in DEEP:
        r = at(lc, t)
        assert r.cls == "no_detection" and r.limit_method == "binned" and 19.0 <= r.limit_mag <= 20.5
    e = A.events(lc, model=A.LossModel(0.05, 0.3)).iloc[0]
    assert e.n_transits == 7 and e.n_absent == 5 and e.n_measured == 2
    assert 6.5 < e.depth_limit < 8.1          # fainter than G 19-20.5 from a 12.46 star
    # a run made only of absences carries the mundane-loss probability
    _, lc2, _, _ = run(gost, xm_mode="unmatched", onboard=False)
    lc2 = lc2[~lc2.cls.eq("matched_faint")].reset_index(drop=True)
    lc2.attrs.update(lc.attrs)
    e2 = A.events(lc2, model=A.LossModel(0.05, 0.3)).iloc[0]
    assert e2.n_transits == 5 and e2.p_mundane_run == pytest.approx(0.05 * 0.3 ** 4)


def test_a_scan_that_did_not_happen_is_no_coverage_not_absence(gost):
    _, lc, exp, rec = run(gost, xm_mode="unmatched", gaps=(57883.108, 57012.0))
    r = at(lc, 57883.11)
    assert r.cls == "no_coverage" and r.source == "gost_only"
    assert rec["gost_only"] >= 1 and rec["agree"]
    e = A.events(lc).iloc[0]
    assert e.n_transits == 6          # the gap neither breaks the run nor counts
    # with no comparison stars and no on-board table, a missing transit is not called anything
    cfg = A.SimConfig(dimming=DIMMING, xm_mode="unmatched", onboard=False, seed=1)
    tables = A.simulate(gost, A.SimStar(OS14, 0, 0, G), RA, DEC, cfg)
    lc, _, rec = A.lightcurve_from_tables(tables, OS14, RA, DEC, gost, SPAN)
    assert all(at(lc, t).cls == "unknown_coverage" for t in DEEP)
    assert rec["agree"] is None and "forecast alone" in rec["statement"]
    assert len(A.events(lc)) == 1 and A.events(lc).iloc[0].n_transits == 2      # only the measured ingress pair


def test_a_star_below_the_detection_limit_is_absent_even_from_the_onboard_record(gost):
    cfg = A.SimConfig(dimming=((57850.0, 57900.0, 9.5),), comparison=comparison(), seed=2)
    tables = A.simulate(gost, A.SimStar(OS14, 0, 0, G), RA, DEC, cfg)
    lc, _, _ = A.lightcurve_from_tables(tables, OS14, RA, DEC, gost, SPAN)
    for t in DEEP:
        r = at(lc, t)
        assert r.cls == "no_detection" and r.n_onboard_nearby >= 1 and np.isfinite(r.limit_mag)


def test_forecast_and_clock_disagreeing_is_said(gost):
    cfg = A.SimConfig(comparison=comparison(), seed=5, gaps=tuple(gost.t_mjd.iloc[::2]))
    tables = A.simulate(gost, A.SimStar(OS14, 0, 0, G), RA, DEC, cfg)
    _, exp, rec = A.lightcurve_from_tables(tables, OS14, RA, DEC, gost, SPAN)
    assert rec["agree"] is False and "DISAGREE" in rec["statement"] and rec["gost_only"] == 26
    # the clock alone still gives expected transits when there is no forecast
    lc, exp, rec = A.lightcurve_from_tables(tables, OS14, RA, DEC, None, SPAN)
    assert set(exp.source) == {"clock_only"} and len(exp) == 25 and rec["agree"] is None


def test_mundane_losses_are_counted_and_rarely_make_a_run(gost):
    lost, total, runs3 = 0, 0, 0
    for seed in range(20):
        cfg = A.SimConfig(comparison=comparison(), p_loss=0.1, p_onboard_keep=0.0, seed=seed)
        tables = A.simulate(gost, A.SimStar(OS14, 0, 0, G), RA, DEC, cfg)
        lc, _, _ = A.lightcurve_from_tables(tables, OS14, RA, DEC, gost, SPAN)
        truth = tables["truth"]
        assert (lc.cls == "no_detection").sum() == (truth.fate == "lost").sum()
        lost += (lc.cls == "no_detection").sum()
        total += len(lc)
        runs3 += (A.events(lc).n_transits >= 3).sum()
    assert 0.06 < lost / total < 0.14
    model = A.LossModel(0.1, 0.1)
    assert runs3 <= 6 and model.false_alarms(3, 51) == pytest.approx(49 * 0.1 * 0.01)


def test_virtual_objects_and_far_detections_are_not_the_star(gost):
    tables, _, _, _ = run(gost, xm_mode="unmatched")
    onb = tables["onboard_detection_af_xp"].copy()
    onb["virtual_object_flag"] = 1
    tables["onboard_detection_af_xp"] = onb
    lc, _, _ = A.lightcurve_from_tables(tables, OS14, RA, DEC, gost, SPAN)
    assert all(at(lc, t).cls == "no_detection" for t in DEEP)
    assert not len(A.normalise_onboard(None, RA, DEC))
