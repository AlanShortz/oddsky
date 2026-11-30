"""Inventory of the GHOSTS fields: what was observed, for how long, where, and which fields overlap a deeper one.

    uv run python -I hunts/H-0027/scripts/02_ghosts_inventory.py

Reads ~/oddsky-runs/h0027/ghosts (01_fetch.py ghosts). Writes work/ghosts_fields.csv (one row per field) and
work/ghosts_overlaps.csv (pairs of fields of one galaxy whose star catalogues share sky, with the exposure ratio).
No completeness is computed here: this is the list the preregistration chooses from.
"""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.spatial import cKDTree

RUN = pathlib.Path.home() / "oddsky-runs/h0027/ghosts"
HERE = pathlib.Path(__file__).resolve().parents[1]


def main() -> None:
    rows, cats = [], {}
    for f in sorted(RUN.glob("*_stars.fits.gz")):
        key = f.name.replace("_stars.fits.gz", "")
        with fits.open(f) as h:
            p = h[0].header
            ext = [x.name for x in h[1:]]
            t = h["SPARSE"].data if "SPARSE" in ext else h[1].data
            ra, dec = np.asarray(t["RA"], float), np.asarray(t["DEC"], float)
            with fits.open(RUN / f"{key}_artificial.fits.gz") as a:
                ap = a[0].header
                aext = [x.name for x in a[1:]]
                shape = a[aext[-1]].data.shape if a[aext[-1]].data is not None else None
                sky = np.asarray(a["SKY"].data["SkyBins"], float) if "SKY" in aext else np.array([np.nan])
            rows.append({"field": key, "galaxy": p.get("GALAXY"), "camera": p.get("CAMERA"), "proposal": p.get("PROPOSID"), "target": p.get("TARGNAME"),
                         "date": p.get("OBSDATE"), "filter1": p.get("FILTER1"), "filter2": p.get("FILTER2"), "exptime1": p.get("EXPTIME1"), "exptime2": p.get("EXPTIME2"),
                         "snrlim": p.get("SNRLIM"), "zp1": p.get("ZP1"), "zp2": p.get("ZP2"), "n_sparse": len(ra), "ra": float(np.median(ra)), "dec": float(np.median(dec)),
                         "catalogue_ext": "/".join(ext), "ast_ext": "/".join(aext), "ast_shape": str(shape), "n_ast": ap.get("STARS_S"),
                         "sky_min": float(np.nanmin(sky)), "sky_max": float(np.nanmax(sky))})
            cats[key] = (ra, dec, p.get("GALAXY"))
    inv = pd.DataFrame(rows)
    inv.to_csv(HERE / "work/ghosts_fields.csv", index=False)
    pairs = []
    keys = list(cats)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if cats[a][2] != cats[b][2]:
                continue
            ra_a, dec_a, _ = cats[a]
            ra_b, dec_b, _ = cats[b]
            c = np.cos(np.radians(np.median(dec_a)))
            if abs(np.median(ra_a) - np.median(ra_b)) * c > 0.12 or abs(np.median(dec_a) - np.median(dec_b)) > 0.12:
                continue
            ta = cKDTree(np.c_[ra_a * c, dec_a] * 3600)
            d, _ = ta.query(np.c_[ra_b * c, dec_b] * 3600, distance_upper_bound=3.0)
            n = int(np.isfinite(d).sum())               # stars of b within 3 arcsec of a star of a: shared sky, not matches
            if n >= 200:
                ea, eb = inv.set_index("field").loc[a], inv.set_index("field").loc[b]
                pairs.append({"a": a, "b": b, "n_b_near_a": n, "n_a": len(ra_a), "n_b": len(ra_b), "filters_a": f"{ea.filter1}/{ea.filter2}", "filters_b": f"{eb.filter1}/{eb.filter2}",
                              "exp2_a": ea.exptime2, "exp2_b": eb.exptime2, "exp1_a": ea.exptime1, "exp1_b": eb.exptime1})
    pd.DataFrame(pairs).to_csv(HERE / "work/ghosts_overlaps.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 30)
    print(inv[["field", "camera", "proposal", "target", "filter1", "filter2", "exptime1", "exptime2", "n_sparse", "ast_ext", "ast_shape", "n_ast", "sky_min", "sky_max"]].to_string())
    print(pd.DataFrame(pairs).to_string())


if __name__ == "__main__":
    main()
