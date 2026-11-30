"""Was the star really absent? Every NEOWISE detection within 5 arcsec of a candidate, whatever source it was tied to.

    uv run python hunts/H-0025/scripts/08_position_test.py   ->  work/position_test.csv   (resumable)

The search reads only detections that NEOWISE associated with the star's AllWISE source within 2 arcsec. A dark epoch
in which IRSA holds a detection at the position, at SNR >= 3 and within 0.75 mag of the star's baseline in W1 or W2
but tied to another source or to none, is a failure of the association, not of the star: `reassociated` (amendment
A4). A query that fails is `unavailable`.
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
COLS = "ra,dec,mjd,w1mpro,w2mpro,w1snr,w2snr,cc_flags,ph_qual,qual_frame,nb,allwise_cntr,r_allwise,n_allwise"
HALF = 25.0   # days around the epoch (a pixel's epoch can span a few days; visits are ~180 days apart)


def fetch(ra, dec):
    params = dict(catalog="neowiser_p1bs_psd", spatial="cone", radius=5.0, radunits="arcsec", objstr=f"{ra} {dec}",
                  outfmt=1, selcols=COLS)
    r = request("GET", GATOR, params=params, timeout=300)
    if '[struct stat="ERROR"' in r.text:
        raise RuntimeError(r.text.strip().splitlines()[-1][:200])
    return aascii.read(r.text.splitlines(), format="ipac").to_pandas()


def main():
    c = pd.read_csv(os.path.join(WORK, "candidates.csv"))
    path = os.path.join(WORK, "position_test.csv")
    done = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["cntr", "status"])
    rows = [r for r in done.to_dict("records") if r["status"] == "ok"]
    have = {int(r["cntr"]) for r in rows}
    for i, r in c.iterrows():
        if int(r.cntr) in have:
            continue
        row = {"cntr": int(r.cntr), "channel": r.channel, "status": "unavailable"}
        try:
            d = fetch(float(r.ra), float(r.dec))
            w = d[(d.mjd >= r.t_first - HALF) & (d.mjd <= r.t_last + HALF)]
            sep = np.hypot((w.ra - r.ra) * np.cos(np.radians(r.dec)), w.dec - r.dec) * 3600 if len(w) else np.array([])
            seen = (((w.w1snr >= 3) & (w.w1mpro < r.base1 + 0.75)) | ((w.w2snr >= 3) & (w.w2mpro < r.base2 + 0.75))) if len(w) else []
            own = (w.allwise_cntr == r.cntr) & (w.r_allwise < 2.0) if len(w) else []
            row.update(status="ok", n_all=int(len(d)), n_window=int(len(w)), n_window_own=int(np.sum(own)),
                       n_seen=int(np.sum(seen)), n_seen_other=int(np.sum(np.asarray(seen) & ~np.asarray(own))) if len(w) else 0,
                       min_w1=float(w.w1mpro.min()) if len(w) else np.nan, med_sep=float(np.median(sep)) if len(w) else np.nan,
                       med_r_allwise=float(w.r_allwise.median()) if len(w) else np.nan,
                       n_other_cntr=int((w.allwise_cntr != r.cntr).sum()) if len(w) else 0)
            row["reassociated"] = bool(row["n_seen"] >= 3)
        except Exception as e:  # noqa: BLE001
            row["note"] = f"{type(e).__name__}: {str(e)[:100]}"
        rows.append(row)
        print(i + 1, len(c), {k: v for k, v in row.items() if k != "cntr"}, flush=True)
        if i % 10 == 0:
            pd.DataFrame(rows).to_csv(path, index=False)
        time.sleep(0.3)
    out = pd.DataFrame(rows)
    out.to_csv(path, index=False)
    print(out.groupby(["channel", "status"]).reassociated.value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
