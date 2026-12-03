"""H-0028 step 3: Gaia's detection curve p(G), measured on the sample sources of the first pass over the slice and
frozen before the first injection (prediction document, section 6).

For every sample source with at least 5 valid transits and comparison stars: the share of its expected scans in which
it has a row, in 0.25 mag bins of its bright level. Zero fainter than the last bin with at least 1,000 expected scans.

    python hunts/H-0028/scripts/03_detection_curve.py ~/oddsky-runs/h0028/slice_a
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
STEP, MIN_SCANS = 0.25, 1000


def main(root: str) -> None:
    s = pd.concat([pd.read_parquet(p) for p in sorted(glob.glob(f"{root}/sample_stars/*.parquet"))], ignore_index=True)
    s = s[(s.n_expected > 0) & np.isfinite(s.gmag)]
    s["bin"] = np.floor(s.gmag / STEP).astype(int)
    g = s.groupby("bin").agg(sources=("source_id", "size"), expected=("n_expected", "sum"), absent=("n_absent", "sum"),
                             searched=("searched", "mean")).reset_index()
    g = g[g.expected >= MIN_SCANS]
    g["gmag"] = (g.bin + 0.5) * STEP
    g["p"] = 1 - g.absent / g.expected
    out = dict(source=str(root), step_mag=STEP, min_expected_scans=MIN_SCANS, sample_sources=int(len(s)),
               gmag=[round(float(x), 3) for x in g.gmag], p=[round(float(x), 5) for x in g.p],
               expected_scans=[int(x) for x in g.expected], sources=[int(x) for x in g.sources],
               share_searched=[round(float(x), 3) for x in g.searched],
               note="p is zero fainter than the last bin. Biased high near the limit: a source needs 5 transits to be here.")
    (HUNT / "work" / "detection_curve.json").write_text(json.dumps(out, indent=1) + "\n")
    print(g[["gmag", "sources", "expected", "p", "searched"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
