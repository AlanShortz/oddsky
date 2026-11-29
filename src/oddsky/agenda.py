"""The living agenda: what Oddsky should do next, and when the sky or the calendar makes it possible.

`docs/agenda.yaml` holds one entry per piece of work. An entry is due when its date has come (`due`), or opens when an
outside event does (`trigger`: a data release, a journal's answer, an eclipse). `oddsky agenda` lists what is due today,
what comes next, and what waits on a person. It is how an investigator who was not here yesterday, or a model that did
not exist then, picks the work up without rereading everything.

An entry is never deleted. It is closed with `status: done` or `dropped` and one line saying what happened.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

STATUSES = ("open", "done", "dropped")
NEEDS = ("agent", "human", "expert", "observation")


class Item(BaseModel):
    id: str
    what: str
    why: str = ""
    how: str = ""                       # the command, script or document to start from
    due: dt.date | None = None          # act on or after this date
    until: dt.date | None = None        # after this the chance is gone (a seal before a release, an eclipse)
    trigger: str = ""                   # an outside event that opens it, in words, when no date is known
    needs: str = "agent"                # who can do it: agent | human (a decision) | expert | observation
    status: str = "open"
    outcome: str = ""
    refs: list[str] = Field(default_factory=list)

    def state(self, today: dt.date) -> str:
        if self.status != "open":
            return self.status
        if self.until and today > self.until:
            return "missed"
        if self.due and today >= self.due:
            return "due"
        if self.due:
            return "upcoming"
        return "waiting" if self.trigger else "anytime"


def load(root: Path) -> list[Item]:
    f = root / "docs" / "agenda.yaml"
    if not f.exists():
        return []
    items = [Item.model_validate(x) for x in yaml.safe_load(f.read_text()) or []]
    ids = [i.id for i in items]
    if len(set(ids)) != len(ids):
        raise ValueError(f"duplicate agenda ids: {sorted({i for i in ids if ids.count(i) > 1})}")
    for i in items:
        if i.status not in STATUSES:
            raise ValueError(f"{i.id}: status {i.status!r} is not one of {STATUSES}")
        if i.needs not in NEEDS:
            raise ValueError(f"{i.id}: needs {i.needs!r} is not one of {NEEDS}")
        if i.status != "open" and not i.outcome:
            raise ValueError(f"{i.id}: closed without an outcome")
    return items


ORDER = {"missed": 0, "due": 1, "upcoming": 2, "anytime": 3, "waiting": 4, "done": 5, "dropped": 6}


def view(items: list[Item], today: dt.date, horizon_days: int = 60, everything: bool = False) -> list[tuple[str, Item]]:
    out = []
    for i in items:
        st = i.state(today)
        if not everything:
            if st in ("done", "dropped"):
                continue
            if st == "upcoming" and i.due and (i.due - today).days > horizon_days:
                continue
        out.append((st, i))
    return sorted(out, key=lambda x: (ORDER[x[0]], x[1].until or x[1].due or dt.date.max, x[1].id))
