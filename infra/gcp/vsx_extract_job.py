"""Hunt H-0029, pass 1 ("extract"): the Gaia DR4 light curves of every VSX star with a period, one sky region per task.

Reads ESA's bulk GaiaSource and EpochPhotometry files of one region (both tables use the same 1,788 regions, a HEALPix
partition by source_id), fetched one at a time from ESA's CDN, checked against `_MD5SUM.txt`, read and deleted.
Nothing is mirrored and nothing is judged here: this pass only finds and copies, so that the analysis
(`oddsky.sky.vsx_audit`, hunts/H-0029/PREREGISTRATION.md) can be rerun without reading 7.6 TB again.

  1. GaiaSource: every source's position is carried back to J2000 with its proper motion, and every DR4 source within
     5 arcsec of a VSX position is written as a pair (the choice of the match is made later, by the rules).
  2. A null sample: 1 source in 10,000 (by a hash of source_id) with G < 19 that DR4 flags NON_VARIABLE and that has no
     VSX entry within 5 arcsec. Their light curves calibrate the false-period rate.
  3. EpochPhotometry: every transit of the paired sources and of the null sample.

Outputs under <out>/:
  pairs/region=R.parquet        VSX OID, DR4 source_id, separation and the DR4 columns the rules use
  nulls/region=R.parquet        the null sample's DR4 columns
  lightcurves/region=R.parquet  every transit of those sources
  reports/region=R.json         counts, bytes, seconds, retries

    python vsx_extract_job.py --region 92113 --out /tmp/x --manifests /path --vsx /path/vsx_targets.parquet
"""

import argparse
import hashlib
import json
import os
import random
import shutil
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from scipy.spatial import cKDTree

CDN = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
AGENT = "oddsky-h0029/1 (research; https://oddsky.ai)"
SRC_COLS = ["source_id", "ref_epoch", "ra", "dec", "pmra", "pmdec", "parallax", "phot_g_mean_mag", "bp_rp", "ruwe",
            "ipd_frac_multi_peak", "phot_g_n_obs", "phot_variable_flag", "phot_variable_score",
            "phot_variable_best_class"]
EP_COLS = ["source_id", "transit_id", "g_obs_time", "g_flux", "g_flux_error", "bp_obs_time", "bp_flux", "bp_flux_error",
           "rp_obs_time", "rp_flux", "rp_flux_error", "g_n_obs", "transit_acq_flags", "transit_proc_flags"]
RADIUS_ARCSEC = 5.0
NULL_EVERY = 10_000
NULL_GMAX = 19.0
STATS = {"http_429": 0, "http_retries": 0, "md5_failures": 0, "bytes": 0, "s_download": 0.0}


def manifest(mdir: Path, table: str, region: str) -> list[tuple[str, int, str]]:
    md5 = {}
    for line in (mdir / f"{table}_MD5SUM.txt").read_text().splitlines():
        h, p = line.split(None, 1)
        if f"/region={region}/" in p:
            md5[p.strip()] = h
    out = []
    for line in (mdir / f"{table}_data_file_sizes.txt").read_text().splitlines():
        p, size = line.split("\t")
        if f"/region={region}/" in p:
            out.append((p, int(size), md5[p]))
    return sorted(out)


def fetch(base: str, rel: str, size: int, md5: str, tmp: Path, pace: float) -> Path:
    dest = tmp / rel.replace("/", "_").lstrip("._")
    url = base + rel.lstrip("./").replace("=", "%3D")
    t0 = time.time()
    for attempt in range(12):
        try:
            have = dest.stat().st_size if dest.exists() else 0
            if have > size:
                dest.unlink()
                have = 0
            if have < size:
                req = urllib.request.Request(url, headers={"User-Agent": AGENT, **({"Range": f"bytes={have}-"} if have else {})})
                with urllib.request.urlopen(req, timeout=120) as r, dest.open("ab" if have and r.status == 206 else "wb") as f:
                    shutil.copyfileobj(r, f, 4 << 20)
            h = hashlib.md5()
            with dest.open("rb") as f:
                for block in iter(lambda: f.read(4 << 20), b""):
                    h.update(block)
            if dest.stat().st_size == size and h.hexdigest() == md5:
                STATS["bytes"] += size
                STATS["s_download"] += time.time() - t0
                time.sleep(pace)
                return dest
            STATS["md5_failures"] += 1
            dest.unlink()
            raise OSError(f"size or MD5 mismatch for {rel}")
        except (urllib.error.URLError, OSError, TimeoutError) as err:
            code = getattr(err, "code", None)
            STATS["http_retries"] += 1
            wait = min(900, 20 * 2**attempt) * (0.5 + random.random())
            if code == 429:
                STATS["http_429"] += 1
                retry_after = err.headers.get("Retry-After") if getattr(err, "headers", None) else None
                wait = max(wait, float(retry_after) if retry_after and retry_after.isdigit() else 60)
            print(f"  fetch {rel}: {type(err).__name__} {code or err}; waiting {wait:.0f} s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"could not fetch {rel}")


def stream(base: str, files: list, tmp: Path, pace: float):
    """Yield local paths one file at a time, the next one downloading while the current one is read."""
    with ThreadPoolExecutor(1) as pool:
        nxt = pool.submit(fetch, base, *files[0], tmp, pace)
        for k in range(len(files)):
            path = nxt.result()
            if k + 1 < len(files):
                nxt = pool.submit(fetch, base, *files[k + 1], tmp, pace)
            yield path
            path.unlink(missing_ok=True)


def unit(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    ra, dec = np.radians(ra_deg), np.radians(dec_deg)
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def chord(arcsec: float) -> float:
    return 2 * np.sin(np.radians(arcsec / 3600) / 2)


def null_pick(sid: np.ndarray) -> np.ndarray:
    """1 in NULL_EVERY by a fixed integer hash of source_id (splitmix64), so the choice is reproducible anywhere."""
    z = (sid.astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15))
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z % np.uint64(NULL_EVERY)) == 0


def run(region: str, args) -> None:
    out = Path(args.out)
    for sub in ("pairs", "nulls", "lightcurves", "reports"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    report_path = out / "reports" / f"region={region}.json"
    if report_path.exists():
        print(f"region {region}: done already", flush=True)
        return
    mdir = Path(args.manifests)
    tmp = Path(args.tmp) / f"h0029_{region}"
    tmp.mkdir(parents=True, exist_ok=True)
    t_start = time.time()

    # 1. GaiaSource of the region
    gs_files = manifest(mdir, "GaiaSource", region)
    parts = []
    for path in stream(CDN + "GaiaSource/", gs_files, tmp, args.pace):
        parts.append(pq.read_table(path, columns=SRC_COLS))
    src = pa.concat_tables(parts).to_pandas()
    del parts
    n_sources = len(src)
    dt = src["ref_epoch"].to_numpy(float) - 2000.0
    pmra = np.nan_to_num(src["pmra"].to_numpy(float))
    pmdec = np.nan_to_num(src["pmdec"].to_numpy(float))
    dec0 = src["dec"].to_numpy(float) - pmdec * dt / 3.6e6
    ra0 = src["ra"].to_numpy(float) - pmra * dt / 3.6e6 / np.maximum(np.cos(np.radians(src["dec"].to_numpy(float))), 1e-6)
    xyz = unit(ra0, dec0)
    tree = cKDTree(xyz)

    # VSX positions near this region: a cap around the region's sources, then the pair search
    vsx = pd.read_parquet(args.vsx, columns=["OID", "RAJ2000", "DEJ2000"])
    v_xyz = unit(vsx["RAJ2000"].to_numpy(float), vsx["DEJ2000"].to_numpy(float))
    centre = xyz.mean(axis=0)
    centre /= np.linalg.norm(centre)
    cap = float(np.max(np.linalg.norm(xyz - centre, axis=1))) + chord(RADIUS_ARCSEC)
    near = np.flatnonzero(np.linalg.norm(v_xyz - centre, axis=1) <= cap)
    hits = tree.query_ball_point(v_xyz[near], chord(RADIUS_ARCSEC)) if len(near) else []
    rows_v, rows_s = [], []
    for i, h in zip(near, hits, strict=False):
        for j in h:
            rows_v.append(i)
            rows_s.append(j)
    rows_v, rows_s = np.asarray(rows_v, int), np.asarray(rows_s, int)
    sep = (np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(v_xyz[rows_v] - xyz[rows_s], axis=1) / 2, 0, 1))) * 3600
           if len(rows_v) else np.zeros(0))
    pairs = src.iloc[rows_s].reset_index(drop=True)
    pairs.insert(0, "OID", vsx["OID"].to_numpy()[rows_v])
    pairs.insert(2, "sep_arcsec", sep)
    pairs["region"] = region
    pq.write_table(pa.Table.from_pandas(pairs, preserve_index=False), out / "pairs" / f"region={region}.parquet")

    # 2. the null sample
    paired = np.zeros(n_sources, bool)
    paired[rows_s] = True
    # also exclude a source with a VSX position within 5 arcsec even if the pair went to a neighbour: same thing here
    g = src["phot_g_mean_mag"].to_numpy(float)
    sid = src["source_id"].to_numpy(np.int64)
    pick = null_pick(sid) & (g < NULL_GMAX) & (src["phot_variable_flag"].to_numpy() == "NON_VARIABLE") & ~paired
    nulls = src[pick].reset_index(drop=True)
    nulls["region"] = region
    pq.write_table(pa.Table.from_pandas(nulls, preserve_index=False), out / "nulls" / f"region={region}.parquet")
    want = np.unique(np.concatenate([sid[rows_s], sid[pick]]))
    del src, xyz, tree, vsx, v_xyz

    # 3. EpochPhotometry of the region
    ep_files = manifest(mdir, "EpochPhotometry", region)
    if args.max_files:
        ep_files = ep_files[: args.max_files]
    kept, n_rows = [], 0
    s_gs = time.time() - t_start
    if len(want):
        for k, path in enumerate(stream(CDN + "Photometry/EpochPhotometry/", ep_files, tmp, args.pace)):
            tb = pq.read_table(path, columns=EP_COLS)
            n_rows += tb.num_rows
            ids = tb.column("source_id").to_numpy()
            m = np.isin(ids, want, assume_unique=False)
            if m.any():
                kept.append(tb.filter(pa.array(m)))
            if (k + 1) % 5 == 0 or k + 1 == len(ep_files):
                print(f"  {k + 1}/{len(ep_files)}: {n_rows:,} rows read, {sum(t.num_rows for t in kept):,} kept, "
                      f"{time.time() - t_start:.0f} s", flush=True)
    lc = pa.concat_tables(kept) if kept else pa.table({c: pa.array([], pa.float64()) for c in EP_COLS})
    pq.write_table(lc, out / "lightcurves" / f"region={region}.parquet", compression="zstd")
    shutil.rmtree(tmp, ignore_errors=True)
    rep = dict(region=region, code=args.code_version, n_sources=n_sources, n_vsx_near=int(len(near)),
               n_pairs=int(len(rows_v)), n_vsx_paired=int(len(np.unique(rows_v))), n_nulls=int(pick.sum()),
               n_lc_sources=int(len(want)), n_rows_read=n_rows, n_rows_kept=lc.num_rows,
               gs_files=len(gs_files), ep_files=len(ep_files), s_gaiasource=s_gs, s_total=time.time() - t_start, **STATS)
    report_path.write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--region")
    ap.add_argument("--regions-file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifests", required=True)
    ap.add_argument("--vsx", required=True)
    ap.add_argument("--tmp", default="/tmp")
    ap.add_argument("--pace", type=float, default=0.5)
    ap.add_argument("--max-files", type=int, default=0)
    ap.add_argument("--code-version", default="")
    args = ap.parse_args()
    if args.region:
        regions = [args.region]
    else:
        every = Path(args.regions_file).read_text().split()
        regions = [every[int(os.environ.get("BATCH_TASK_INDEX", "0"))]]
    for region in regions:
        run(region, args)


if __name__ == "__main__":
    main()
