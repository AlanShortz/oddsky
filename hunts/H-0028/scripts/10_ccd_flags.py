"""H-0028 step 10: every column of the bulk epoch photometry for a few named sources, the per-CCD flag lists included
(the search itself reads only twelve columns). One file per source is fetched from ESA's CDN, checked, read, deleted.

    python hunts/H-0028/scripts/10_ccd_flags.py MANIFEST_DIR OUT.parquet REGION:SOURCE_ID [REGION:SOURCE_ID ...]
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("gaia_dark_job", ROOT / "infra/gcp/gaia_dark_job.py")
job = importlib.util.module_from_spec(spec)
spec.loader.exec_module(job)


def main() -> None:
    mdir, out = Path(sys.argv[1]), sys.argv[2]
    tmp = Path.home() / "oddsky-runs/h0028/tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    parts = []
    for item in sys.argv[3:]:
        region, sid = item.split(":")
        sid = int(sid)
        files = job.manifest(mdir, region)
        lo, hi = 0, len(files) - 1          # files are ordered by source_id: bisect on each file's first id
        found = None
        while lo <= hi:
            mid = (lo + hi) // 2
            path = job.fetch(*files[mid], tmp, 1.0)
            ids = pq.read_table(path, columns=["source_id"]).column("source_id")
            first, last = pc.min(ids).as_py(), pc.max(ids).as_py()
            if first <= sid <= last:
                tb = pq.read_table(path, filters=[("source_id", "=", sid)])
                found = tb.to_pandas()
                path.unlink()
                break
            path.unlink()
            lo, hi = (mid + 1, hi) if sid > last else (lo, mid - 1)
        print(item, "rows", 0 if found is None else len(found), flush=True)
        if found is not None:
            parts.append(found)
    pd.concat(parts, ignore_index=True).to_parquet(out, index=False)


if __name__ == "__main__":
    main()
