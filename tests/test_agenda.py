"""The agenda: dated work becomes due, missed chances are said to be missed, closed entries need an outcome."""

import datetime as dt
from pathlib import Path

import pytest

from oddsky import agenda

D = dt.date(2026, 12, 2)


def _write(tmp_path: Path, text: str) -> Path:
    (tmp_path / "docs").mkdir(exist_ok=True)
    (tmp_path / "docs" / "agenda.yaml").write_text(text)
    return tmp_path


def test_states_follow_the_calendar(tmp_path):
    root = _write(tmp_path, """
- {id: A-1, what: grade the forecast, due: 2026-12-02, how: "uv run python grade.py"}
- {id: A-2, what: seal before the release, due: 2026-11-28, until: 2026-12-01}
- {id: A-3, what: next eclipse, due: 2028-01-17, needs: observation}
- {id: A-4, what: answer the referee, trigger: the journal replies, needs: human}
- {id: A-5, what: measure the selection function}
- {id: A-6, what: old work, status: done, outcome: "merged in #94"}
""")
    items = agenda.load(root)
    states = {i.id: i.state(D) for i in items}
    assert states == {"A-1": "due", "A-2": "missed", "A-3": "upcoming", "A-4": "waiting", "A-5": "anytime", "A-6": "done"}
    shown = [i.id for _, i in agenda.view(items, D, horizon_days=60)]
    assert shown == ["A-2", "A-1", "A-5", "A-4"]            # missed first, then due; far-off and closed work hidden
    assert [i.id for _, i in agenda.view(items, D, everything=True)][-1] == "A-6"
    assert {i.id: i.state(dt.date(2026, 11, 30)) for i in items}["A-2"] == "due"


def test_a_closed_entry_needs_an_outcome_and_ids_are_unique(tmp_path):
    with pytest.raises(ValueError, match="outcome"):
        agenda.load(_write(tmp_path, "- {id: A-1, what: x, status: dropped}\n"))
    with pytest.raises(ValueError, match="duplicate"):
        agenda.load(_write(tmp_path, "- {id: A-1, what: x}\n- {id: A-1, what: y}\n"))
    with pytest.raises(ValueError, match="needs"):
        agenda.load(_write(tmp_path, "- {id: A-1, what: x, needs: nobody}\n"))


def test_the_repository_agenda_loads():
    root = Path(__file__).resolve().parents[1]
    items = agenda.load(root)
    assert items, "docs/agenda.yaml is the continuation mechanism; it must exist and parse"
    assert all(i.what for i in items)
