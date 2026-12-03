"""Cut the tables the OS-0014 note's receipts read, from the case. Run from the repo root:

    uv run python docs/papers/rnaas_os0014/build_receipts.py

The case holds parquet; the receipts read CSV so that each table's hash is recorded with the check. The Sky Patrol V2.0
light curve is not in the case (it disagrees with it): it was fetched on 2026-11-29 with pyasassn (cone search, 5 arcsec)
and is copied here from the run directory if present, otherwise the committed copy is kept.
"""
import json
import shutil
from pathlib import Path

import pandas as pd

C = Path("cases/OS-0014")
D = Path("docs/papers/rnaas_os0014/data")
D.mkdir(parents=True, exist_ok=True)
for name in ("asassn", "neowise_exp", "neowise", "skymapper", "atlas"):
    pd.read_parquet(C / "data" / f"{name}.parquet").to_csv(D / f"{name}.csv", index=False)
shutil.copy(C / "predictions/dr4/epoch_photometry_6733428488637673984.csv", D / "gaia_dr4_epoch_photometry.csv")
for name in ("gaia_bookkeeping.csv", "dasch_dr7_lightcurve.csv", "dasch_1924_comparison.csv", "dasch_constraints.json"):
    shutil.copy(C / "data/external" / name, D / name)
shutil.copy(C / "data/external/asassnV_B_AP59688822.csv", D / "asassn_photometry_database.csv")
shutil.copy(C / "reviews/gaia-2026-11-28/target_dr3_row.csv", D / "gaia_dr3_full_row.csv")
field = pd.read_csv(C / "data/external/smss_B_20170525_field.csv")
field.to_csv(D / "skymapper_field_20170525.csv", index=False)
comp = []
for f in sorted((C / "data/external/asassn_comparison_stars").glob("*.csv")):
    comp.append(pd.read_csv(f).assign(star=f.stem))
pd.concat(comp).to_csv(D / "asassn_comparison_stars.csv", index=False)
ctx = json.loads((C / "data/context.json").read_text())
pd.DataFrame([ctx["gaia"]]).to_csv(D / "gaia_dr3_source.csv", index=False)
v2 = Path.home() / "oddsky-runs/h0024/asassn/6733428488637673984.parquet"
if v2.exists():
    pd.read_parquet(v2).to_csv(D / "asassn_skypatrol_v2.csv", index=False)
print(sorted(p.name for p in D.iterdir()))
