"""H-0028 step 6: Gaia DR4 source ids of the named controls. Reads no light curve.

Gaia DR4's own `science_alerts` table gives the source of each alert; the 82 alerts of work/controls_gsa.csv are
looked up there. Writes work/controls_gsa_ids.csv. An alert without a row in that table is kept, with no id.

    python hunts/H-0028/scripts/06_controls_ids.py
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from tap import query  # noqa: E402


def main() -> None:
    gsa = pd.read_csv(HUNT / "work" / "controls_gsa.csv")
    names = ",".join(f"'{n}'" for n in gsa.Name)
    # ids are read as text: a 19-digit id does not survive a float, which is what a merge with a missing row makes of it
    ids = pd.read_csv(io.StringIO(query(f"SELECT name, source_id FROM gaiadr4.science_alerts WHERE name IN ({names})")),
                      dtype={"source_id": str})
    out = gsa.merge(ids.rename(columns={"name": "Name"}), on="Name", how="left")
    out["source_id"] = out.source_id.fillna("")
    out.to_csv(HUNT / "work" / "controls_gsa_ids.csv", index=False)
    print(len(out), "alerts;", int((out.source_id != "").sum()), "with a DR4 source id")


if __name__ == "__main__":
    main()
