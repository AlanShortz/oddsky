"""H-0028 step 19: the 33 named controls written from memory in section 5.4(b), resolved and scored (amendment A12).

    python hunts/H-0028/scripts/19_memory_controls.py RUN_DIR MANIFEST_DIR OUT_DIR

For each name, in order:
1. Position from AAVSO's VSX (every name is a variable star; SIMBAD's service at CDS failed on the day), else SIMBAD;
   the Gaia DR4 source is the brightest `gaia_source` row within 3 arcsec (Potsdam mirror).
2. Its Gaia DR4 epoch photometry, read from ESA's bulk files without downloading them: the file and row group that hold
   the source are found from the Parquet footers' source_id statistics (HTTP range requests), and only that row group's
   columns are read. Searched star: section 2's rule, through `oddsky.sky.gaia_dark.evaluate`.
3. What the whole-sky run made of it: its blocks in RUN_DIR/blocks (tier, candidate, checks, depth).
4. Outside light curves: AAVSO (V and visual) and ZTF (SNAD mirror, g and r, the object within 1.5 arcsec).
   **Testable** (section 5.4) when one outside series shows, inside the DR4 window (MJD 56863.5-58868.5), a run of
   consecutive nights each at least 1.5 mag fainter than the series' bright level (the 10th percentile of all its
   nightly medians), spanning at least 7 days, with no night brighter than that threshold inside the run. Upper limits
   count as faint nights only when the limit itself is at least 1.5 mag below the bright level.
5. Recovered: a candidate of tier M or X that passes the in-search checks and overlaps the outside run (its bracket
   overlaps the run's dates). The search's efficiency for that star is read from work/sky_efficiency.csv (`found_weak`,
   residual 0.03, the star's magnitude bin, the grid duration nearest the run's length).

F5 (section 10): fewer than half of the testable controls in cells with efficiency 0.8 or more are recovered.

Writes OUT_DIR/memory_controls.csv and .json (copied to work/ by the caller).
"""

from __future__ import annotations

import glob
import io
import json
import os
import sys
import time
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HUNT = Path(__file__).resolve().parents[1]
ROOT = HUNT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).parent))
from tap import query  # noqa: E402

from oddsky.data import aavso, simbad  # noqa: E402
from oddsky.sky import gaia_dark as gd  # noqa: E402

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
CLIENT = httpx.Client(timeout=120, headers={"User-Agent": "oddsky-h0028/1 (research; https://oddsky.ai)"}, follow_redirects=True)
W0, W1 = 56863.5, 58868.5
COLS = ["source_id", "transit_id", "g_obs_time", "g_flux", "g_flux_error", "bp_flux", "rp_flux", "bp_obs_time", "rp_obs_time"]


class RangeFile(io.RawIOBase):
    """A remote file read by HTTP range requests, with a small block cache."""

    BLOCK = 8 << 20

    def __init__(self, url: str):
        self.url, self.pos, self.cache = url, 0, {}
        for k in range(5):
            r = CLIENT.head(url)
            if r.status_code == 200:
                break
            time.sleep(5 * (k + 1))
        self.size = int(r.headers["content-length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def _block(self, i: int) -> bytes:
        if i not in self.cache:
            lo, hi = i * self.BLOCK, min(self.size, (i + 1) * self.BLOCK) - 1
            for k in range(6):
                r = CLIENT.get(self.url, headers={"Range": f"bytes={lo}-{hi}"})
                if r.status_code in (200, 206):
                    break
                time.sleep(10 * (k + 1))
            self.cache[i] = r.content
        return self.cache[i]

    def read(self, n=-1):
        if n < 0:
            n = self.size - self.pos
        n = min(n, self.size - self.pos)
        out = bytearray()
        while n > 0:
            i, off = divmod(self.pos, self.BLOCK)
            chunk = self._block(i)[off:off + n]
            out += chunk
            self.pos += len(chunk)
            n -= len(chunk)
        return bytes(out)


def rows_of(source_id: int, mdir: Path) -> pd.DataFrame:
    """Every row of one source from the bulk files, reading footers and one row group."""
    spec = __import__("importlib.util").util.spec_from_file_location("layout", Path(__file__).parent / "00_layout.py")
    lay = __import__("importlib.util").util.module_from_spec(spec)
    spec.loader.exec_module(lay)
    regions = {line.split("region=")[1].split("/")[0] for line in (mdir / "_data_file_sizes.txt").read_text().splitlines()}
    region = lay.region_of(source_id, regions)
    files = sorted(line.split("\t")[0] for line in (mdir / "_data_file_sizes.txt").read_text().splitlines() if f"/region={region}/" in line)
    lo, hi = 0, len(files) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        f = pq.ParquetFile(pa.PythonFile(RangeFile(BASE + files[mid].lstrip("./").replace("=", "%3D")), mode="r"))
        st = [f.metadata.row_group(g).column(1).statistics for g in range(f.metadata.num_row_groups)]
        if source_id < st[0].min:
            hi = mid - 1
        elif source_id > st[-1].max:
            lo = mid + 1
        else:
            for g, s in enumerate(st):
                if s.min <= source_id <= s.max:
                    t = f.read_row_group(g, columns=COLS).to_pandas()
                    return t[t.source_id == source_id].assign(region=region)
            return pd.DataFrame()
    return pd.DataFrame()


def outside(name: str, ra: float, dec: float) -> list[tuple[str, pd.DataFrame]]:
    """Nightly series from AAVSO (V, visual) and ZTF (g, r): (label, frame of night, mag, is_limit)."""
    out = []
    try:
        df, _ = aavso.lightcurve(name)
        for band in ("V", "Vis."):
            x = df[(df.band == band) & df.flag.isin(["", "upper_limit"])]
            if len(x) >= 20:
                n = x.assign(night=np.floor(x.t_mjd)).groupby("night").agg(mag=("mag", "median"), lim=("flag", lambda f: bool((f == "upper_limit").all())))
                out.append((f"AAVSO {band}", n.reset_index()))
    except Exception as err:  # noqa: BLE001
        out.append((f"AAVSO unavailable: {type(err).__name__}", pd.DataFrame()))
    if dec > -31:
        try:
            import importlib.util

            spec = importlib.util.spec_from_file_location("z", Path(__file__).parent / "08_ztf.py")
            z = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(z)
            lc = z.fetch(ra, dec, radius=5)
            lc = lc[lc.sep <= 1.5]
            for band, x in lc.groupby("band"):
                if len(x) >= 20:
                    n = x.assign(night=np.floor(x.mjd)).groupby("night").mag.median().reset_index().assign(lim=False)
                    out.append((f"ZTF {band}", n))
        except Exception as err:  # noqa: BLE001
            out.append((f"ZTF unavailable: {type(err).__name__}", pd.DataFrame()))
    return out


def faint_run(n: pd.DataFrame) -> dict:
    """The longest run of faint nights inside the DR4 window (rule in the docstring)."""
    det = n[~n.lim]
    if len(det) < 20:
        return dict(span=0.0)
    bright = float(np.percentile(det.mag, 10))
    thr = bright + 1.5
    w = n[(n.night >= W0) & (n.night <= W1)].sort_values("night")
    faint = (w.mag >= thr).to_numpy()            # a limit counts only if the limit itself is that faint
    best, cur = dict(span=0.0), None
    for night, f in zip(w.night.to_numpy(), faint, strict=True):
        if f:
            cur = [night, night] if cur is None else [cur[0], night]
            if cur[1] - cur[0] > best["span"]:
                best = dict(span=float(cur[1] - cur[0]), start=float(cur[0]), end=float(cur[1]))
        else:
            cur = None
    best.update(bright=bright, n_window=int(len(w)))
    return best


def main(run: str, mdir: str, out_dir: str) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    names = pd.read_csv(HUNT / "work" / "controls_memory.csv")
    eff = pd.read_csv(HUNT / "work" / "sky_efficiency.csv", low_memory=False)
    eff = eff[(eff.cut == "by_mag") & (eff.residual == 0.03)]
    blocks = None
    rows = []
    cache = out_dir / "records"
    cache.mkdir(exist_ok=True)
    shard = os.environ.get("SHARD")          # "i/n": this process scores every n-th name from i, for parallel runs
    for k, r in enumerate(names.itertuples()):
        if shard and k % int(shard.split("/")[1]) != int(shard.split("/")[0]):
            continue
        f = cache / (r.name.replace(" ", "_").replace("/", "_") + ".json")
        if f.exists():
            rows.append(json.loads(f.read_text()))
            continue
        try:
            rec, blocks = score(r, mdir, out_dir, eff, blocks, run)
        except Exception as err:  # noqa: BLE001  a failed archive is recorded and asked again on the next run
            rows.append(dict(name=r.name, kind=r.kind, status=f"unavailable: {type(err).__name__}: {str(err)[:120]}"))
            print(r.name, "unavailable", str(err)[:120], flush=True)
            continue
        f.write_text(json.dumps(rec, default=float))
        rows.append(rec)
        print(r.name, {k: rec.get(k) for k in ("source_id", "searched", "n_candidates", "run_days", "testable", "recovered")}, flush=True)
    if not shard:
        finish(rows, out_dir)


def score(r, mdir, out_dir, eff, blocks, run):
    if True:
        rec = dict(name=r.name, kind=r.kind)
        info = None
        v = aavso.vsx_object(r.name)
        if v and v.get("RA2000"):
            info = dict(main_id=f"VSX {v['Name']}", ra=float(v["RA2000"]), dec=float(v["Declination2000"]))
            rec["vsx_type"] = v.get("VariabilityType")
        else:
            try:
                info, _ = simbad.resolve(r.name)
            except Exception:  # noqa: BLE001
                info = None
        if not info:
            return {**rec, "status": "not resolved in VSX or SIMBAD"}, blocks
        rec.update(simbad_id=info["main_id"], ra=info["ra"], dec=info["dec"])
        g = pd.read_csv(io.StringIO(query(
            "SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', "
            f"{info['ra']:.7f}, {info['dec']:.7f}))*3600 AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {info['ra']:.7f}, {info['dec']:.7f}, {3 / 3600:.6f})) ORDER BY phot_g_mean_mag")), dtype={"source_id": str})
        if g.empty:
            return {**rec, "status": "no Gaia DR4 source within 3 arcsec"}, blocks
        sid = int(g.source_id.iloc[0])
        rec.update(source_id=str(sid), gaia_g=float(g.phot_g_mean_mag.iloc[0]), gaia_sep=float(g.sep.iloc[0]))
        lc = rows_of(sid, Path(mdir))
        rec["n_rows"] = int(len(lc))
        if len(lc):
            summ, bl = gd.evaluate(lc.g_obs_time.to_numpy(float), lc.g_flux.to_numpy(float), lc.g_flux_error.to_numpy(float))
            rec.update(searched=summ["searched"], n_valid=summ["n_valid"], n_visits=summ["n_visits"],
                       r_min=float(np.nanmin(lc.g_flux / summ["bright"])) if summ["bright"] > 0 else np.nan)
            lc.to_parquet(out_dir / f"gaia_{sid}.parquet", index=False)
        if blocks is None:
            blocks = pd.concat([pd.read_parquet(p, columns=["source_id", "tier", "candidate", "k_fail", "depth", "depth_class",
                                                            "t_quiet_before", "t_quiet_after", "t_first", "t_last", "significant"])
                                for p in sorted(glob.glob(f"{run}/blocks/*.parquet")) if os.path.getsize(p) > 1500], ignore_index=True)
        b = blocks[blocks.source_id == sid]
        good = b[b.candidate & ~b.k_fail & b.tier.isin(["M", "X"])]
        rec.update(n_blocks=int(len(b)), n_candidates=int(len(good)),
                   best_depth=float(good.depth.min()) if len(good) else (float(b.depth.min()) if len(b) else np.nan),
                   tiers=",".join(sorted(set(b.tier) - {""})))
        best_run, best_label = dict(span=0.0), ""
        for label, n in outside(r.name, info["ra"], info["dec"]):
            if n.empty:
                rec.setdefault("outside_notes", label)
                continue
            fr = faint_run(n)
            if fr["span"] > best_run["span"]:
                best_run, best_label = fr, label
        rec.update(outside_series=best_label, run_days=best_run["span"], run_start=best_run.get("start"), run_end=best_run.get("end"))
        rec["testable"] = bool(rec.get("searched") and best_run["span"] >= 7)
        if rec["testable"]:
            t0, t1 = best_run["start"] - 55197.0, best_run["end"] - 55197.0
            rec["recovered"] = bool(((good.t_quiet_before <= t1) & (good.t_quiet_after >= t0)).any())
            mag = pd.cut([rec["gaia_g"]], [0, 13, 15, 17, 18, 19, 20, 30], labels=["<13", "13-15", "15-17", "17-18", "18-19", "19-20", ">20"])[0]
            grid = np.array([10, 20, 50, 100, 200, 400, 800.0])
            d = grid[np.argmin(np.abs(np.log(grid) - np.log(max(best_run["span"], 1))))]
            e = eff[(eff.mag == mag) & (eff.duration == d)]
            rec.update(efficiency=float(e.found_weak.iloc[0]) if len(e) else np.nan, efficiency_cell=f"G {mag}, {int(d)} d, 3%")
        rec["status"] = "scored"
        return rec, blocks


def finish(rows: list, out_dir: Path) -> None:
    out = pd.DataFrame(rows)
    out.to_csv(out_dir / "memory_controls.csv", index=False)
    if "testable" not in out:
        out["testable"] = False
    t = out[out.testable.fillna(False).astype(bool)]
    hi = t[t.efficiency >= 0.8]
    summary = dict(names=int(len(out)), unavailable=int(out.status.astype(str).str.startswith("unavailable").sum()), resolved=int(out.simbad_id.notna().sum()), with_dr4_source=int(out.source_id.notna().sum()),
                   searched=int(out.get("searched", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
                   testable=int(len(t)), recovered=int(t.recovered.sum()) if len(t) else 0,
                   testable_high_efficiency=int(len(hi)), recovered_high_efficiency=int(hi.recovered.sum()) if len(hi) else 0,
                   f5_failed=bool(len(hi) and hi.recovered.sum() < len(hi) / 2),
                   f5_note="F5 is evaluated on testable controls in cells with efficiency 0.8 or more; fewer than ten testable means the named controls test little (section 5.4)")
    (out_dir / "memory_controls.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
