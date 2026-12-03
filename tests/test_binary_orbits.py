"""Skeptic binary_orbits: Gaia DR4 binary orbits inside the TESS beam against the TESS period."""
import numpy as np
import pandas as pd
import pytest

from oddsky.case.model import Case, Target
from oddsky.case.store import CaseStore
from oddsky.data import gaia
from oddsky.data.http import ArchiveUnavailable
from oddsky.skeptic import report
from oddsky.tools import Toolbox

P = 1.668
TID = 2253939639407131264


@pytest.fixture
def case(tmp_path, monkeypatch, rng):
    monkeypatch.setenv("ODDSKY_HOME", str(tmp_path))
    (tmp_path / "cases").mkdir(exist_ok=True)
    store = CaseStore(tmp_path / "cases" / "OS-0005")
    store.save(Case(id="OS-0005", title="synthetic binary", target=Target(name="Synth-B", ra=280.0, dec=66.0)))
    parts = []
    for k in range(4):
        t = 59000 + 30 * k + np.arange(0, 25, 1 / 72)
        parts.append(pd.DataFrame(dict(t_mjd=t, mag=0.004 * np.sin(2 * np.pi * t / P) + rng.normal(0, 0.001, t.size),
                                       err=0.001, band="TESS", survey="TESS", flag="", camera=f"S{k + 1}", quality=0, n=1)))
    store.write_series("tess", pd.concat(parts, ignore_index=True))
    return store


def _orbits(store, orbits, status="ok"):
    ctx = store.context()
    ctx["gaia_dr4_orbits"] = {"status": status, "radius_arcsec": 42.0, "orbits": orbits, "target_source_id": TID}
    store.write_context(ctx)


def _o(sid, period, sep, typ="SB1"):
    return {"source_id": sid, "solution_type": typ, "period_days": period, "significance": 12.0, "sep_arcsec": sep,
            "phot_g_mean_mag": 11.5 if sid == TID else 14.0}


def test_target_binary_at_twice_the_period_warns(case):
    _orbits(case, [_o(TID, 2 * P, 0.0)])
    (c,) = report.binary_orbits(case)
    assert c["status"] == "warn" and "P_orb/2" in c["finding"] and "not a single spotted star" in c["finding"]


def test_neighbour_binary_at_the_period_fails_and_engages_the_skeptic_gate(case):
    _orbits(case, [_o(TID + 1, P, 18.0)])
    (c,) = report.binary_orbits(case)
    assert c["status"] == "fail" and "neighbour" in c["finding"]
    with pytest.raises(ValueError, match="skeptic_override"):
        Toolbox(author="test").add_hypothesis("OS-0005", "dust_occultation", "a clump", confidence=0.6)


def test_non_matching_or_absent_orbits_pass(case):
    _orbits(case, [_o(TID, 7.3, 0.0), _o(TID + 2, 0.41, 30.0)])
    assert report.binary_orbits(case)[0]["status"] == "pass"
    _orbits(case, [])
    assert report.binary_orbits(case)[0]["status"] == "pass"


def test_an_outage_or_an_old_case_is_never_read_as_no_binary(case):
    assert report.binary_orbits(case)[0]["status"] == "skip"
    _orbits(case, [], status="unavailable")
    (c,) = report.binary_orbits(case)
    assert c["status"] == "skip" and "not evidence" in c["finding"]


def test_dr4_orbit_query_reports_unavailable(monkeypatch):
    def down(q, timeout=120):
        raise ArchiveUnavailable("ESA down")
    monkeypatch.setattr(gaia, "adql", down)
    r = gaia.dr4_orbits(280.0, 66.0)
    assert r["status"] == "unavailable" and r["orbits"] == []


def test_dr4_orbit_query_parses_and_sorts(monkeypatch):
    df = pd.DataFrame(dict(source_id=[2, 1], solution_type=["SB1", "EclipsingBinary"], period=[3.3, 1.7],
                           significance=[10.0, np.nan], ra=[280.005, 280.0], dec=[66.0, 66.0], phot_g_mean_mag=[13.0, 11.0]))
    monkeypatch.setattr(gaia, "adql", lambda q, timeout=120: df)
    r = gaia.dr4_orbits(280.0, 66.0)
    assert r["status"] == "ok" and [o["source_id"] for o in r["orbits"]] == [1, 2] and r["orbits"][1]["sep_arcsec"] > 7
