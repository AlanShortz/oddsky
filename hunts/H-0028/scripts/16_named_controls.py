"""H-0028 step 16: the named controls (prediction document, section 5.4), scored after the whole-sky run.

    python hunts/H-0028/scripts/16_named_controls.py RUN_DIR

(a) The 82 Gaia Science Alerts published before 20 January 2020 with an alert at least 1.5 mag fainter than the
historic magnitude (work/controls_gsa_ids.csv). For each: does its DR4 source have a block with a deep transit in
this run, a candidate that passes the in-search checks, a dark one, and is it in the catalogue?
An alert 1.5 mag down is at 25% of normal light: the edge of this search's "deep" class, well short of "dark"
(2.5 mag). So most are not expected to be dark candidates; the table says how many reach each stage.
(b) The 33 names written from memory were not resolved to DR4 sources and are not scored: stated, not hidden.

Writes work/named_controls.csv and work/named_controls.json.
"""

from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

import pandas as pd

HUNT = Path(__file__).resolve().parents[1]


def main(run: str) -> None:
    gsa = pd.read_csv(HUNT / "work" / "controls_gsa_ids.csv", dtype={"source_id": str})
    ids = {int(s) for s in gsa.source_id.dropna() if s}
    cols = ["source_id", "tier", "candidate", "k_fail", "depth", "depth_class", "closed", "n_deep", "n_event_visits", "gmag"]
    parts = []
    for p in sorted(glob.glob(f"{run}/blocks/*.parquet")):
        if os.path.getsize(p) > 1500:
            d = pd.read_parquet(p, columns=cols)
            parts.append(d[d.source_id.isin(ids)])
    bl = pd.concat(parts, ignore_index=True)
    cat = set(pd.read_csv(HUNT / "work" / "catalogue.csv").source_id)
    rows = []
    for r in gsa.itertuples():
        sid = int(r.source_id) if isinstance(r.source_id, str) and r.source_id else None
        b = bl[bl.source_id == sid] if sid else bl.iloc[:0]
        good = b[b.candidate & ~b.k_fail]
        rows.append(dict(name=r.Name, source_id=r.source_id, alert_fade_mag=r.fade, alert_class=r.Class, has_block=bool(len(b)),
                         candidate=bool(len(good)), dark_candidate=bool((good.depth_class == "dark").any()),
                         deepest=float(b.depth.min()) if len(b) else None, in_catalogue=bool(sid in cat)))
    out = pd.DataFrame(rows)
    out.to_csv(HUNT / "work" / "named_controls.csv", index=False)
    deep = out[out.alert_fade_mag >= 2.5]
    summary = dict(alerts=int(len(out)), with_dr4_source=int((out.source_id.fillna("") != "").sum()), with_block=int(out.has_block.sum()),
                   candidate=int(out.candidate.sum()), dark_candidate=int(out.dark_candidate.sum()), in_catalogue=int(out.in_catalogue.sum()),
                   alerts_fading_2p5_mag_or_more=dict(n=int(len(deep)), with_block=int(deep.has_block.sum()), candidate=int(deep.candidate.sum()),
                                                      dark_candidate=int(deep.dark_candidate.sum()), in_catalogue=int(deep.in_catalogue.sum())),
                   names_from_memory="33 names (work/controls_memory.csv) were not resolved to DR4 sources and are not scored")
    (HUNT / "work" / "named_controls.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    print(out[out.alert_fade_mag >= 2.2].to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
