"""The replication gate: a periodic hypothesis must pass a fixed test on TESS sectors the investigator never saw."""
import numpy as np
import pandas as pd
import pytest

from oddsky import tools as tools_mod
from oddsky.case.model import Case, Target
from oddsky.case.store import CaseStore
from oddsky.data.tess import holdout_pick
from oddsky.tools import Toolbox

P = 3.7


def _sectors(first: int, n: int, amp: float, rng, t0: float = 59000.0) -> pd.DataFrame:
    parts = []
    for k in range(n):
        t = t0 + 30 * k + np.arange(0, 25, 1 / 72)  # 20-min cadence, 25-day sectors
        y = amp * np.sin(2 * np.pi * t / P) + rng.normal(0, 0.001, t.size)
        parts.append(pd.DataFrame(dict(t_mjd=t, mag=y, err=0.001, band="TESS", survey="TESS", flag="",
                                       camera=f"S{first + k}", quality=0, n=1)))
    return pd.concat(parts, ignore_index=True)


@pytest.fixture
def make_case(tmp_path, monkeypatch, rng):
    monkeypatch.setenv("ODDSKY_HOME", str(tmp_path))
    (tmp_path / "cases").mkdir(exist_ok=True)
    monkeypatch.setattr(tools_mod._skeptic, "run", lambda store: {"checks": [], "summary": ""})

    def make(visible_amp: float, holdout_amp: float | None, name: str = "OS-0003") -> CaseStore:
        store = CaseStore(tmp_path / "cases" / name)
        store.save(Case(id=name, title="synthetic TESS star", target=Target(name="Synth-R", ra=270.0, dec=66.5)))
        store.write_series("tess", _sectors(1, 8, visible_amp, rng))
        if holdout_amp is not None:
            store.write_series("tess_holdout", _sectors(40, 6, holdout_amp, rng, t0=60500.0))
        return store
    return make


def test_a_real_period_passes_and_the_hypothesis_is_recorded(make_case):
    store = make_case(0.004, 0.004)
    tb = Toolbox(author="test")
    r = tb.replication_check("OS-0003", P)
    assert r["verdict"] == "passed" and r["data"].startswith("held-out") and r["budget_left"] == 2
    assert set(r) <= {"call_id", "verdict", "period", "data", "sectors", "budget_left"}  # binary: no per-sector detail
    tb.add_hypothesis("OS-0003", "rotation_spots", "spots at 3.7 d", confidence=0.8, period=P)
    h = store.load().hypotheses[-1]
    assert h.period == P
    entry = [e for e in store.ledger() if e["tool"] == "add_hypothesis"][-1]
    assert entry["args"]["replication"]["gate"] == "passed"


def test_a_period_seen_only_in_the_visible_sectors_is_refused(make_case):
    make_case(0.004, 0.0)
    tb = Toolbox(author="test")
    assert tb.replication_check("OS-0003", P)["verdict"] == "failed"
    with pytest.raises(ValueError, match="no passed replication_check"):
        tb.add_hypothesis("OS-0003", "rotation_spots", "spots", confidence=0.8, period=P)


def test_period_is_required_and_hedges_pass_without_a_check(make_case):
    make_case(0.004, 0.0)
    tb = Toolbox(author="test")
    with pytest.raises(ValueError, match="period="):
        tb.add_hypothesis("OS-0003", "pulsation", "pulsates", confidence=0.6)
    tb.add_hypothesis("OS-0003", "rotation_spots", "maybe spots", confidence=0.2, period=P)
    tb.add_hypothesis("OS-0003", "dust_occultation", "not periodic: not gated", confidence=0.6)


def test_harmonics_count_and_long_periods_are_not_gated(make_case):
    make_case(0.004, 0.004)
    tb = Toolbox(author="test")
    assert tb.replication_check("OS-0003", 2 * P)["verdict"] == "passed"
    tb.add_hypothesis("OS-0003", "rotation_spots", "spots", confidence=0.7, period=P)
    tb.add_hypothesis("OS-0003", "pulsation", "a Mira", confidence=0.7, period=320.0)


def test_the_held_out_series_is_invisible(make_case):
    store = make_case(0.004, 0.004)
    tb = Toolbox(author="test")
    with pytest.raises(PermissionError, match="replication_check"):
        tb.get_lightcurve("OS-0003", "tess_holdout")
    with pytest.raises(PermissionError):
        tb.periodogram("OS-0003", "tess_holdout")
    assert "tess_holdout" not in store.surveys() and "tess_holdout" in store.surveys(include_hidden=True)
    ov = tb.case_overview("OS-0003")
    assert not any("holdout" in k.lower() for k in ov["series"]) and "6 later sectors" in ov["held_out"]["TESS"]


def test_the_budget_stops_searching_the_held_out_data(make_case):
    make_case(0.0, 0.0)
    tb = Toolbox(author="test")
    for p in (1.1, 2.2, 3.3):
        tb.replication_check("OS-0003", p)
    with pytest.raises(ValueError, match="budget"):
        tb.replication_check("OS-0003", 4.4)
    assert tb.replication_check("OS-0003", 40.0)["verdict"] == "untestable"  # free: no data touched


def test_cases_without_held_out_data_fall_back_in_sample(make_case):
    make_case(0.004, None)
    r = Toolbox(author="test").replication_check("OS-0003", P)
    assert r["verdict"] == "passed" and "in-sample" in r["data"]


def test_trial_packets_never_carry_held_out_data(make_case, tmp_path):
    from oddsky.trials.build import build_packet
    store = make_case(0.004, 0.004)
    build_packet(store, tmp_path / "packet", "T-1", cutoff=None)
    assert "tess_holdout" not in CaseStore(tmp_path / "packet").surveys(include_hidden=True)


def test_holdout_sectors_spread_over_the_baseline():
    assert holdout_pick(5, 8) == [0, 1, 2, 3, 4]
    picks = holdout_pick(32, 8)
    assert len(picks) == 8 and picks[0] == 0 and picks[-1] == 31


def test_cases_without_tess_are_not_gated(make_case, tmp_path):
    store = CaseStore(tmp_path / "cases" / "OS-0004")
    store.save(Case(id="OS-0004", title="no TESS", target=Target(name="Synth-M", ra=10.0, dec=10.0)))
    Toolbox(author="test").add_hypothesis("OS-0004", "pulsation", "a Mira", confidence=0.9)
    entry = [e for e in store.ledger() if e["tool"] == "add_hypothesis"][-1]
    assert entry["args"]["replication"]["gate"] == "not applied"
