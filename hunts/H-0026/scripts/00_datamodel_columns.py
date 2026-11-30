"""H-0026 step 0: the table and column names of ESA's draft Gaia DR4 data model, read from the PDF itself.

The draft (2026-06-26) is linked from https://www.cosmos.esa.int/web/gaia/dr4 :
https://anonftp.cosmos.esa.int/pub/GAIA_PUBLIC_DATA/Gaia_DR4/dr4-prerelease/gaia-dr4-prerelease-draft-data-model_2026-06-26.zip
Unzip it, run `pdftotext -layout` on the PDF, and pass the text file here. The PDF is 2.9 MB and is not committed.

    python3 -I hunts/H-0026/scripts/00_datamodel_columns.py /tmp/dr4abs/dm/dm.txt

Writes work/dr4_draft_columns.json: for every table its section, how it is served (TAP or DataLink) and its columns with
the one-line description. A name found there is "VERIFIED in the draft"; it is still a draft.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1] / "work"
SECTION = re.compile(r"^(\d+\.\d+)\s+([a-z][a-z0-9_]+) \[(TAP|DataLink)\]")
COLUMN = re.compile(r"^([a-z][a-z0-9_]+) : (.*)$")


def main() -> None:
    lines = Path(sys.argv[1]).read_text().splitlines()
    out: dict = {}
    cur = None
    for ln in lines:
        m = SECTION.match(ln)
        if m:
            cur = m.group(2)
            out[cur] = {"section": m.group(1), "access": m.group(3), "columns": {}}
            continue
        m = COLUMN.match(ln)
        if cur and m:
            out[cur]["columns"][m.group(1)] = m.group(2).strip()[:160]
    WORK.mkdir(exist_ok=True)
    (WORK / "dr4_draft_columns.json").write_text(json.dumps(out, indent=1))
    print(len(out), "tables;", sum(len(t["columns"]) for t in out.values()), "columns")
    for t in sys.argv[2:]:
        print("==", t, out[t]["access"], out[t]["section"])
        print("; ".join(out[t]["columns"]))


if __name__ == "__main__":
    main()
