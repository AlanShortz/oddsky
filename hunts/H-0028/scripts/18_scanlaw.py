"""H-0028 step 18: Gaia's scan position angle at every transit, from the commanded scanning law (bulk files), for
check K7 (prediction document, section 4). ESA's DataLink, which serves epoch astrometry, answered HTTP 500 for days,
so the angle is taken from the scanning law instead: the time and field of view of each transit are in its
transit_id, and the scanning law gives each field of view's scan position angle every few seconds.

    python hunts/H-0028/scripts/18_scanlaw.py fetch OUT_DIR     # 9 files, 0.98 GB, MD5-checked, reduced to 4 columns
    python hunts/H-0028/scripts/18_scanlaw.py test OUT_DIR      # the angle of OS-0014's transits, as a sanity check

The reduced table (OUT_DIR/scanlaw.parquet) holds bjd_fov1, scan_angle_fov1, bjd_fov2, scan_angle_fov2.
The angle of a transit is the field of view's scan angle at the scan-law time nearest the transit's G time (in the
same field of view); the across-scan offset of a star from the field centre (at most 0.35 degrees) changes it by
far less than the 15 degrees K7 works with, except within a degree or so of the ecliptic poles, where the scanning
law is dense anyway.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "infra" / "gcp"))

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Auxiliary/CommandedScanLaw/"
COLS = ["bjd_fov1", "scan_angle_fov1", "bjd_fov2", "scan_angle_fov2"]


def fetch(out: Path) -> None:
    import gaia_dark_job as job  # the same paced, resumable, MD5-checked fetcher as the whole-sky run
    import pyarrow.parquet as pq

    job.BASE = BASE
    out.mkdir(parents=True, exist_ok=True)
    md5 = dict(line.split()[::-1] for line in (out / "md5.txt").read_text().splitlines())
    parts = []
    for line in (out / "sizes.txt").read_text().splitlines():
        rel, size = line.split()
        path = job.fetch(rel, int(size), md5[rel], out, 2.0)
        parts.append(pq.read_table(path, columns=COLS).to_pandas())
        path.unlink()
        print(rel, len(parts[-1]), flush=True)
    pd.concat(parts, ignore_index=True).to_parquet(out / "scanlaw.parquet", index=False)


class ScanLaw:
    def __init__(self, path: Path):
        d = pd.read_parquet(path)
        self.t, self.a = {}, {}
        for fov in (1, 2):
            x = d[[f"bjd_fov{fov}", f"scan_angle_fov{fov}"]].dropna().sort_values(f"bjd_fov{fov}")
            self.t[fov], self.a[fov] = x.iloc[:, 0].to_numpy(float), x.iloc[:, 1].to_numpy(float)

    def angle(self, t_gaia_days, fov) -> np.ndarray:
        """Scan position angle (degrees, 0-360) for transits at Gaia time t (BJD - 2455197.5) in field of view fov."""
        t, fov = np.atleast_1d(np.asarray(t_gaia_days, float)), np.atleast_1d(np.asarray(fov, int))
        out = np.full(len(t), np.nan)
        for f in (1, 2):
            m = fov == f
            if m.any():
                tt, aa = self.t[f], self.a[f]
                k = np.clip(np.searchsorted(tt, t[m]), 1, len(tt) - 1)
                near = np.where(np.abs(tt[k] - t[m]) < np.abs(tt[k - 1] - t[m]), k, k - 1)
                ok = np.abs(tt[near] - t[m]) < 60 / 86400        # a scan-law sample within a minute
                out[np.flatnonzero(m)[ok]] = aa[near[ok]]
        return out


def fov_of(transit_id) -> np.ndarray:
    from oddsky.analysis.absence import decode_transit_id

    return decode_transit_id(np.asarray(transit_id, np.int64)).fov.to_numpy(int)


if __name__ == "__main__":
    cmd, d = sys.argv[1], Path(sys.argv[2])
    if cmd == "fetch":
        fetch(d)
    else:
        lc = pd.read_parquet(ROOT / "cases/OS-0014/data/gaia_epoch.parquet")
        g = lc[lc.band == "G"]
        sl = ScanLaw(d / "scanlaw.parquet")
        ang = sl.angle(g.t_mjd - 55197.0, fov_of(g.camera.astype(np.int64)))
        print(pd.DataFrame(dict(t_mjd=g.t_mjd.round(3), fov=fov_of(g.camera.astype(np.int64)), angle=np.round(ang, 1))).to_string(index=False))
