"""H-0028 step 8b: is the event there in ATLAS? Forced photometry (fallingstar-data.com) measures the flux at the
star's position on every image whether or not the star is visible, so a dark star gives a low flux and not a gap.

    python hunts/H-0028/scripts/08b_atlas.py CANDIDATES.csv OUT.csv [--limit N]

CANDIDATES.csv as for 08_ztf.py. Requests cover 300 days before the bracketing quiet transit to 300 days after
(not before MJD 57230). All are queued first, then collected; the raw replies are kept under ~/oddsky-runs/h0028/atlas.
Per filter (c, o), sites pooled; images with chi/N > 10 or a 5-sigma limit brighter than 17 are dropped.

  baseline  median flux of points more than 30 days outside the bracket; needs 10 points and a baseline of at least
            5 times the median flux error (else the star is too faint for ATLAS: `too_faint`)
  faint     flux <= 0.5 x baseline (0.75 mag down) and at least 5 errors below it
  normal    flux within 0.3 mag of baseline
  confirmed at least 3 window points on at least 2 nights, at least 80% of the window's points faint
  refuted   at least 5 window points on at least 3 nights, at least 80% normal
  bracket_seen (reported beside the verdict, as in H-0025 A3): between the two quiet Gaia transits that bracket the
            event, an unbroken run of at least 3 faint points on at least 2 nights
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from oddsky.data import atlas  # noqa: E402

GAIA_T0 = 55197.0
CACHE = Path(os.path.expanduser("~/oddsky-runs/h0028/atlas"))


def env() -> None:
    p = os.path.expanduser("~/.config/oddsky/atlas.env")
    if os.path.exists(p):
        for line in open(p):
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.strip().removeprefix("export ").split("=", 1)
                os.environ.setdefault(k, v.strip("'\""))


def grade(raw: pd.DataFrame, t_first: float, t_last: float, t_qb: float, t_qa: float) -> dict:
    out = dict(verdict="untested", n_window=0, n_faint=0, n_normal=0, n_nights=0, band="", baseline_ujy=np.nan, deepest_ratio=np.nan)
    # a bright star's fit is never good in ATLAS (OS-0014: median chi/N 67), so the cut is relative to the star's own
    raw = raw[np.isfinite(raw.ujy) & (raw.dujy > 0) & (raw.mag5sig > 17)]
    # amendment A10 (after the second critic): a star whose fits are bad everywhere has no ATLAS verdict at all
    # (median chi/N above 100; OS-0014, a real event on a G = 12.4 star, has 67), and a flux more than 5 errors below
    # zero is a bad subtraction, not a faint star
    if len(raw) and float(raw.chi_n.median()) > 100:
        return {**out, "verdict": "bad_data"}
    raw = raw[raw.ujy > -5 * raw.dujy]
    raw = raw[raw.chi_n < max(10.0, 3 * float(raw.chi_n.median()) if len(raw) else 10.0)]
    lo, hi = t_first - 2, t_last + 2
    qb = t_qb if np.isfinite(t_qb) else lo
    qa = t_qa if np.isfinite(t_qa) else hi
    best = None
    for band, s in raw.groupby("F"):
        base = s[(s.mjd < qb - 30) | (s.mjd > qa + 30)]
        if len(base) < 10:
            continue
        b0 = float(base.ujy.median())
        if b0 < 5 * float(base.dujy.median()):
            res = {**out, "verdict": "too_faint", "band": band, "baseline_ujy": b0}
            if best is None:
                best = ((-1, 0), res)
            continue
        win = s[(s.mjd >= lo) & (s.mjd <= hi)]
        faint = (win.ujy <= 0.5 * b0) & (b0 - win.ujy >= 5 * win.dujy)
        normal = (win.ujy >= b0 * 10 ** -0.12) & (win.ujy <= b0 * 10 ** 0.12)
        nights_f = len(set(np.floor(win.mjd[faint]).astype(int)))
        nights = len(set(np.floor(win.mjd).astype(int)))
        # the bracket test of H-0025 A3, reported beside the verdict: the longest unbroken run of faint points between
        # the two quiet Gaia transits that bracket the event
        br = s[(s.mjd > qb) & (s.mjd < qa)].sort_values("mjd")
        fb = ((br.ujy <= 0.5 * b0) & (b0 - br.ujy >= 5 * br.dujy)).to_numpy()
        run = best_run = 0
        nights_run: set = set()
        best_nights = 0
        for is_faint, m in zip(fb, br.mjd, strict=True):
            run, nights_run = (run + 1, nights_run | {int(m)}) if is_faint else (0, set())
            if run > best_run:
                best_run, best_nights = run, len(nights_run)
        res = dict(bracket_run=int(best_run), bracket_seen=bool(best_run >= 3 and best_nights >= 2),
                   n_window=int(len(win)), n_faint=int(faint.sum()), n_normal=int(normal.sum()), n_nights=nights, band=band,
                   baseline_ujy=b0, deepest_ratio=float(win.ujy.min() / b0) if len(win) else np.nan, verdict="untested")
        if res["n_faint"] >= 3 and nights_f >= 2 and res["n_faint"] >= 0.8 * len(win):
            res["verdict"] = "confirmed"
        elif len(win) >= 5 and nights >= 3 and res["n_normal"] >= 0.8 * len(win):
            res["verdict"] = "refuted"
        rank = {"confirmed": 2, "refuted": 1, "untested": 0}[res["verdict"]]
        if best is None or (rank, len(win)) > best[0]:
            best = ((rank, len(win)), res)
    return {**out, **best[1]} if best else out


def main() -> None:
    env()
    cand = pd.read_csv(sys.argv[1])
    if "--limit" in sys.argv:
        cand = cand.head(int(sys.argv[sys.argv.index("--limit") + 1]))
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = [c for c in cand.itertuples() if not (CACHE / f"{c.source_id}_{c.t_first_deep:.3f}.txt").exists()
            and not (c.dec < -50 and c.t_last_deep + GAIA_T0 < 59500)
            and (c.t_quiet_after if np.isfinite(c.t_quiet_after) else c.t_last_deep) + GAIA_T0 + 300 >= 57230]
    if "--grade-only" in sys.argv:      # grade the replies already kept; ask the server for nothing
        todo = []
    print(len(todo), "to ask", flush=True)
    for k in range(0, len(todo), 16):          # in groups, so that an interrupted run keeps what it has
        tasks = {}
        for c in todo[k:k + 16]:
            f = CACHE / f"{c.source_id}_{c.t_first_deep:.3f}.txt"
            t0 = (c.t_quiet_before if np.isfinite(c.t_quiet_before) else c.t_first_deep) + GAIA_T0 - 300
            t1 = (c.t_quiet_after if np.isfinite(c.t_quiet_after) else c.t_last_deep) + GAIA_T0 + 300
            try:
                tasks[f] = atlas.submit(float(c.ra), float(c.dec), mjd_min=max(57230.0, t0), mjd_max=t1)
            except Exception as err:  # noqa: BLE001
                print("  submit failed", c.source_id, str(err)[:100], flush=True)
            time.sleep(0.5)
        for f, url in tasks.items():
            try:
                f.write_text(atlas.download(atlas.wait(url, poll_s=10, max_wait_s=3600)))
            except Exception as err:  # noqa: BLE001
                print("  failed", f.name, str(err)[:100], flush=True)
        print("  collected", k + len(tasks), flush=True)
    rows = []
    for c in cand.itertuples():
        f = CACHE / f"{c.source_id}_{c.t_first_deep:.3f}.txt"
        if not f.exists():
            rows.append(dict(source_id=c.source_id, t_first_deep=c.t_first_deep, verdict="unavailable"))
            continue
        res = grade(atlas.parse(f.read_text()), c.t_first_deep + GAIA_T0, c.t_last_deep + GAIA_T0,
                    c.t_quiet_before + GAIA_T0 if np.isfinite(c.t_quiet_before) else np.nan,
                    c.t_quiet_after + GAIA_T0 if np.isfinite(c.t_quiet_after) else np.nan)
        rows.append(dict(source_id=c.source_id, t_first_deep=c.t_first_deep, **res))
    out = pd.DataFrame(rows)
    out.to_csv(sys.argv[2], index=False)
    print(out.verdict.value_counts().to_dict())


if __name__ == "__main__":
    main()
