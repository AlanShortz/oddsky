"""Cut the tables behind the H-0028 research note from the hunt's outputs, so that claims.py can recompute every number.
usage (repo root): uv run python docs/papers/rnaas_h0028/build_receipts.py [RUN_DIR] [ATLAS_DIR]
RUN_DIR (default ~/oddsky-runs/h0028/sky) holds the whole-sky run's reports/ and cand_scans/; ATLAS_DIR
(default ~/oddsky-runs/h0028/atlas) the raw ATLAS forced-photometry replies. data/os0041_gaia_source.csv is the
Gaia DR4 archive row (ESA TAP, 6 December 2026) and is not rebuilt here."""
import glob
import json
import os
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
from oddsky.data import atlas  # noqa: E402

D = Path("docs/papers/rnaas_h0028/data")
W = Path("hunts/H-0028/work")
RUN = Path(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/oddsky-runs/h0028/sky"))
ATL = Path(sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/oddsky-runs/h0028/atlas"))
STAR = 1833311158287283584

for f in ("catalogue.csv", "catalogue_summary.json", "rate.json", "sky_plants_summary.json", "sky_counts.json",
          "memory_controls.json", "memory_controls.csv", "k7_summary.json", "gaia_only_untested.csv"):
    shutil.copyfile(W / f, D / f)
e = pd.read_csv(W / "sky_efficiency.csv", low_memory=False)
e[e.cut.isin(["all", "by_mag"])].to_csv(D / "efficiency.csv", index=False)
json.dump(json.loads((W / "sky_efficiency_summary.json").read_text()), open(D / "efficiency_summary.json", "w"), indent=1)

reports = [json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(RUN / "reports" / "*.json")))]
tot = {k: int(sum(r[k] for r in reports)) for k in ("files", "bytes", "rows", "sources", "searched")}
tot["regions"] = len(reports)
json.dump(tot, open(D / "run_totals.json", "w"), indent=1)

lc = pd.read_parquet("cases/OS-0041/data/gaia_epoch.parquet")
lc.to_csv(D / "os0041_gaia_g.csv", index=False)
sc = pd.read_parquet(RUN / "cand_scans" / "region=30232.parquet")
sc[sc.source_id == STAR].assign(mjd0=lambda x: x.t0 + 55197.0, mjd1=lambda x: x.t1 + 55197.0).to_csv(D / "os0041_gaia_scans.csv", index=False)
raw = atlas.parse((ATL / f"{STAR}_2737.955.txt").read_text())
raw.to_csv(D / "os0041_atlas_raw.csv", index=False)
print(tot, len(lc), len(raw))
