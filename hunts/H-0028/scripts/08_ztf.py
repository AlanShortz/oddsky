"""H-0028 step 8: is the event there in ZTF? (prediction document, section 7; ZTF public data release via the SNAD
mirror, db.ztf.snad.space, which serves good detections only.)

    python hunts/H-0028/scripts/08_ztf.py CANDIDATES.csv OUT.csv [--limit N]
    python hunts/H-0028/scripts/08_ztf.py --one RA DEC T_FIRST T_LAST T_QUIET_BEFORE T_QUIET_AFTER     (times in MJD)

CANDIDATES.csv needs source_id, ra, dec and, in Gaia days (BJD − 2455197.5), t_first_deep, t_last_deep,
t_quiet_before, t_quiet_after. One request per star: every ZTF object within 60 arcsec. The star is the object
within 1.5 arcsec, per filter and field. Window: 2 days before the first deep transit (or absence) to 2 days after
the last. Baseline and scatter: the star's points more than 30 days outside the bracketing quiet transits.

  faint   a point at least max(0.75 mag, 5 scatter) below baseline
  normal  a point within max(0.3 mag, 3 scatter) of baseline
  missing a night in the window on which the star has no point although at least 3 neighbours of similar brightness
          (within 1 mag of its baseline, same filter and field, at least 20 points) exist and at least two thirds of
          them were measured. The mirror has no upper limits, so this stands in for "a limit at least 0.75 mag below
          baseline", and only for stars with a ZTF baseline of 19.5 or brighter, a magnitude above the survey's limit,
          that ZTF detects on at least 80% of at least 30 such nights away from the event (amendment A9: without
          that, a star ZTF often misses was "confirmed" by nights on which it was simply missed again).

  confirmed  faint + missing at least 3, on at least 2 nights, and at least 80% of the window's points and missing nights
  refuted    at least 5 window points on at least 3 nights, at least 80% normal (the blend condition of section 7 is
             applied afterwards from the Gaia neighbours)
  untested   anything else; `unavailable` if the request failed; `no_coverage` if the window is before ZTF or the star
             has no ZTF object.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import httpx
import numpy as np
import pandas as pd

SNAD = "https://db.ztf.snad.space/api/v3/data/latest/circle/full/json"
GAIA_T0 = 55197.0
ZTF_START = 58194.0


def fetch(ra: float, dec: float, radius: float = 60.0) -> pd.DataFrame:
    r = httpx.get(SNAD, params={"ra": ra, "dec": dec, "radius_arcsec": radius}, timeout=120,
                  headers={"User-Agent": "astro-research-script"})
    r.raise_for_status()
    rows = []
    for oid, o in r.json().items():
        m = o["meta"]
        sep = 3600 * np.hypot((m["coord"]["ra"] - ra) * np.cos(np.radians(dec)), m["coord"]["dec"] - dec)
        for x in o["lc"]:
            rows.append((x["mjd"], x["mag"], x["magerr"], m["filter"], f"{m['fieldid']}:{m['rcid']}", oid, sep))
    return pd.DataFrame(rows, columns=["mjd", "mag", "err", "band", "field", "oid", "sep"])


def grade(lc: pd.DataFrame, t_first: float, t_last: float, t_qb: float, t_qa: float) -> dict:
    out = dict(verdict="untested", n_window=0, n_faint=0, n_normal=0, n_missing=0, n_nights=0, baseline=np.nan, band="",
               deepest=np.nan, n_baseline=0)
    if t_last + 2 < ZTF_START:
        return {**out, "verdict": "no_coverage"}
    star = lc[lc.sep <= 1.5]
    if star.empty:
        return {**out, "verdict": "no_coverage"}
    lo, hi = t_first - 2, t_last + 2
    qb = t_qb if np.isfinite(t_qb) else lo
    qa = t_qa if np.isfinite(t_qa) else hi
    best = None
    for (band, field), s in star.groupby(["band", "field"]):
        base = s[(s.mjd < qb - 30) | (s.mjd > qa + 30)]
        if len(base) < 10:
            continue
        b0 = float(base.mag.median())
        sc = float(1.4826 * np.median(np.abs(base.mag - b0)))
        win = s[(s.mjd >= lo) & (s.mjd <= hi)]
        faint = win.mag - b0 >= max(0.75, 5 * sc)
        normal = np.abs(win.mag - b0) <= max(0.3, 3 * sc)
        missing = []
        rate, n_good = np.nan, 0
        if b0 <= 19.5:
            nb = lc[(lc.sep > 3) & (lc.band == band) & (lc.field == field)]
            keep = [o for o, x in nb.groupby("oid") if len(x) >= 20 and abs(x.mag.median() - b0) <= 1.0]
            nb = nb[nb.oid.isin(keep)]
            if len(keep) >= 3:
                per_night = nb.groupby(np.floor(nb.mjd + 0.5).astype(int)).oid.nunique()
                good = set(per_night[per_night >= (2 / 3) * len(keep)].index)      # nights the neighbours were measured
                star_nights = set(np.floor(s.mjd + 0.5).astype(int))
                outside = {n for n in good if n < qb - 30 or n > qa + 30}
                n_good = len(outside)
                rate = len(outside & star_nights) / n_good if n_good else np.nan
                # amendment A9 (after the critic): a missing night is evidence only for a star that ZTF normally
                # detects: on at least 80% of at least 30 such nights away from the event
                if n_good >= 30 and rate >= 0.8:
                    have = set(np.floor(win.mjd + 0.5).astype(int))
                    missing = sorted(int(n) for n in good if lo <= n <= hi and n not in have)
        nights = set(np.floor(win.mjd[faint] + 0.5).astype(int)) | set(missing)
        n_all = len(win) + len(missing)
        res = dict(n_window=int(len(win)), n_faint=int(faint.sum()), n_normal=int(normal.sum()), n_missing=len(missing),
                   n_nights=len(nights), baseline=b0, band=f"{band}:{field}", n_baseline=int(len(base)),
                   detect_rate=float(rate) if np.isfinite(rate) else np.nan, n_good_nights=int(n_good),
                   deepest=float((win.mag - b0).max()) if len(win) else np.nan)
        n_f = res["n_faint"] + res["n_missing"]
        if n_f >= 3 and len(nights) >= 2 and n_f >= 0.8 * n_all:
            res["verdict"] = "confirmed"
        elif (len(win) >= 5 and len(set(np.floor(win.mjd + 0.5).astype(int))) >= 3 and res["n_normal"] >= 0.8 * len(win)
              and not missing):
            res["verdict"] = "refuted"
        else:
            res["verdict"] = "untested"
        rank = {"confirmed": 2, "refuted": 1, "untested": 0}[res["verdict"]]
        if best is None or (rank, n_all) > best[0]:
            best = ((rank, n_all), res)
        if best[1]["verdict"] == "confirmed" and res["verdict"] == "refuted" or best[1]["verdict"] == "refuted" and res["verdict"] == "confirmed":
            best[1]["conflict"] = True
    return {**out, **best[1]} if best else out


def one(ra, dec, t_first, t_last, t_qb, t_qa) -> dict:
    if dec < -31:
        return dict(verdict="no_coverage")
    for attempt in range(3):
        try:
            return grade(fetch(ra, dec), t_first, t_last, t_qb, t_qa)
        except Exception as err:  # noqa: BLE001  a failed request is never a negative
            last = f"{type(err).__name__}: {str(err)[:80]}"
            time.sleep(5 * (attempt + 1))
    return dict(verdict="unavailable", error=last)


def main() -> None:
    if sys.argv[1] == "--one":
        print(one(*[float(x) for x in sys.argv[2:8]]))
        return
    cand = pd.read_csv(sys.argv[1])
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else len(cand)
    out_path = Path(sys.argv[2])
    done = pd.read_csv(out_path) if out_path.exists() else pd.DataFrame(columns=["source_id", "t_first_deep"])
    seen = set(zip(done.source_id, done.t_first_deep.astype(float).round(3), strict=True)) if len(done) else set()
    rows = done.to_dict("records")
    for k, c in enumerate(cand.head(limit).itertuples()):
        if (c.source_id, round(c.t_first_deep, 3)) in seen:
            continue
        res = one(c.ra, c.dec, c.t_first_deep + GAIA_T0, c.t_last_deep + GAIA_T0,
                  c.t_quiet_before + GAIA_T0 if np.isfinite(c.t_quiet_before) else np.nan,
                  c.t_quiet_after + GAIA_T0 if np.isfinite(c.t_quiet_after) else np.nan)
        rows.append(dict(source_id=c.source_id, t_first_deep=c.t_first_deep, **res))
        if k % 25 == 0:
            pd.DataFrame(rows).to_csv(out_path, index=False)
            print(k, c.source_id, res.get("verdict"), flush=True)
        time.sleep(0.3)
    pd.DataFrame(rows).to_csv(out_path, index=False)
    print(pd.DataFrame(rows).verdict.value_counts().to_dict())


if __name__ == "__main__":
    main()
