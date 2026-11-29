"""The hosted service's pure parts: the hash chain, sealing and grading, the scoreboard, workspaces."""

import json

import pytest

pytest.importorskip("webauthn")

from oddsky.hosted import db as dbmod  # noqa: E402
from oddsky.hosted import sky  # noqa: E402
from oddsky.hosted.ledger import GENESIS, verify  # noqa: E402


@pytest.fixture(autouse=True)
def memdb(monkeypatch):
    monkeypatch.setattr(dbmod, "_db", dbmod.MemoryDB())
    sky._cache.clear()


def _pred(p=0.8, pid="P1"):
    return {"id": pid, "statement": "s", "probability": p,
            "check": {"series": "AAVSO:V", "start": 61000.0, "end": 61100.0, "statistic": "median", "op": "<", "value": 0.1}}


def test_chain_verifies_and_detects_tampering():
    a = sky.seal(observer="ASH", agent="t", model="m", case="OS-0001", target="x", prediction=_pred())
    b = sky.seal(observer="ASH", agent="t", model="m", case="OS-0001", target="x", prediction=_pred(pid="P2"))
    rows = dbmod.db().log_range()
    assert a["prev"] == GENESIS and b["prev"] == a["hash"]
    assert verify(rows)["ok"]
    body = json.loads(rows[0]["body"])
    body["probability"] = 0.99
    rows[0] = {**rows[0], "body": json.dumps(body)}
    assert not verify(rows)["ok"]


def test_grades_feed_the_scoreboard():
    a = sky.seal(observer="ASH", agent=None, model="m1", case="C", target=None, prediction=_pred(0.9))
    b = sky.seal(observer="ASH", agent=None, model="m1", case="C", target=None, prediction=_pred(0.2, "P2"))
    sky.grade_entry(a, "true")
    sky.grade_entry(b, "true")
    d = sky.docket()
    row = d["board"]["observers"][0]
    assert row["graded"] == 2 and row["true"] == 2
    assert row["brier"] == pytest.approx(((0.9 - 1) ** 2 + (0.2 - 1) ** 2) / 2)
    assert not dbmod.db().all("pending")


def test_workspace_case_ids_use_the_observer_code(tmp_path):
    from oddsky.case.store import CaseStore
    from oddsky.paths import workspace

    (tmp_path / "cases" / "ASH-0001").mkdir(parents=True)
    with workspace(tmp_path, case_prefix="ASH"):
        assert CaseStore.next_case_id() == "ASH-0002"


def test_git_import_is_idempotent():
    import os

    os.environ.setdefault("ODDSKY_ADMIN_TOKEN", "t")
    from starlette.testclient import TestClient

    from oddsky.hosted import app as appmod

    appmod.ADMIN = "t"
    item = {"case": "OS-0015", "target": "x", "model": "m", "at": "2026-10-27T00:00:00+00:00",
            "prediction": {"id": "P1", "statement": "s", "probability": 0.7, "check": None, "resolve_by": "2028-01-01"}}
    with TestClient(appmod.create_app(), base_url="https://oddsky.ai") as c:
        h = {"x-oddsky-admin": "t"}
        assert c.post("/api/admin/genesis", json={"items": [item]}, headers=h).json()["sealed"] == [1]
        r = c.post("/api/admin/genesis", json={"items": [item, {**item, "prediction": {**item["prediction"], "id": "P2"}}]}, headers=h).json()
        assert r["skipped"] == 1 and r["sealed"] == [2]
        # another agent's forecast with the same number on the same packet is another forecast, and a repeat within
        # one request is still a repeat
        t = {**item, "trial": "t-002", "packet": "H01"}
        r = c.post("/api/admin/genesis", json={"items": [t, {**t, "model": "other"}, {**t, "model": "other"}]}, headers=h).json()
        assert r["skipped"] == 1 and r["sealed"] == [3, 4]


def _gaia_case(tmp_path, t, mag, release, g_cat=15.0):
    import pandas as pd

    from oddsky.case.model import Case, Target
    from oddsky.case.store import CaseStore

    store = CaseStore(tmp_path / "cases" / "OS-9999")
    (tmp_path / "cases" / "OS-9999").mkdir(parents=True, exist_ok=True)
    store.save(Case(id="OS-9999", title="t", target=Target(name="x", ra=1.0, dec=2.0)))
    store.write_series("gaia_epoch", pd.DataFrame({"t_mjd": t, "mag": mag, "err": 0.01, "band": "G", "survey": "GAIA", "flag": ""}))
    store.write_provenance({"gaia_epoch": {"query": {"release_used": release}}})
    store.write_context({"gaia": {"G": g_cat}})
    return store


def test_grader_holds_a_gaia_check_answered_by_the_wrong_release_or_the_wrong_star(tmp_path):
    """A grade is permanent. A DR4-era window must not be graded on a DR3 fallback, nor on a light curve whose median
    is not the star's catalogue brightness (the DR3 id may belong to another star in a later release)."""
    import numpy as np

    from oddsky.case.model import Check
    from oddsky.hosted import sky

    chk = Check(series="GAIA:G", start=57100.0, end=58868.99999, statistic="median", op="<", value=15.5, baseline=None)
    t3, t4 = np.linspace(56900, 57900, 40), np.linspace(56900, 58860, 80)

    dr3 = _gaia_case(tmp_path / "a", t3, 15.0, "Gaia DR3")           # three or more points in the window, wrong release
    hold = sky.gaia_hold(dr3, chk, dr3.series("gaia_epoch"))
    assert hold and "waiting for a release" in hold

    dr4 = _gaia_case(tmp_path / "b", t4, 15.0, "Gaia DR4")           # the release that covers the window's last day
    assert sky.gaia_hold(dr4, chk, dr4.series("gaia_epoch")) is None

    other = _gaia_case(tmp_path / "c", t4, 17.2, "Gaia DR4")         # right release, some other star
    assert "identity doubt" in sky.gaia_hold(other, chk, other.series("gaia_epoch"))

    lens = np.full(80, 15.0)
    lens[30:36] = 12.5                                               # an event moves a few transits, not the median
    ev = _gaia_case(tmp_path / "d", t4, lens, "Gaia DR4")
    assert sky.gaia_hold(ev, chk, ev.series("gaia_epoch")) is None

    dr5 = Check(series="GAIA:G", start=59600.0, end=60095.99999, statistic="median", op="<", value=15.5, baseline=None)
    assert "waiting for a release" in sky.gaia_hold(dr4, dr5, dr4.series("gaia_epoch"))   # 2022-23 windows wait for DR5

    inside = Check(series="GAIA:G", start=57000.0, end=57500.0, statistic="median", op="<", value=15.5, baseline=None)
    assert sky.gaia_hold(dr3, inside, dr3.series("gaia_epoch")) is None                   # DR3 data that reach the end
    aavso = Check(series="AAVSO:V", start=1.0, end=2.0, statistic="median", op="<", value=1.0, baseline=None)
    assert sky.gaia_hold(dr3, aavso, dr3.series("gaia_epoch")) is None                    # other surveys: unchanged
