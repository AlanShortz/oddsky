"""H-0029 step 3: the audit pass's task list. One task is one shard of one region, about SHARD_SIZE matched entries.

    python hunts/H-0029/scripts/03_tasks.py MATCHES_PARQUET OUT_TXT
"""

import sys

import pandas as pd

SHARD_SIZE = 3000

m = pd.read_parquet(sys.argv[1], columns=["region"])
counts = m["region"].value_counts()
lines = []
for region, n in counts.items():          # the largest regions first
    k = max(1, -(-int(n) // SHARD_SIZE))
    lines += [f"{region}:{s}:{k}" for s in range(k)]
open(sys.argv[2], "w").write("\n".join(lines) + "\n")
print(f"{len(m)} matched entries in {len(counts)} regions -> {len(lines)} tasks")
