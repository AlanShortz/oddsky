"""H-0028: the dark-star rules of hunts/H-0028/PREREGISTRATION.md, on synthetic light curves (no archive is called)."""

import numpy as np

from oddsky.sky import gaia_dark as gd


def scanning(rng, n_visits=40, t0=gd.T_FIRST, t1=gd.T_LAST):
    """Visit times like Gaia's: visits weeks apart, one to four transits each (106 minutes and 6 hours apart)."""
    centres = np.sort(rng.uniform(t0, t1, n_visits))
    offs = np.array([0.0, 0.074, 0.25, 0.324])
    return np.sort(np.concatenate([c + offs[: rng.integers(1, 5)] for c in centres]))


def star(rng, flux=1e4, rel=0.01, **kw):
    t = scanning(rng, **kw)
    return t, flux * (1 + rel * rng.standard_normal(len(t))), np.full(len(t), flux * rel)


def test_flat_star_has_no_event():
    rng = np.random.default_rng(1)
    for _ in range(50):
        summary, bl = gd.evaluate(*star(rng))
        assert summary["searched"] and bl == []


def test_os0014_like_event_is_tier_m_dark_and_closed():
    rng = np.random.default_rng(2)
    t, f, e = star(rng, n_visits=30)
    t = np.r_[t[(t < 2630) | (t > 2700)], 2635.87, 2636.04, 2669.60, 2685.785, 2685.859]
    f = np.r_[f[: len(t) - 5], 1e4 * np.array([0.776, 0.609, 0.0034, 0.0033, 0.0033])]
    e = np.r_[e[: len(t) - 5], [100, 100, 3, 3, 3]]
    summary, bl = gd.evaluate(t, f, e)
    assert summary["searched"] and len(bl) == 1
    b = bl[0]
    assert b["candidate"] and b["tier"] == "M" and b["depth_class"] == "dark" and b["closed"]
    assert b["n_deep"] == 3 and b["n_deep_visits"] == 2 and 16 < b["span_deep"] < 17


def test_open_ended_event_is_a_candidate_but_not_closed():
    rng = np.random.default_rng(3)
    t, f, e = star(rng)
    late = t > gd.T_LAST - 130
    assert late.sum() >= 3
    f[late] *= 0.06
    _, bl = gd.evaluate(t, f, e)
    assert len(bl) == 1 and bl[0]["candidate"] and not bl[0]["closed"] and bl[0]["depth_class"] == "dark"


def test_one_visit_darkening_is_tier_s_not_a_candidate():
    rng = np.random.default_rng(4)
    t, f, e = star(rng)
    t = np.r_[t, 2500.0, 2500.074]
    f = np.r_[f, 300.0, 300.0]
    e = np.r_[e, 30.0, 30.0]
    _, bl = gd.evaluate(t, f, e)
    assert len(bl) == 1 and bl[0]["tier"] == "S" and not bl[0]["candidate"]


def test_one_bad_transit_cannot_make_an_event_and_depth_is_second_faintest():
    rng = np.random.default_rng(5)
    t, f, e = star(rng)
    i = len(t) // 2
    f[i] = 10.0
    _, bl = gd.evaluate(t, f, e)
    assert all(not b["candidate"] for b in bl)
    t2, f2, e2 = star(rng)
    win = (t2 > 2400) & (t2 < 2600)
    f2[win] *= 0.2
    f2[np.flatnonzero(win)[0]] = 1.0
    _, bl = gd.evaluate(t2, f2, e2)
    assert bl[0]["candidate"] and bl[0]["depth_class"] == "deep" and bl[0]["r_min"] < 0.01 < bl[0]["depth"]


def test_restless_star_and_repeater_are_not_candidates():
    rng = np.random.default_rng(6)
    t, f, e = star(rng, n_visits=60)
    f = f * 10 ** (-0.4 * 2.5 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 330)))   # a Mira: 2.5 mag, 330 days
    _, bl = gd.evaluate(t, f, e)
    assert all(not b["candidate"] for b in bl)
    t, f, e = star(rng, n_visits=80)
    for c in (1800, 2200, 2600, 3000, 3400):
        f[(t > c) & (t < c + 60)] *= 0.05
    _, bl = gd.evaluate(t, f, e)
    assert len(bl) >= 4 and all(not b["candidate"] for b in bl)


def test_noisy_faint_star_does_not_fire():
    rng = np.random.default_rng(7)
    n = 0
    for _ in range(300):
        t = scanning(rng)
        f = 60 * (1 + 0.25 * rng.standard_normal(len(t)))
        _, bl = gd.evaluate(t, np.where(f > 0, f, np.nan), np.full(len(t), 15.0))
        n += any(b["candidate"] for b in bl)
    assert n == 0


def test_absences_give_tier_x():
    rng = np.random.default_rng(8)
    t, f, e = star(rng, n_visits=45)
    scans = np.c_[t, t]
    win = (t > 3000) & (t < 3300)
    idx = np.flatnonzero(win)
    assert len(idx) >= 5
    keep = np.ones(len(t), bool)
    keep[idx[2:]] = False                      # two dark transits of one visit measured, the rest too faint to be detected
    f[idx[:2]] *= 0.06
    assert t[idx[1]] - t[idx[0]] < 1
    _, bl = gd.evaluate(t[keep], f[keep], e[keep], scans=scans)
    assert len(bl) == 1 and bl[0]["tier"] == "X" and bl[0]["candidate"] and bl[0]["n_absent"] == len(idx) - 2
    _, bl = gd.evaluate(t[keep], f[keep], e[keep])            # without the scans the star cannot be tier X
    assert not bl[0]["candidate"]
    keep[idx[1]] = False                       # a single deep transit and absences: not enough
    _, bl = gd.evaluate(t[keep], f[keep], e[keep], scans=scans)
    assert not bl[0]["candidate"]


def test_table_for_many_stars_equals_one_star_at_a_time():
    rng = np.random.default_rng(9)
    ts, fs, es, ids = [], [], [], []
    for k in range(40):
        t, f, e = star(rng, n_visits=int(rng.integers(5, 50)), rel=float(rng.uniform(0.005, 0.2)))
        if k % 3 == 0:
            f[(t > 2500) & (t < 2700)] *= rng.uniform(0.01, 0.6)
        if k % 5 == 0:
            f[rng.integers(0, len(f))] = np.nan
        ts.append(t), fs.append(f), es.append(e), ids.append(np.full(len(t), k))
    tab = gd.star_table(np.concatenate(ids), np.concatenate(ts), np.concatenate(fs), np.concatenate(es), 40)
    for k in range(40):
        s, _ = gd.evaluate(ts[k], fs[k], es[k])
        for key in ("n_valid", "n_visits", "n_quiet", "n_deep", "searched"):
            assert s[key] == tab[key][k], (k, key)
        assert np.isclose(s["bright"], tab["bright"][k]) and np.isclose(s["scatter"], tab["scatter"][k])
    assert tab["visit"][np.concatenate(ids) == 3].max() + 1 == tab["n_visits"][3] or np.isnan(fs[3]).any()


def test_field_scans_and_checks():
    rng = np.random.default_rng(10)
    t = scanning(rng, n_visits=40)
    n = 20
    base = 5 << gd.CELL_SHIFT[10]
    sid = base + np.arange(n) * 7
    flux = np.tile(1e4 * (1 + 0.01 * rng.standard_normal((n, len(t)))), 1)
    dark = (t > 2500) & (t < 2650)
    flux[0, dark] *= 0.03
    keep = np.ones((n, len(t)), bool)
    keep[1, ::9] = False
    star = np.repeat(np.arange(n), len(t))[keep.ravel()]
    tt, ff = np.tile(t, n)[keep.ravel()], flux.ravel()[keep.ravel()]
    ee = np.full(len(tt), 100.0)
    tab = gd.star_table(star, tt, ff, ee, n)
    count = np.bincount(star, minlength=n)
    start = np.r_[0, np.cumsum(count)[:-1]]
    field = gd.Field(sid, start, count, tt, ff, tab)
    sc = field.scans(0)
    assert sc["n_comp"] == 19 and sc["radius"] == 0 and len(sc["scans"]) == len(t)
    assert len(gd.absences(field.scans(1)["scans"], tt[star == 1])) == (~keep[1]).sum()
    share, verdict = field.k1(sc, t[dark])
    assert share == 0 and verdict == "pass"
    flux[:, dark] *= 0.03                                        # now every star is dark at those scans: the scan, not the star
    tab2 = gd.star_table(star, tt, flux.ravel()[keep.ravel()], ee, n)
    field2 = gd.Field(sid, start, count, tt, flux.ravel()[keep.ravel()], tab2)
    assert field2.k1(field2.scans(0), t[dark])[1] == "fail"
    assert field.k4(0, t[dark], flux[0, dark])[1] == "pass"
    bad = gd.BadTimes(tt, tab2["state"], gd.Params(k2_min_bin=10))
    assert bad.check(t[dark])[1] == "fail" and gd.BadTimes(tt, tab["state"], gd.Params(k2_min_bin=10)).check(t[dark])[1] == "pass"


def test_plants_and_dimming():
    n = sum(gd.plant_event("salt", i) is not None for i in range(200_000))
    assert 0 <= n <= 15
    assert sum(gd.in_sample(i) for i in range(40_000)) in range(60, 141)
    rng = np.random.default_rng(11)
    t, f, e = star(rng, flux=2e4, rel=0.01)
    model = gd.ErrorModel(np.geomspace(10, 1e5, 4000), 3 * np.sqrt(np.geomspace(10, 1e5, 4000)))
    f1, e1, keep = gd.dim(t, f, e, 2600.0, 300.0, 0.05, model, rng, limit_mag=None)
    mid = np.abs(t - 2600) < 100
    assert keep.all() and np.allclose(np.median(f1[mid] / f[mid]), 0.05, rtol=0.2) and (f1[~(np.abs(t - 2600) < 150)] == f[~(np.abs(t - 2600) < 150)]).all()
    _, bl = gd.evaluate(t, f1, e1)
    assert gd.best(bl) is not None and gd.best(bl)["depth_class"] == "dark"
    _, _, keep = gd.dim(t, f, e, 2600.0, 300.0, 0.05, model, rng, limit_mag=17.0)
    assert not keep[mid].any() and keep[~(np.abs(t - 2600) < 150)].all()
    assert gd.shuffle_rate(t, f1, e1, 42, levels=(gd.best(bl)["n_event_visits"],), stop_at_first=True)["p"][0] <= 0.02
    ev = gd.trial_event(42, 0)
    assert ev["residual"] in gd.GRID_RESIDUAL and ev["duration"] in gd.GRID_DURATION
    assert gd.DetectionCurve([15, 20, 21], [0.95, 0.9, 0.2])(np.array([10, 20.5, 22])).tolist() == [0.95, 0.55, 0.0]


def test_cloud_task_chunk_finds_a_dark_star_and_hides_its_plants(tmp_path):
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("gaia_dark_job", Path(__file__).parents[1] / "infra/gcp/gaia_dark_job.py")
    job = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(job)
    rng = np.random.default_rng(12)
    t = scanning(rng, n_visits=40)
    n = 600
    sid = (7 << gd.CELL_SHIFT[8]) + np.sort(rng.choice(1 << 30, n, replace=False)).astype(np.int64) * 64
    flux = 2e4 * (1 + 0.01 * rng.standard_normal((n, len(t))))
    flux[5, (t > 2500) & (t < 2650)] *= 0.03
    d = {"source_id": np.repeat(sid, len(t)), "transit_id": np.arange(n * len(t)), "g_obs_time": np.tile(t, n),
         "g_flux": flux.ravel().astype(np.float32), "g_flux_error": np.full(n * len(t), 200, np.float32),
         "bp_flux": (0.4 * flux).ravel().astype(np.float32), "bp_flux_error": np.full(n * len(t), 100, np.float32),
         "rp_flux": (0.6 * flux).ravel().astype(np.float32), "rp_flux_error": np.full(n * len(t), 100, np.float32),
         "g_n_obs": np.full(n * len(t), 9), "transit_acq_flags": np.zeros(n * len(t), int),
         "transit_proc_flags": np.zeros(n * len(t), int), "bp_obs_time": np.tile(t, n), "rp_obs_time": np.tile(t, n)}
    d["g_obs_time"] = d["g_obs_time"].copy()
    unmeasured = np.flatnonzero(d["source_id"] == sid[9])[3]          # a row with no G: still a row, not an absence
    d["g_obs_time"][unmeasured] = np.nan
    d["g_flux"][unmeasured] = np.nan
    salt = next(s for s in (f"s{k}" for k in range(100000))
                if sum(gd.plant_event(s, int(x)) is not None for x in sid) >= 1)
    reg = job.Region("TEST", gd.ZP_G, salt)
    reg.chunk(d)
    reg.write(tmp_path / "out", tmp_path / "sealed", {})
    import pandas as pd
    bl = pd.read_parquet(tmp_path / "out/blocks/region=TEST.parquet")
    hit = bl[bl.source_id == sid[5]]
    assert len(hit) == 1 and hit.candidate.iloc[0] and hit.tier.iloc[0] == "M" and not hit.k_fail.iloc[0] and hit.k3.iloc[0] == "pass"
    assert hit.n_comp.iloc[0] >= 12 and hit.comp_radius.iloc[0] <= 7
    plants = pd.read_parquet(tmp_path / "sealed/plants/region=TEST.parquet")
    assert len(plants) >= 1 and not (tmp_path / "out/plants").exists()
    assert "salt" not in (tmp_path / "out/reports/region=TEST.json").read_text()
    assert gd.shuffle_rate(np.r_[t, np.nan], np.r_[flux[5], np.nan], np.full(len(t) + 1, 200.0), 1, np.c_[t, t], levels=(4,))["p"] == [0.0]
    assert reg.n["searched"] == n and len(pd.read_parquet(tmp_path / "out/lightcurves/region=TEST.parquet")) >= len(t) - 5


def test_position_from_source_id():
    # OS-0014 is Gaia DR4 6733428488637673984; its position is in its case file
    ra, dec = gd.cell_radec([6733428488637673984, 420785642573832576])
    from pathlib import Path

    import yaml
    case = yaml.safe_load((Path(__file__).parents[1] / "cases/OS-0014/case.yaml").read_text())
    pos = case.get("target", case)
    ra0, dec0 = float(pos.get("ra", pos.get("ra_deg"))), float(pos.get("dec", pos.get("dec_deg")))
    assert abs(dec[0] - dec0) < 0.02 and abs((ra[0] - ra0) * np.cos(np.radians(dec0))) < 0.02
    from astropy import units as u
    from astropy.coordinates import SkyCoord
    g = SkyCoord(ra[1] * u.deg, dec[1] * u.deg).galactic
    assert abs(g.l.deg - 117.2) < 0.2 and abs(g.b.deg + 6.1) < 0.2     # as its finder gave it


def test_hole_tier_h_and_the_floor_depth():
    rng = np.random.default_rng(13)
    t, f, e = star(rng, n_visits=45)
    scans = np.c_[t, t]
    gone = (t > 2400) & (t < 2700)
    assert gone.sum() >= 8
    summary, bl = gd.evaluate(t[~gone], f[~gone], e[~gone], scans=scans, zp=gd.ZP_G)
    assert len(bl) == 1 and bl[0]["tier"] == "H" and bl[0]["candidate"] and bl[0]["closed"] and bl[0]["n_absent"] == gone.sum()
    assert gd.best(bl, 2500, 2600) is bl[0] and gd.best(bl, 3000, 3100) is None
    sh = gd.shuffle_rate(t[~gone], f[~gone], e[~gone], 7, scans, levels=(bl[0]["n_event_visits"], 3))
    assert sh["p"][0] == 0 and sh["p"][1] >= sh["H"] > 0      # as tight as the real one: never; some hole of 3 visits: sometimes
    assert gd.null_pass(t[~gone], f[~gone], e[~gone], 7, scans)["H"] == 0      # its visits shuffled once: no event survives
    faint = gd.evaluate(t[~gone], f[~gone] * 1e-3, e[~gone] * 1e-3, scans=scans)[1]       # G about 23: not eligible
    assert faint == []
    lossy = np.ones(len(t), bool)
    lossy[::6] = False                                                                    # a star Gaia often misses
    assert not any(b["candidate"] for b in gd.evaluate(t[~gone & lossy], f[~gone & lossy], e[~gone & lossy], scans=scans)[1])
    # the floor: eight down transits from 23% to 6% are "dark" by their fainter half (Josh's star), "deep" by the median
    t, f, e = star(rng, n_visits=45)
    idx = np.flatnonzero(t > 2800)[:8]
    f[idx] = 1e4 * np.array([0.226, 0.210, 0.157, 0.135, 0.064, 0.063, 0.074, 0.129])
    b = gd.evaluate(t, f, e)[1][0]
    assert b["depth_class"] == "dark" and 0.06 < b["depth"] < 0.08 and 0.12 < b["depth_median"] < 0.15


def test_hole_checks_catch_a_split_source():
    rng = np.random.default_rng(14)
    t = scanning(rng, n_visits=40)
    n = 20
    sid = (5 << gd.CELL_SHIFT[10]) + np.arange(n) * 7
    gone = (t > 2400) & (t < 2700)
    keep = np.ones((n, len(t)), bool)
    keep[0, gone] = False            # star 0 has a hole
    keep[1, ~gone] = False           # source 1 exists only during it: the same star under another identifier
    star_i = np.repeat(np.arange(n), len(t))[keep.ravel()]
    tt = np.tile(t, n)[keep.ravel()]
    ff = (1e4 * (1 + 0.01 * rng.standard_normal((n, len(t))))).ravel()[keep.ravel()]
    tab = gd.star_table(star_i, tt, ff, np.full(len(tt), 100.0), n)
    count = np.bincount(star_i, minlength=n)
    field = gd.Field(sid, np.r_[0, np.cumsum(count)[:-1]], count, tt, ff, tab)
    assert field.hole_prefilter()[0] and not field.hole_prefilter()[5]
    h = field.hole_checks(0, t[gone], t[~gone])
    assert h["k10"] == "fail" and h["k4"] == "pass"


def test_two_unrelated_faint_visits_do_not_beat_their_shuffles_but_an_event_with_an_ingress_does():
    rng = np.random.default_rng(15)
    t, f, e = star(rng, n_visits=30)
    v = np.cumsum(np.r_[0, np.diff(t) > 1.0])
    f[np.isin(v, [14, 15])] *= 0.05                  # two faint visits side by side and nothing else: could be chance
    b = gd.evaluate(t, f, e)[1][0]
    assert b["candidate"] and b["n_event_visits"] == 2
    assert gd.shuffle_rate(t, f, e, 3, levels=(2,))["p"][0] > gd.P.shuffle_max
    f[np.isin(v, [13])] *= 0.6                       # with an ingress visit and an egress visit it is an event
    f[np.isin(v, [16])] *= 0.5
    b = gd.evaluate(t, f, e)[1][0]
    p4 = gd.shuffle_rate(t, f, e, 3, levels=(4,))["p"][0]
    assert b["n_event_visits"] == 4 and p4 <= gd.P.shuffle_max and gd.significant(b, p4)
    f[np.isin(v, [25])] *= 0.05                      # a deep visit elsewhere: the star is not isolated
    assert not any(gd.significant(x, 0.0) for x in gd.evaluate(t, f, e)[1])


def test_dark_events_tool_reads_the_published_catalogue():
    from oddsky.tools import OPEN_TOOLS
    from oddsky.tools import Toolbox as Tools

    assert "dark_events" in OPEN_TOOLS
    t = Tools(mode="open")
    out = t.dark_events(limit=500)
    assert out["hunt"] == "H-0028" and out["events_in_catalogue"] == out["matched"] == len(out["events"]) > 10
    assert out["caveats"] and all(isinstance(e["source_id"], str) for e in out["events"])
    josh = t.dark_events(ra=2.6298, dec=56.2951, radius_deg=0.01)
    assert josh["matched"] == 1 and josh["events"][0]["source_id"] == "420785642573832576" and "Josh" in josh["events"][0]["credit"]
    assert t.dark_events(kind="cataclysmic")["matched"] >= 5
    assert all("unexplained" in e["class"] or "not catalogued" in e["class"] for e in t.dark_events(unexplained_only=True)["events"])
