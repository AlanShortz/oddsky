"""For dark candidates that pass the position test: what did NEOWISE record within 30 arcsec at the dark epoch?

    uv run python hunts/H-0025/scripts/10_dark_neighbourhood.py   ->  work/dark_neighbourhood.csv

A star that is occulted leaves its neighbours in the catalogue. If nothing at all was recorded within 30 arcsec in
the dark epoch while other epochs hold detections of other sources there, the hole is in the data, not in the star.
Columns: detections of other sources (more than 6 arcsec from the star) in the dark window and their median count
per other epoch; detections within 6 arcsec in the window, with their offsets and magnitudes.
"""
import os
import time

import numpy as np
import pandas as pd
from astropy.io import ascii as aascii

from oddsky.data.http import request

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
GATOR = "https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query"
COLS = "ra,dec,mjd,w1mpro,w2mpro,w1snr,w2snr,cc_flags,qual_frame,allwise_cntr,r_allwise"
HALF = 25.0


def main():
    c = pd.read_csv(os.path.join(WORK, "candidates.csv")).merge(
        pd.read_csv(os.path.join(WORK, "position_test.csv"))[["cntr", "n_seen", "status"]], on="cntr")
    c = c[(c.channel == "dark") & (c.status == "ok") & (c.n_seen < 3)]
    rows = []
    for i, r in enumerate(c.itertuples()):
        row = {"cntr": int(r.cntr), "status": "unavailable"}
        try:
            params = dict(catalog="neowiser_p1bs_psd", spatial="cone", radius=30.0, radunits="arcsec",
                          objstr=f"{r.ra} {r.dec}", outfmt=1, selcols=COLS)
            txt = request("GET", GATOR, params=params, timeout=300).text
            if '[struct stat="ERROR"' in txt:
                raise RuntimeError(txt.strip().splitlines()[-1][:200])
            d = aascii.read(txt.splitlines(), format="ipac").to_pandas()
            d["sep"] = np.hypot((d.ra - r.ra) * np.cos(np.radians(r.dec)), d.dec - r.dec) * 3600
            d["ep"] = (d.mjd.sort_values().diff() > 30).cumsum().reindex(d.index)
            win = (d.mjd >= r.t_first - HALF) & (d.mjd <= r.t_last + HALF)
            far, near = d[d.sep > 6], d[d.sep <= 6]
            per_epoch = far[~win].groupby("ep").size()
            nw = near[win]
            row.update(status="ok", n_far_window=int((win & (d.sep > 6)).sum()),
                       n_far_other_median=float(per_epoch.median()) if len(per_epoch) else 0.0,
                       n_near_window=int(len(nw)), near_sep_median=float(nw.sep.median()) if len(nw) else np.nan,
                       near_w1_min=float(nw.w1mpro.min()) if len(nw) else np.nan,
                       near_frames_other_median=float(near[~win].groupby("ep").size().median()) if (~win).any() else 0.0,
                       base1=r.base1)
        except Exception as e:  # noqa: BLE001
            row["note"] = f"{type(e).__name__}: {str(e)[:100]}"
        rows.append(row)
        print(i + 1, len(c), row, flush=True)
        time.sleep(0.3)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(WORK, "dark_neighbourhood.csv"), index=False)


if __name__ == "__main__":
    main()
