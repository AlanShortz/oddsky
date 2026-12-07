"""H-0029 step 4: gather the audit pass's outputs into three tables, each joined with the match and VSX columns.

    python hunts/H-0029/scripts/04_collect.py AUDIT_DIR MATCHES_PARQUET OUT_DIR

Writes OUT_DIR/verdicts.parquet (one row per judged VSX entry), trials.parquet (planted wrong periods) and
nullfake.parquet (noise judged against VSX periods).
"""

import sys
from pathlib import Path

import pandas as pd

audit, matches, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
mp = Path(matches)
m = pd.concat([pd.read_parquet(f) for f in sorted(mp.glob("region=*.parquet"))], ignore_index=True) if mp.is_dir() \
    else pd.read_parquet(mp)
# crowded (amendment A3): another DR4 source within 5 arcsec, less than 4 mag fainter than the match
m["n_neigh"] = m["neigh_ids"].map(len).astype("int16")
m = m.drop(columns=["neigh_ids", "Period", "Period_text", "amp", "region"])
for name in ("verdicts", "trials", "nullfake"):
    files = sorted((audit / name).glob("*.parquet"))
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True) if files else pd.DataFrame()
    if name != "nullfake" and len(df):
        df = df.merge(m.drop(columns=["source_id"]), on="OID", how="left")
    df.to_parquet(out / f"{name}.parquet", index=False)
    print(f"{name}: {len(df):,} rows from {len(files)} files")
