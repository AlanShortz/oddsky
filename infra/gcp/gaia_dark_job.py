"""Sky pass "dark" (hunt H-0028): stars that went dark in Gaia DR4's per-transit photometry, one sky region per task.

A region is one directory of ESA's bulk epoch photometry (a HEALPix cell of level 2 to 6, 0.6 to 17 GB of Parquet).
Its files are fetched one at a time from ESA's CDN (paced, resumable, backing off on HTTP 429), checked against
`_MD5SUM.txt`, read, and deleted. Nothing is mirrored. The rules are `oddsky.sky.gaia_dark` (the prediction document,
hunts/H-0028/PREREGISTRATION.md). Outputs per region under <out>/:

  blocks/region=R.parquet       one row per block of every searched star with a deep transit: features, tier, K1-K4
  lightcurves/region=R.parquet  every row of the stars that have a tier M, X or S block, or a block with 2 deep transits
  sample/region=R.parquet       every row of the 1-in-400 sample of searched stars (for injection)
  sample_stars/region=R.parquet one row per sample source (searched or not, at least 5 valid transits): bright level,
                                visits, comparison stars, expected scans, absences (the detection curve comes from these)
  trials/region=R.parquet       injected events and whether each was recovered (only with --detection-curve or
                                --inject-model plant)
  sample_scans/region=R.parquet the expected scans of the sample stars, and whether the star has a row in each
  cand_scans/region=R.parquet   the expected scans of every star with a candidate, and whether it has a row in each
  errors/region=R.parquet       Gaia's flux error against flux, per chunk (the injection's noise model)
  census/region=R.parquet       searched stars per 0.5 mag of bright level and per number of visits
  reports/region=R.json         counts, bytes, seconds, retries

With --salt-file, planted events (section 5.3) are written into the rows before the search; which stars were planted
goes to --sealed-out only, never to <out>.

    python gaia_dark_job.py --region 2220 --out /tmp/dark --manifests /path/to/manifests --max-files 1
"""

import argparse
import hashlib
import json
import os
import random
import shutil
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import gaia_dark as gd  # the copy next to this file on a worker
except ImportError:
    from oddsky.sky import gaia_dark as gd

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
AGENT = "oddsky-h0028/1 (research; https://oddsky.ai)"
COLS = ["source_id", "transit_id", "g_obs_time", "g_flux", "g_flux_error", "bp_flux", "bp_flux_error", "rp_flux",
        "rp_flux_error", "g_n_obs", "transit_acq_flags", "transit_proc_flags", "bp_obs_time", "rp_obs_time"]
MAX_TAIL = 6_000_000      # rows carried to the next file so that no sky cell is cut (finer cells if the tail is longer)
STATS = {"http_429": 0, "http_retries": 0, "md5_failures": 0, "bytes": 0, "s_download": 0.0}


def manifest(mdir: Path, region: str) -> list[tuple[str, int, str]]:
    """(relative path, bytes, md5) of a region's files, in sector and file order."""
    md5 = {}
    for line in (mdir / "_MD5SUM.txt").read_text().splitlines():
        h, p = line.split(None, 1)
        if f"/region={region}/" in p:
            md5[p.strip()] = h
    out = []
    for line in (mdir / "_data_file_sizes.txt").read_text().splitlines():
        p, size = line.split("\t")
        if f"/region={region}/" in p:
            out.append((p, int(size), md5[p]))
    return sorted(out)


def fetch(rel: str, size: int, md5: str, tmp: Path, pace: float) -> Path:
    """Download one file, resuming a partial one; verify size and MD5. Raises after repeated failure."""
    dest = tmp / rel.replace("/", "_").lstrip("._")
    url = BASE + rel.lstrip("./").replace("=", "%3D")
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


def read(path: Path) -> dict:
    tb = pq.read_table(path, columns=COLS)
    return {c: tb.column(c).to_numpy(zero_copy_only=False) for c in COLS}


def zero_point(path: Path) -> float:
    tb = pq.ParquetFile(path).read_row_group(0, columns=["g_flux", "g_mag"])
    f, m = tb.column("g_flux").to_numpy(zero_copy_only=False).astype(float), tb.column("g_mag").to_numpy(zero_copy_only=False).astype(float)
    ok = np.isfinite(f) & (f > 0) & np.isfinite(m)
    return float(np.median(m[ok] + 2.5 * np.log10(f[ok])))


def split_tail(d: dict, last: bool) -> tuple[dict, dict | None]:
    """Cut the chunk at the last boundary of a level-8 cell (or a finer cell if the tail is too long)."""
    if last:
        return d, None
    sid = d["source_id"]
    for level in (8, 9, 10, 12, 0):
        key = sid >> gd.CELL_SHIFT[level] if level else sid
        cut = int(np.searchsorted(key, key[-1], "left"))
        if len(sid) - cut <= MAX_TAIL:
            break
    if cut == 0:
        return None, d
    return {c: v[:cut] for c, v in d.items()}, {c: v[cut:] for c, v in d.items()}


class Region:
    def __init__(self, name: str, zp: float, salt: str | None = None, curve=None, inject_model: str = "curve", draws: int = 5):
        self.name, self.zp, self.salt, self.curve, self.inject_model, self.draws = name, zp, salt, curve, inject_model, draws
        self.blocks, self.lc, self.sample, self.sample_stars, self.sample_scans, self.errors, self.plants = [], [], [], [], [], [], []
        self.trials: list = []
        self.cand_scans: list = []
        self.nulls: list = []
        self.census: dict = {}
        self.n = dict(rows=0, sources=0, searched=0, with_deep=0, chunks=0, shuffle_expected_m=0.0, shuffle_expected_x=0.0,
                      shuffle_stars=0, hole_prefilter=0, null_m=0, null_x=0)

    def chunk(self, d: dict) -> None:
        # a row whose G was not measured has no G time: it is still a row (not an absence), timed by BP or RP
        g_time = d["g_obs_time"].astype(float)
        d["row_time"] = np.where(np.isfinite(g_time), g_time, np.where(np.isfinite(d["bp_obs_time"]), d["bp_obs_time"], d["rp_obs_time"]))
        order = np.lexsort((d["row_time"], d["source_id"]))
        d = {c: v[order] for c, v in d.items()}
        sid_u, start, count = np.unique(d["source_id"], return_index=True, return_counts=True)
        star = np.repeat(np.arange(len(sid_u)), count)
        f, e, t = d["g_flux"].astype(float), d["g_flux_error"].astype(float), d["g_obs_time"].astype(float)
        tab = gd.star_table(star, t, f, e, len(sid_u))
        errors = gd.ErrorModel(f, e)
        ci = self.n["chunks"]
        self.errors.append(pd.DataFrame(dict(chunk=ci, log_flux=errors.x, log_error=errors.y)))

        if self.salt:  # planted events go into the rows before anything is searched
            keep = np.ones(len(t), bool)
            n_before = len(self.plants)
            for band in ("bp_flux", "rp_flux"):
                d[band] = d[band].astype(float)
            for i in np.flatnonzero(tab["searched"]):
                ev = gd.plant_event(self.salt, int(sid_u[i]))
                if ev is None:
                    continue
                rows = slice(start[i], start[i] + count[i])
                rng = np.random.default_rng(int(sid_u[i]) % 2**63)
                k = gd.trapezoid(t[rows], ev["t_mid"], ev["duration"], ev["residual"])
                # amendment A3: with a detection curve, planted transits are lost as injected ones are
                f[rows], e[rows], keep[rows] = gd.dim(t[rows], f[rows], e[rows], ev["t_mid"], ev["duration"], ev["residual"],
                                                      errors, rng, zp=self.zp, limit_mag=None if self.curve else gd.P.plant_limit_mag,
                                                      pdet=self.curve)
                for band in ("bp_flux", "rp_flux"):
                    d[band][rows] = d[band][rows] * k
                self.plants.append(dict(source_id=int(sid_u[i]), region=self.name, **ev, n_rows=int(count[i]),
                                        n_dimmed=int((k < 1).sum()), n_deleted=int((~keep[rows]).sum()),
                                        gmag=float(gd.mag(tab["bright"][i], self.zp))))
            if len(self.plants) > n_before:
                d["g_flux"], d["g_flux_error"] = f, e
                d = {c: v[keep] for c, v in d.items()}
                sid_u, start, count = np.unique(d["source_id"], return_index=True, return_counts=True)
                star = np.repeat(np.arange(len(sid_u)), count)
                f, e, t = d["g_flux"].astype(float), d["g_flux_error"].astype(float), d["g_obs_time"].astype(float)
                tab = gd.star_table(star, t, f, e, len(sid_u))

        row_t = d["row_time"].astype(float)
        field = gd.Field(sid_u, start, count, t, f, tab, self.zp, row_t=row_t)
        gmag = field.gmag
        bad = gd.BadTimes(t, tab["state"])
        bp, rp = d["bp_flux"].astype(float), d["rp_flux"].astype(float)
        s = tab["searched"]
        self.n["rows"] += len(t)
        self.n["sources"] += len(sid_u)
        self.n["searched"] += int(s.sum())
        self.n["chunks"] += 1
        gb = np.floor(np.clip(np.nan_to_num(gmag[s], nan=25.0), 0, 25) * 2).astype(int)
        vb = np.minimum(tab["n_visits"][s] // 5 * 5, 100)
        for key, n in zip(*np.unique(np.c_[gb, vb], axis=0, return_counts=True), strict=True):
            self.census[(int(key[0]), int(key[1]))] = self.census.get((int(key[0]), int(key[1])), 0) + int(n)
        key12 = field.sid >> 35

        def rows_of(i):
            return slice(start[i], start[i] + count[i])

        def table(i, **extra):
            r = rows_of(i)
            return pd.DataFrame({**{c: d[c][r] for c in COLS[:12]}, "g_flux": f[r], "g_flux_error": e[r], "row_time": row_t[r], **extra})

        def n12(i):
            return int(np.searchsorted(key12, key12[i], "right") - np.searchsorted(key12, key12[i], "left"))

        def checks(i, sc, tt, ff, state, bpp, rpp, b):
            if b["tier"] == "H":   # nothing was measured: only the neighbours can be asked
                ab = gd.absences(sc["scans"], tt)
                ab = ab[(ab > b["t_quiet_before"]) & (ab < b["t_quiet_after"])]
                h = field.hole_checks(i, ab, tt[state == gd.QUIET])
                return dict(k1_share=np.nan, k1="pass", k2_share=np.nan, k2="untestable", k3_xp_ratio=np.nan, k3="untestable",
                            **h, k_fail=bool("fail" in (h["k4"], h["k10"])))
            inb = (tt >= b["t_first"]) & (tt <= b["t_last"])
            deep = inb & (state == gd.DEEP)
            k1_share, k1 = field.k1(sc, tt[deep])
            k2_share, k2 = bad.check(tt[deep])
            k3_ratio, k3 = gd.k3(state, bpp, rpp, inb)
            k4_share, k4, n_nb = field.k4(i, tt[deep], ff[deep])
            return dict(k1_share=k1_share, k1=k1, k2_share=k2_share, k2=k2, k3_xp_ratio=k3_ratio, k3=k3, k4_share=k4_share,
                        k4=k4, n_cell11=n_nb, split_share=np.nan, k10="untestable", k_fail=bool("fail" in (k1, k2, k3, k4)))

        holes = field.hole_prefilter()
        self.n["hole_prefilter"] += int(holes.sum())
        cand = np.flatnonzero(s & ((tab["n_deep"] > 0) | holes))
        self.n["with_deep"] += int((s & (tab["n_deep"] > 0)).sum())
        for i in cand:
            r = rows_of(i)
            sc = field.scans(i)
            bl = gd.find(t[r], tab["state"][r], tab["r"][r], tab["visit"][r], sc["scans"], row_t[r], float(tab["scatter"][i]),
                         float(gmag[i]))
            if not bl:
                continue
            sh = dict(M=np.nan, X=np.nan, H=np.nan, any=np.nan, p=[np.nan] * len(bl))
            if tab["n_deep"][i] >= 2 or any(b["candidate"] for b in bl):
                sh = gd.shuffle_rate(t[r], f[r], e[r], int(sid_u[i]), sc["scans"], zp=self.zp,
                                     levels=tuple(b["n_event_visits"] for b in bl))
                if tab["n_deep"][i] >= 2:
                    null = gd.null_pass(t[r], f[r], e[r], int(sid_u[i]), sc["scans"], zp=self.zp)
                    self.nulls += [dict(source_id=int(sid_u[i]), region=self.name, kind="deep", gmag=float(gmag[i]), **x) for x in null["rows"]]
                    self.n["null_m"] += null["M"]
                    self.n["null_x"] += null["X"]
                    self.n["shuffle_expected_m"] += sh["M"]
                    self.n["shuffle_expected_x"] += sh["X"]
                    self.n["shuffle_stars"] += 1
            keep_lc = False
            for k, b in enumerate(bl):
                self.blocks.append(dict(
                    source_id=int(sid_u[i]), region=self.name, chunk=ci, block=k, gmag=float(gmag[i]),
                    bright=float(tab["bright"][i]), scatter=float(tab["scatter"][i]), n_valid=int(tab["n_valid"][i]),
                    n_rows=int(count[i]), n_visits=int(tab["n_visits"][i]), n_comp=sc["n_comp"], comp_radius=sc["radius"],
                    n_cell12=n12(i), **b, **checks(i, sc, t[r], f[r], tab["state"][r], bp[r], rp[r], b),
                    shuffle_m=sh["M"], shuffle_x=sh["X"], shuffle_h=sh["H"], shuffle_any=sh["any"], shuffle_p=sh["p"][k]))
                self.blocks[-1]["significant"] = bool(gd.significant(b, sh["p"][k]) and not self.blocks[-1]["k_fail"])
                keep_lc |= b["tier"] != "" or b["n_deep"] >= 2
            if keep_lc:
                self.lc.append(table(i))
                if len(sc["scans"]) and any(b["candidate"] for b in bl):
                    mid = sc["scans"].mean(axis=1)
                    self.cand_scans.append(pd.DataFrame(dict(source_id=int(sid_u[i]), t0=sc["scans"][:, 0], t1=sc["scans"][:, 1],
                                                             absent=np.isin(mid, gd.absences(sc["scans"], row_t[r])))))

        for i in np.flatnonzero(tab["n_valid"] >= 5):
            if not gd.in_sample(int(sid_u[i])):
                continue
            r = rows_of(i)
            sc = field.scans(i)
            ab = gd.absences(sc["scans"], row_t[r])
            bl0 = []
            sh_h = null_h = np.nan
            if s[i]:
                bl0 = gd.find(t[r], tab["state"][r], tab["r"][r], tab["visit"][r], sc["scans"], row_t[r],
                              float(tab["scatter"][i]), float(gmag[i]))
                if len(ab) >= gd.P.h_min_absent and gmag[i] <= gd.P.h_max_gmag:   # the hole tier's false-alarm sample
                    sh_h = gd.shuffle_rate(t[r], f[r], e[r], int(sid_u[i]), sc["scans"], zp=self.zp)["H"]
                    null = gd.null_pass(t[r], f[r], e[r], int(sid_u[i]), sc["scans"], zp=self.zp)
                    null_h = null["H"]
                    self.nulls += [dict(source_id=int(sid_u[i]), region=self.name, kind="sample", gmag=float(gmag[i]), **x) for x in null["rows"]]
            star_row = dict(
                source_id=int(sid_u[i]), region=self.name, chunk=ci, searched=bool(s[i]), gmag=float(gmag[i]),
                bright=float(tab["bright"][i]), scatter=float(tab["scatter"][i]), n_valid=int(tab["n_valid"][i]),
                n_rows=int(count[i]), n_visits=int(tab["n_visits"][i]), n_deep=int(tab["n_deep"][i]), n_comp=sc["n_comp"],
                comp_radius=sc["radius"], n_expected=int(len(sc["scans"])), n_absent=int(len(ab)), n_cell12=n12(i),
                hole_prefilter=bool(holes[i]), shuffle_h=sh_h, null_h=null_h, candidate=bool(gd.best(bl0) is not None))
            self.sample_stars.append(star_row)
            if not s[i]:
                continue
            self.sample.append(table(i, chunk=ci))
            if len(sc["scans"]):
                mid = sc["scans"].mean(axis=1)
                self.sample_scans.append(pd.DataFrame(dict(source_id=int(sid_u[i]), t0=sc["scans"][:, 0], t1=sc["scans"][:, 1],
                                                           absent=np.isin(mid, ab))))
            for draw in range(self.draws if self.curve is not None or self.inject_model == "plant" else 0):
                ev = gd.trial_event(int(sid_u[i]), draw)
                rng = np.random.default_rng([int(sid_u[i]) % 2**63, draw])
                k = gd.trapezoid(t[r], ev["t_mid"], ev["duration"], ev["residual"])
                if self.inject_model == "plant":
                    f2, e2, keep = gd.dim(t[r], f[r], e[r], ev["t_mid"], ev["duration"], ev["residual"], errors, rng, zp=self.zp)
                else:
                    f2, e2, keep = gd.dim(t[r], f[r], e[r], ev["t_mid"], ev["duration"], ev["residual"], errors, rng,
                                          zp=self.zp, limit_mag=None, pdet=self.curve)
                t2, f2, e2, rt2 = t[r][keep], f2[keep], e2[keep], row_t[r][keep]
                one = gd.star_table(np.zeros(len(t2), np.int64), t2, f2, e2, 1)
                bl = []
                if one["searched"][0]:
                    bl = gd.find(t2, one["state"], one["r"], one["visit"], sc["scans"], rt2, float(one["scatter"][0]),
                                 float(gd.mag(one["bright"][0], self.zp)))
                hit = gd.best(bl, ev["t_mid"] - ev["duration"] / 2, ev["t_mid"] + ev["duration"] / 2)
                rec = dict(source_id=int(sid_u[i]), region=self.name, draw=draw, **ev, gmag=star_row["gmag"],
                           n_visits=star_row["n_visits"], n_cell12=star_row["n_cell12"], n_comp=sc["n_comp"],
                           scatter=star_row["scatter"], n_dimmed=int((k < 1).sum()), n_deleted=int((~keep).sum()),
                           searched_after=bool(one["searched"][0]), pre_existing=star_row["candidate"], recovered=hit is not None)
                if hit is not None:
                    rec.update({c: hit[c] for c in ("tier", "closed", "depth", "depth_median", "depth_class", "n_deep", "n_absent",
                                                    "variable_baseline")})
                    rec.update(checks(i, sc, t2, f2, one["state"], (bp[r] * k)[keep], (rp[r] * k)[keep], hit))
                    rec["n_event_visits"] = hit["n_event_visits"]
                    rec["n_deep_outside"] = hit["n_deep_outside"]
                    rec["shuffle_p"] = gd.shuffle_rate(t2, f2, e2, int(sid_u[i]), sc["scans"], zp=self.zp,
                                                       levels=(hit["n_event_visits"],), stop_at_first=True)["p"][0]
                    rec["significant"] = bool(gd.significant(hit, rec["shuffle_p"]) and not rec["k_fail"])
                self.trials.append(rec)

    def write(self, out: Path, sealed: Path | None, report: dict) -> None:
        def put(kind: str, df: pd.DataFrame, root: Path = out) -> None:
            dest = root / kind / f"region={self.name}.parquet"
            dest.parent.mkdir(parents=True, exist_ok=True)
            local = Path(f"/tmp/{kind}_{self.name}_{os.getpid()}.parquet")
            df.to_parquet(local, index=False, compression="zstd")
            shutil.copyfile(local, dest)
            local.unlink()

        def cat(parts):
            return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()

        put("blocks", pd.DataFrame(self.blocks))
        put("lightcurves", cat(self.lc))
        put("sample", cat(self.sample))
        put("sample_stars", pd.DataFrame(self.sample_stars))
        put("sample_scans", cat(self.sample_scans))
        put("errors", cat(self.errors))
        put("cand_scans", cat(self.cand_scans))
        put("nulls", pd.DataFrame(self.nulls))
        if self.trials:
            put("trials", pd.DataFrame(self.trials))
        put("census", pd.DataFrame([dict(gmag_bin=k[0] / 2, visits_bin=k[1], n=n) for k, n in sorted(self.census.items())]))
        if sealed is not None and self.salt:
            put("plants", pd.DataFrame(self.plants), sealed)
        bl = pd.DataFrame(self.blocks)
        tiers = {} if bl.empty else {f"candidates_{k}": int(v) for k, v in bl[bl.candidate].tier.value_counts().items()}
        report = {**report, **self.n, **tiers, "n_blocks": int(len(bl)), "n_lightcurves": len(self.lc),
                  "n_sample": len(self.sample_stars), "n_trials": len(self.trials), "planting": bool(self.salt), "zero_point": self.zp, **STATS}
        dest = out / "reports" / f"region={self.name}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(report, indent=1))
        print(json.dumps(report), flush=True)


def run(region: str, args) -> None:
    out = Path(args.out)
    if (out / "reports" / f"region={region}.json").exists():
        print(f"region {region}: already done", flush=True)
        return
    files = manifest(Path(args.manifests), region)
    if args.max_files:
        files = files[: args.max_files]
    tmp = Path(args.tmp) / f"h0028_{region}"
    tmp.mkdir(parents=True, exist_ok=True)
    salt = Path(args.salt_file).read_text().strip() if args.salt_file else None
    curve = None
    if args.detection_curve:
        c = json.loads(Path(args.detection_curve).read_text())
        curve = gd.DetectionCurve(c["gmag"], c["p"])
    t_start = time.time()
    print(f"region {region}: {len(files)} files, {sum(f[1] for f in files) / 1e9:.2f} GB", flush=True)
    reg, carry, s_proc = None, None, 0.0
    with ThreadPoolExecutor(1) as pool:
        nxt = pool.submit(fetch, *files[0], tmp, args.pace)
        for k in range(len(files)):
            path = nxt.result()
            if k + 1 < len(files):
                nxt = pool.submit(fetch, *files[k + 1], tmp, args.pace)
            t0 = time.time()
            if reg is None:
                reg = Region(region, zero_point(path), salt, curve, args.inject_model, args.draws)
            d = read(path)
            path.unlink()
            if carry is not None:
                if d["source_id"][0] < carry["source_id"][-1]:
                    raise RuntimeError(f"{files[k][0]}: source ids go backwards across files")
                d = {c: np.concatenate([carry[c], d[c]]) for c in COLS}
            now, carry = split_tail(d, last=k + 1 == len(files))
            if now is not None:
                reg.chunk(now)
            s_proc += time.time() - t0
            print(f"  {k + 1}/{len(files)} {files[k][0].rsplit('/', 1)[-1]}: {reg.n['rows']:,} rows, {reg.n['searched']:,} searched, "
                  f"{len(reg.blocks)} blocks, {time.time() - t_start:.0f} s", flush=True)
    reg.write(out, Path(args.sealed_out) if args.sealed_out else None,
              dict(region=region, files=len(files), bytes_listed=sum(f[1] for f in files), s_total=time.time() - t_start,
                   s_process=s_proc, code=args.code_version))
    shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--region")
    ap.add_argument("--regions-file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifests", required=True)
    ap.add_argument("--salt-file")
    ap.add_argument("--sealed-out")
    ap.add_argument("--tmp", default="/tmp")
    ap.add_argument("--pace", type=float, default=1.0, help="seconds to wait after each file")
    ap.add_argument("--max-files", type=int, default=0)
    ap.add_argument("--code-version", default="")
    ap.add_argument("--detection-curve", help="JSON with gmag and p: turns on injection into the sample stars")
    ap.add_argument("--inject-model", choices=["curve", "plant"], default="curve",
                    help="plant: lose dimmed transits as the planted events do (fainter than G = 20.7), for F2")
    ap.add_argument("--draws", type=int, default=5, help="injected events per sample star")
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
