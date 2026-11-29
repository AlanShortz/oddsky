"""`oddsky doctor`: classes of mistake as code. Each test plants the mistake in a fresh directory."""

from pathlib import Path

from oddsky import doctor

REAL = [5959812622743175552, 6733428488637673984, 4152421080966024704, 4158424169627436800, 4090003970570642816,
        6020322385418675200, 5952322268527918208, 5862971688685406976, 5932843350525331968, 5863586423081438848,
        5882495205642608896, 4143495279954502016, 4070998667212085888, 4145977633638478336, 6772245406602788608,
        4482344869315388928, 5792808347020475136, 4047281037486358912, 2814899957818554880, 2814901091689919616,
        2814902088122369024, 2814938131487937536, 2814938612524284032, 2552415196187124224, 2552415367985815936]


def _csv(tmp_path: Path, name: str, col: str, values) -> Path:
    f = tmp_path / name
    f.write_text(col + ",x\n" + "".join(f"{v},1\n" for v in values))
    return f


def test_real_ids_pass_and_the_same_ids_through_a_float_fail(tmp_path):
    good = _csv(tmp_path, "good.csv", "source_id", REAL)
    bad = _csv(tmp_path, "bad.csv", "source_id", [int(float(i)) for i in REAL])       # looks like integers, is not
    sci = _csv(tmp_path, "sci.csv", "gaia_id", [repr(float(i)) for i in REAL[:3]])    # 5.959812622743176e+18
    dot = _csv(tmp_path, "dot.csv", "source_id", [f"{i}.0" for i in REAL[:3]])
    found = {Path(f.path).name for f in doctor.check_float_ids(tmp_path, [good, bad, sci, dot])}
    assert found == {"bad.csv", "sci.csv", "dot.csv"}


def test_one_id_repeated_is_one_observation(tmp_path):
    """A light-curve file repeats one id on every row. If that id happens to be a multiple of the spacing (one real id
    in eight is), fifty rows are not fifty pieces of evidence."""
    lucky = next(i for i in REAL if i % doctor.float_spacing(i) == 0)
    f = _csv(tmp_path, "lc.csv", "source_id", [lucky] * 50)
    assert doctor.check_float_ids(tmp_path, [f]) == []


def test_numbers_that_are_not_ids_are_left_alone(tmp_path):
    f = tmp_path / "t.csv"
    f.write_text("flux,mjd\n1.2e+18,58000.5\n3.4e+17,58001.5\n")
    assert doctor.check_float_ids(tmp_path, [f]) == []


def test_claims_without_calls_and_ladder(tmp_path):
    d = tmp_path / "cases" / "OS-9999"
    d.mkdir(parents=True)
    f = d / "case.yaml"
    f.write_text("id: OS-9999\nstatus: interpreted\nclaims:\n"
                 "- {id: C1, text: a, tag: computed, calls: []}\n- {id: C2, text: b, tag: computed, calls: [K1]}\n"
                 "- {id: C3, text: c, tag: inferred, calls: []}\n- {id: C4, text: d, tag: observed, calls: [], retracted: wrong}\n")
    found = doctor.check_claims(tmp_path, [f])
    assert [x.check for x in found] == ["claims_without_calls", "ladder"]
    assert "1 of 4" in found[0].detail and "C1" in found[0].detail and all(x.severity == "warn" for x in found)


def test_known_findings_are_reported_but_only_new_ones_fail(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "doctor_known.yaml").write_text("known:\n- {check: float_ids, path: old.csv}\n")
    assert doctor.load_known(tmp_path) == {("float_ids", "old.csv")}


def test_this_repository_has_no_new_failures():
    root = Path(__file__).resolve().parents[1]
    found = doctor.run(root)
    known = doctor.load_known(root)
    new = [f for f in found if f.severity == "fail" and (f.check, f.path) not in known]
    assert not new, new
