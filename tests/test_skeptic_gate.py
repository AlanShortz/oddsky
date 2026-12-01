"""The Skeptic gate: hard Skeptic failures block confident astrophysical verdicts unless overridden."""
import pytest

from oddsky import tools as tools_mod
from oddsky.tools import Toolbox


def _fail_report(store):
    return {"checks": [{"id": "tess_sys_Sa", "title": "dips sit on momentum dumps", "status": "fail"}], "summary": ""}


def test_confident_astrophysical_hypothesis_is_refused_on_a_hard_fail(dusty_case, monkeypatch):
    monkeypatch.setattr(tools_mod._skeptic, "run", _fail_report)
    tb = Toolbox(author="test")
    with pytest.raises(ValueError, match="skeptic_override"):
        tb.add_hypothesis("OS-0001", "eclipse_companion", "periodic dips", confidence=0.7)


def test_override_reason_is_accepted_and_logged(dusty_case, monkeypatch):
    monkeypatch.setattr(tools_mod._skeptic, "run", _fail_report)
    tb = Toolbox(author="test")
    tb.add_hypothesis("OS-0001", "eclipse_companion", "periodic dips", confidence=0.7,
                      skeptic_override="dips repeat at a period unrelated to the dump times")
    entry = [e for e in dusty_case.ledger() if e["tool"] == "add_hypothesis"][-1]
    assert "skeptic_override" in entry["args"]


def test_artifact_classes_and_small_hedges_are_never_blocked(dusty_case, monkeypatch):
    monkeypatch.setattr(tools_mod._skeptic, "run", _fail_report)
    tb = Toolbox(author="test")
    tb.add_hypothesis("OS-0001", "artifact_instrumental", "spacecraft", confidence=0.8)
    tb.add_hypothesis("OS-0001", "normal", "quiet", confidence=0.1)
    tb.add_hypothesis("OS-0001", "eruptive", "cannot rule out", confidence=0.03)


def test_no_gate_without_a_hard_fail(dusty_case):
    Toolbox(author="test").add_hypothesis("OS-0001", "dust_occultation", "a clump", confidence=0.6)
