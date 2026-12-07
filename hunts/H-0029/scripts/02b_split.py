"""H-0029 step 2b: one match file per region, so that each audit task reads only its own.

    python hunts/H-0029/scripts/02b_split.py MATCHES_PARQUET OUT_DIR
"""

import sys
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq

tb = pq.read_table(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
region = tb.column("region").cast("string")
for r in pc.unique(region).to_pylist():
    pq.write_table(tb.filter(pc.equal(region, r)), out / f"region={r}.parquet")
print(f"{tb.num_rows} rows -> {len(pc.unique(region))} files")
