"""The DR4-day absence runner against a stand-in archive built from simulated tables: the queries, the replies' parsing,
the grading quantities of the sealed OS-0014 forecast, and every path on which the archive does not answer."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

from oddsky.analysis import absence as A
from oddsky.dr4day import absence as D
from oddsky.dr4day import absence_sim as S

SEALED = Path("cases/OS-0014/predictions/dr4_occultation.md")
spec = importlib.util.spec_from_file_location("dr4_absence", "scripts/dr4_absence.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


@pytest.fixture(scope="module")
def gost():
    return A.parse_gost(Path("cases/OS-0014/data/external/gost_2014_2020.csv").read_text())


def star(arc, gost, **kw):
    o = D.OS0014
    return D.star(arc, D.names(kw.pop("over", None)), dr3_id=o["dr3_id"], ra=o["ra"], dec=o["dec"], gost=gost,
                  interval=(56863.44, 58868.92), settings=D.Settings(extra_dr3_ids=o["neighbours"]),
                  params=A.Params(baseline_before=o["baseline_before"]))


def test_every_name_has_a_status_and_draft_names_are_in_the_draft():
    cols = json.loads(Path("hunts/H-0026/work/dr4_draft_columns.json").read_text())
    tables = {"onboard": "onboard_detection_af_xp", "astrometry": "all_source_astrometry", "photometry": "all_source_photometry",
              "neighbourhood": "dr3_neighbourhood", "epoch": "epoch_photometry"}
    for key, name in D.NAMES.items():
        assert name.status in ("VERIFIED", "VERIFIED-DRAFT", "ASSUMED") and name.source
        group, _, _ = key.partition(".")
        if group == "table":
            assert name.value in cols, key
        elif group in tables and name.status != "ASSUMED":
            assert name.value in cols[tables[group]]["columns"], key
    assert cols["onboard_detection_af_xp"]["access"] == "TAP" and cols["epoch_photometry"]["access"] == "DataLink"
    assert "source_id" not in cols["onboard_detection_af_xp"]["columns"]      # why "unmatched" needs the transit id
    assert D.names({"onboard.g_mag": "x"})["onboard.g_mag"] == "x"
    with pytest.raises(ValueError):
        D.names({"nonsense": "x"})
    assert D.split_overrides({"abs.schema": "g", "pause_s": "1"}) == ({"pause_s": "1"}, {"schema": "g"})


@pytest.mark.parametrize("mode,kw,outcome,cls", [
    ("ok", {}, "A", "matched_faint"),
    ("unmatched", {}, "B", "unmatched_detection"),
    ("second_source", {}, "B", "second_source"),
    ("second_source", {"second_has_photometry": True}, "A", "second_source"),
])
def test_os0014_quantities_by_cross_match_behaviour(gost, mode, kw, outcome, cls):
    res = star(S.SimArchive([S.os0014(mode, gost=gost, **kw)]), gost)
    assert res["status"] == "ok" and not res["problems"]
    lc = res["lightcurve"]
    deep = lc[(lc.t_mjd > 57866.5) & (lc.t_mjd < 57883.9)]
    assert len(deep) == 5 and set(deep.cls) == {cls}
    q = D.os0014_quantities(res)
    assert q["outcome_by_test_order"] == outcome
    assert q["ingress"]["band"] == "0.15 to 1.2" and len(q["ingress"]["transits"]) == 2
    assert q["onboard"]["result"] == "pass" and q["onboard"]["n_with_faint_detection"] == 5 and not q["onboard"]["bright_at_2_or_more"]
    assert q["neighbours_with_3_or_more"] == 3 and abs(q["baseline_g"] - 12.455) < 0.01
    assert q["second_source_has_epoch_astrometry_in_window"] == (mode == "second_source")
    if mode == "second_source":
        assert q["second_sources"][0]["quality_flag"] == 8 and q["tests"]["A_by_second_source"] == bool(kw)
    md = D.os0014_grade_draft(q, res, release="sim", when="now", simulated=True)
    assert "SIMULATED" in md and f"Outcome by the test order: {outcome}" in md


def test_an_ordinary_star_is_outcome_c_and_rows_without_flux_are_flagged(gost):
    sim = S.os0014("ok", gost=gost)
    plain = A.simulate(gost, A.SimStar(int(D.OS0014["dr3_id"]), 0, 0, 12.455), D.OS0014["ra"], D.OS0014["dec"],
                       A.SimConfig(comparison=[]))
    sim["epoch_photometry"][int(D.OS0014["dr3_id"])] = plain["epoch_photometry"][int(D.OS0014["dr3_id"])]
    q = D.os0014_quantities(star(S.SimArchive([sim]), gost))
    assert q["outcome_by_test_order"] == "C" and q["ingress"]["band"] == "less than 0.15"
    q = D.os0014_quantities(star(S.SimArchive([S.os0014("no_flux", gost=gost)]), gost))
    assert q["star_rows_in_window_without_flux"] == 5 and q["outcome_by_test_order"] == "B"
    assert any("without a flux" in x or "no G flux" in x for x in q["notes"])


def test_a_table_that_does_not_answer_is_named_and_voids_only_what_needs_it(gost):
    res = star(S.SimArchive([S.os0014("unmatched", gost=gost)], fail=("onboard_detection_af_xp",)), gost)
    assert res["status"] == "partial" and "onboard_detection_af_xp" in res["problems"][0]
    q = D.os0014_quantities(res)
    assert q["onboard"]["result"] == "void" and q["outcome_by_test_order"] == "B"
    deep = res["lightcurve"][(res["lightcurve"].t_mjd > 57866.5) & (res["lightcurve"].t_mjd < 57883.9)]
    assert set(deep.cls) == {"no_detection"} and deep.limit_mag.between(19, 20.6).all()
    res = star(S.SimArchive([S.os0014("unmatched", gost=gost)], fail=("EPOCH_PHOTOMETRY",)), gost)
    assert res["status"] == "unavailable" and "lightcurve" not in res
    res = star(S.SimArchive([], closed=True), gost)
    assert res["status"] == "unavailable" and "Preparing for Gaia DR4" in res["problems"][0]
    with pytest.raises(Exception, match="markup"):
        D.datalink(S.SimArchive([], closed=True), D.names(), ["1"], "EPOCH_PHOTOMETRY")
    # a star the release does not know is not classified
    res = star(S.SimArchive([S.os0014("unmatched", gost=gost)], idmap={D.OS0014["dr3_id"]: "999"}), gost)
    assert res["status"] == "unavailable" and "no DR4 source" in res["problems"][0]


def test_probe_names_what_is_wrong_and_an_override_fixes_it(gost):
    sims = [S.os0014("unmatched", gost=gost)]
    assert D.probe(S.SimArchive(sims), D.names())["ok"]
    arc = S.SimArchive(sims, rename={"g_mag_onboard": "g_mag", "onboard_detection": "onboard_detection_af_xp"})
    p = D.probe(arc, D.names())
    assert not p["ok"] and p["wrong"][0]["key"] == "table.onboard" and p["wrong"][0]["nearest"] == ["onboard_detection"]
    over = {"table.onboard": "onboard_detection"}
    p = D.probe(arc, D.names(over))
    assert not p["ok"] and [(w["key"], w["nearest"][0]) for w in p["wrong"]] == [("onboard.g_mag", "g_mag_onboard")]
    assert "--set abs.onboard.g_mag=" in p["fixes"][0]
    over["onboard.g_mag"] = "g_mag_onboard"
    assert D.probe(arc, D.names(over))["ok"]
    assert not D.probe(S.SimArchive(sims, schema="gaiadr4_1"), D.names())["ok"]
    with pytest.raises(Exception, match="Preparing"):
        D.probe(S.SimArchive([], closed=True), D.names())
    box = D.onboard(S.SimArchive(sims), D.names({"onboard.cone": "box"}), D.OS0014["ra"], D.OS0014["dec"], 5.0)
    cone = D.onboard(S.SimArchive(sims), D.names(), D.OS0014["ra"], D.OS0014["dec"], 5.0)
    assert len(cone) > 40 and len(box) >= len(cone) and str(cone.transit_id.dtype) == "int64"


def test_runner_offline_writes_tables_and_never_touches_the_sealed_forecast(tmp_path, capsys):
    before = hashlib.sha256(SEALED.read_bytes()).hexdigest()
    draft = runner.CASE_DRAFT
    had_draft = draft.exists()
    assert runner.run(["--simulate", "unmatched", "--out", str(tmp_path / "a")]) == 0
    out = capsys.readouterr().out
    assert "outcome by test order B" in out and "on-board forecast pass" in out
    lc = pd.read_csv(tmp_path / "a" / "stars" / f"{D.OS0014['dr3_id']}_lightcurve.csv", dtype={"other_source_id": str})
    assert (lc.cls == "unmatched_detection").sum() == 5 and lc.transit_id.dtype == "int64"
    ev = pd.read_csv(tmp_path / "a" / "stars" / f"{D.OS0014['dr3_id']}_events.csv")
    assert len(ev) == 1 and ev.n_transits[0] == 7 and ev.n_visits[0] == 3
    s = pd.read_csv(tmp_path / "a" / "summary.csv", dtype={"source_id": str, "dr4_id": str})
    assert len(s) == 4 and set(s.status) == {"ok"} and s.source_id[0] == D.OS0014["dr3_id"]
    assert (tmp_path / "a" / "raw" / D.OS0014["dr3_id"] / "onboard_detection_af_xp.csv").exists()
    q = json.loads((tmp_path / "a" / "os0014_grade_draft.json").read_text())
    assert q["outcome_by_test_order"] == "B"
    assert "SIMULATED" in (tmp_path / "a" / "summary.md").read_text()
    assert runner.run(["--simulate", "closed", "--out", str(tmp_path / "b")]) == 2
    assert "unavailable" in capsys.readouterr().out and not (tmp_path / "b" / "summary.csv").exists()
    assert runner.run(["--names"]) == 0 and "ASSUMED" in capsys.readouterr().out
    assert hashlib.sha256(SEALED.read_bytes()).hexdigest() == before
    assert draft.exists() == had_draft            # a simulated run writes nothing into the case


def test_runner_exits_2_when_part_of_the_archive_is_silent(tmp_path, capsys, gost):
    arc = S.SimArchive([S.os0014("unmatched", gost=gost)], fail=("onboard_detection_af_xp WHERE 1 = CONTAINS(POINT('ICRS', ra_low_precision, dec_low_precision), CIRCLE('ICRS', 278.2758503, -36.1203355, 0.0083",))
    (tmp_path / "gost.csv").write_text(Path("cases/OS-0014/data/external/gost_2014_2020.csv").read_text().replace("OS-0014,", f"{D.OS0014['dr3_id']},"))
    t = tmp_path / "t.csv"
    t.write_text("source_id,ra,dec,name\n4.08e+18,1,2,x\n")
    with pytest.raises(SystemExit, match="floats"):
        runner.target_list(str(t), with_cases=False)
    code = runner.run(["--no-cases", "--out", str(tmp_path), "--limit", "0"], arc=arc)
    out = capsys.readouterr().out
    assert code == 2 and "unavailable" in out and "on-board forecast void" in out
