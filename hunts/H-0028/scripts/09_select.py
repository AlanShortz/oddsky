"""H-0028 step 9: the candidate lists of a pass, from the task outputs (blocks/, nulls/, reports/).

    python hunts/H-0028/scripts/09_select.py ~/oddsky-runs/h0028/sky sky [planted_ids.txt]

Grades (amendments A4, A6 and A9):
  G  significant in Gaia alone: passes the in-search checks, isolated, at least 4 event visits (not leaning on
     absences if the star fails the 8% loss rule), shuffle_p <= 0.02, tier M or X, and dark (depth floor <= 0.10)
  W  weak: any other candidate that passes the in-search checks; needs confirmation outside Gaia
Writes work/<run>_events_G.csv, work/<run>_events_W_dark.csv (weak events that are dark; tier H with a depth limit
<= 0.10), work/<run>_counts.json (counts per grade, tier and depth class beside the null expectation of each cell).
Planted stars, if a list is given, are removed and counted.
"""

from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUNT.parents[1] / "src"))
from oddsky.sky import gaia_dark as gd  # noqa: E402


def load(root: str, kind: str) -> pd.DataFrame:
    parts = [pd.read_parquet(p) for p in sorted(glob.glob(f"{root}/{kind}/*.parquet")) if os.path.getsize(p) > 1500]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True)


def main(root: str, run: str, planted: str | None = None) -> None:
    bl = load(root, "blocks")
    bl = bl[bl.candidate & ~bl.k_fail].copy()
    n_planted = 0
    if planted:
        ids = {int(x) for x in Path(planted).read_text().split()}
        n_planted = int(bl.source_id.isin(ids).sum())
        bl = bl[~bl.source_id.isin(ids)]
    nulls = load(root, "nulls")
    if planted:
        nulls = nulls[~nulls.source_id.isin(ids)]
    # amendment A9: the event visits of a star that fails the 8% loss rule may not lean on absences (section 3 says
    # absences count only for stars that pass it; the search code counted them regardless). The stored columns cannot
    # separate the two kinds of visit, so such an event counts as significant only if it has no absence at all.
    for d in (bl, nulls):
        d["visits_ok"] = (d.loss <= 0.08) | (d.n_absent == 0)
        d["significant"] = d.significant & d.visits_ok
    bl["grade"] = "W"
    bl.loc[bl.significant & bl.tier.isin(["M", "X"]) & (bl.depth_class == "dark"), "grade"] = "G"
    ra, dec = gd.cell_radec(bl.source_id.to_numpy())
    bl["ra_cell"], bl["dec_cell"] = ra, dec
    bl["mjd_first"], bl["mjd_last"] = bl.t_first_deep + 55197.0, bl.t_last_deep + 55197.0
    sig = bl[bl.significant]
    nsig = nulls[nulls.significant]
    weight = nsig.kind.map({"deep": 1, "sample": 400})
    cells = []
    for (tier, depth), x in sig.groupby([sig.tier.replace("X", "M"), "depth_class"]):
        sel = (nsig.tier.replace("X", "M") == tier) & (nsig.depth_class == depth) & ((nsig.kind == "sample") == (tier == "H"))
        null = float(weight[sel].sum())
        cells.append(dict(tier=tier, depth_class=depth, significant=int(len(x)), null_expected=null,
                          null_rows=int(sel.sum()), ratio=round(null / len(x), 3), f3_failed=bool(null >= 0.2 * len(x))))
    counts = dict(run=run, regions=len(glob.glob(f"{root}/reports/*.json")), planted_candidates_removed=n_planted,
                  candidates_passing_checks=int(len(bl)), by_grade={k: int(v) for k, v in bl.grade.value_counts().items()},
                  by_tier={k: int(v) for k, v in bl.tier.value_counts().items()}, significant_cells=cells,
                  grade_G=dict(events=int((bl.grade == "G").sum()), stars=int(bl[bl.grade == "G"].source_id.nunique()),
                               closed=int((bl.closed & (bl.grade == "G")).sum()),
                               steady=int((~bl.variable_baseline & (bl.grade == "G")).sum())),
                  weak_dark=dict(events=int(((bl.grade == "W") & (bl.depth_class == "dark")).sum()),
                                 by_tier={k: int(v) for k, v in bl[(bl.grade == "W") & (bl.depth_class == "dark")].tier.value_counts().items()}))
    (HUNT / "work" / f"{run}_counts.json").write_text(json.dumps(counts, indent=1) + "\n")
    drop = [c for c in ("chunk", "block", "n_bright", "depth_single", "star_ok", "candidate", "k_fail") if c in bl]
    bl.drop(columns=drop)[bl.grade == "G"].sort_values("depth").to_csv(HUNT / "work" / f"{run}_events_G.csv", index=False)
    bl.drop(columns=drop)[(bl.grade == "W") & (bl.depth_class == "dark")].sort_values("depth").to_csv(
        HUNT / "work" / f"{run}_events_W_dark.csv", index=False)
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
