"""H-0021 step 1: Gaia DR3 stars with G < 15 in random sky pixels, with their DR2 match.

The three-table join takes minutes per pixel on the mirror; two range queries and a local merge take seconds.
One parquet per pixel under work/pixels/, so the fetch resumes. A pixel that failed is listed, never read as empty.

    uv run python hunts/H-0021/scripts/01_fetch.py --n 600

Write progress to a log, not through a pipe: `... > work/fetch.log 2>&1`.
"""

from __future__ import annotations

import argparse
import io
import sys
import time
from pathlib import Path

import httpx
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "work" / "pixels"
TAP = "https://gaia.ari.uni-heidelberg.de/tap/sync"
SEED, LEVEL, GLIM, BMIN = 21, 5, 15.0, 20.0
SHIFT = 2 ** (59 - 2 * LEVEL)  # source_id = healpix_nested(level 12) * 2^35 + ...; level 5 is 2^49 per pixel
UA = "oddsky/0.3 (+https://github.com/AlanShortz/oddsky; open-source astronomy)"

D3 = ("source_id, ra, dec, l, b, parallax, parallax_over_error, pmra, pmdec, ruwe, phot_g_mean_mag, phot_g_mean_flux, "
      "phot_g_mean_flux_error, phot_g_n_obs, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, phot_bp_rp_excess_factor, "
      "phot_bp_n_obs, phot_rp_n_obs, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source, matched_transits, "
      "visibility_periods_used, phot_variable_flag, ecl_lat")
D2 = ("source_id, phot_g_mean_mag, phot_g_mean_flux, phot_g_mean_flux_error, phot_g_n_obs, bp_rp, "
      "phot_bp_rp_excess_factor, duplicated_source, matched_observations, phot_variable_flag, visibility_periods_used")
INT_COLS = ("source_id", "dr2_source_id", "dr3_source_id")


MIRROR = "ari"
AIP = "https://gaia.aip.de/tap/sync"


def tap_aip(query: str, timeout: float) -> pd.DataFrame:
    """The Potsdam mirror answers in VOTable only. Ids arrive as int64 there, so nothing passes through a float."""
    from astropy.io.votable import parse_single_table

    r = httpx.post(AIP, data=dict(REQUEST="doQuery", LANG="ADQL", QUERY=query), timeout=timeout, headers={"User-Agent": UA})
    if r.status_code != 200 or b"<VOTABLE" not in r.content[:400]:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]!r}")
    t = parse_single_table(io.BytesIO(r.content)).to_table()
    d = pd.DataFrame({c: (np.ma.filled(t[c].astype(float), np.nan) if t[c].dtype.kind == "f" else
                          [x.decode() if isinstance(x, bytes) else x for x in np.ma.filled(t[c])] if t[c].dtype.kind in "SUO"
                          else np.ma.filled(t[c])) for c in t.colnames})
    d = d.rename(columns={"datalinkID": "source_id"})  # this mirror names the id column after its DataLink service
    for c in INT_COLS:
        if c in d:
            d[c] = d[c].astype("Int64")
    return d


def tap(query: str, timeout: float = 240, retries: int = 4) -> pd.DataFrame:
    last = None
    for k in range(retries):
        try:
            if MIRROR == "aip":
                return tap_aip(query, timeout)
            r = httpx.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query), timeout=timeout,
                           headers={"User-Agent": UA})
            body = r.text
            if r.status_code != 200 or "csv" not in r.headers.get("content-type", "") or body.lstrip().startswith("<"):
                raise RuntimeError(f"HTTP {r.status_code} {r.headers.get('content-type')}: {body[:200]!r}")
            # ids are 19 digits: never let them pass through float64
            return pd.read_csv(io.StringIO(body), dtype={c: "Int64" for c in INT_COLS})
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(5 * 2 ** k)
    raise RuntimeError(f"mirror unavailable: {last}")


def fetch_pixel(p: int) -> pd.DataFrame | None:
    """None for a pixel within 20 degrees of the Galactic plane (amendment 1 of the preregistration)."""
    lo, hi = p * SHIFT, (p + 1) * SHIFT - 1
    first = tap(f"SELECT TOP 1 b FROM gaiadr3.gaia_source WHERE source_id BETWEEN {lo} AND {hi}", timeout=60)
    if len(first) and abs(float(first.b.iloc[0])) <= BMIN:
        return None
    a = tap(f"SELECT {D3} FROM gaiadr3.gaia_source WHERE source_id BETWEEN {lo} AND {hi} AND phot_g_mean_mag < {GLIM}")
    n = tap("SELECT n.dr2_source_id, n.dr3_source_id, n.angular_distance, n.magnitude_difference "
            "FROM gaiaedr3.gaia_source AS s JOIN gaiaedr3.dr2_neighbourhood AS n ON n.dr3_source_id = s.source_id "
            f"WHERE s.source_id BETWEEN {lo} AND {hi} AND s.phot_g_mean_mag < {GLIM}")
    # DR2 ids of a pixel's stars lie in the same range except at its edge (a star that moved across); +2.5 mag of margin
    # so that every DR2 mate of a G < 15 star is present whatever it did between the releases
    b = tap(f"SELECT {D2} FROM gaiadr2.gaia_source WHERE source_id BETWEEN {lo} AND {hi} AND phot_g_mean_mag < {GLIM + 2.5}")
    b = b.rename(columns={c: f"dr2_{c}" for c in b.columns})
    n["n_dr2_mates"] = n.groupby("dr3_source_id")["dr2_source_id"].transform("size")
    n["n_dr3_mates"] = n.groupby("dr2_source_id")["dr3_source_id"].transform("size")
    m = a.merge(n, left_on="source_id", right_on="dr3_source_id", how="left").merge(b, on="dr2_source_id", how="left")
    m["pixel"] = p
    return m


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--worker", type=int, default=0, help="this process takes every --of'th pixel of the first --span")
    ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--mirror", choices=("ari", "aip"), default="ari")
    ap.add_argument("--reverse", action="store_true", help="walk the span from its end (a second mirror meeting the first)")
    ap.add_argument("--span", type=int, default=0, help="only the first SPAN pixels of the random order (0: until --n)")
    args = ap.parse_args()
    global MIRROR
    MIRROR = args.mirror
    OUT.mkdir(parents=True, exist_ok=True)
    # the first 600 of the preregistered draw fix the order; the draw continues past them only because amendment 1
    # drops about a third of the sky
    order = np.random.default_rng(SEED).choice(12 * 4 ** LEVEL, size=12 * 4 ** LEVEL, replace=False)
    tag = f"{args.mirror}{'r' if args.reverse else ''}{args.worker}"
    skip_file = HERE / "work" / f"pixels_low_latitude_{tag}.txt"
    skipped = set(map(int, skip_file.read_text().split())) if skip_file.exists() else set()
    failed, done = [], 0
    walk = list(enumerate(order))
    if args.reverse:
        walk = walk[: args.span][::-1]
    for i, p in walk:
        if (args.span and i >= args.span) or (not args.span and done >= args.n):
            break
        if i % args.of != args.worker:
            continue
        f = OUT / f"{int(p):05d}.parquet"
        if int(p) in skipped:
            continue
        if f.exists():
            done += 1
            continue
        t = time.time()
        try:
            d = fetch_pixel(int(p))
        except RuntimeError as e:
            failed.append(int(p))
            print(f"[{i}] pixel {p}: FAILED {e}", flush=True)
            continue
        if d is None:
            skipped.add(int(p))
            skip_file.write_text("\n".join(map(str, sorted(skipped))) + "\n")
            continue
        done += 1
        d["mirror"] = args.mirror
        d.to_parquet(f, index=False)
        print(f"[{i}] pixel {p}: {len(d)} rows, {d.dr2_phot_g_mean_mag.notna().sum()} with DR2, {time.time() - t:.0f}s", flush=True)
        time.sleep(0.5)
    (HERE / "work" / f"fetch_failed_{tag}.txt").write_text("\n".join(map(str, failed)) + ("\n" if failed else ""))
    print(f"done; {len(failed)} pixels failed (listed in work/fetch_failed.txt, not treated as empty)")
    return 1 if len(failed) > 0.02 * max(done, 1) else 0


if __name__ == "__main__":
    sys.exit(main())
