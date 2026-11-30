"""One Cloud Batch task: read a slice of the public Parquet copy of Gaia DR3 `gaia_source` (LSDB HATS), keep the stars
brighter than a limit and the columns hunt H-0024 needs, write one small Parquet per partition.

    python gaia_slim.py --out /mnt/disks/oddsky/runs/gaia_slim --partitions partitions.csv --per-task 8 [--glim 16.5]

BATCH_TASK_INDEX picks the slice. A partition whose output exists is skipped, so a preempted job can be resubmitted.
Each file is downloaded whole to local disk (one request, not thousands of range requests) and deleted after.
"""

import argparse
import os
import shutil
import sys
import time
import urllib.request

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

BASE = "https://data.lsdb.io/hats/gaia_dr3/gaia/dataset"
UA = "oddsky/0.3 (+https://github.com/AlanShortz/oddsky; open-source astronomy)"
COLS = ["source_id", "ra", "dec", "l", "b", "phot_g_mean_mag", "bp_rp", "matched_transits", "new_matched_transits",
        "matched_transits_removed", "duplicated_source", "ruwe", "ipd_frac_multi_peak", "phot_variable_flag",
        "phot_g_n_obs", "astrometric_matched_transits", "visibility_periods_used", "parallax", "parallax_over_error",
        "phot_g_mean_flux_over_error", "astrometric_n_obs_al", "pmra", "pmdec", "non_single_star"]


def fetch(url: str, dest: str, tries: int = 5) -> None:
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as f:
                while chunk := r.read(8 << 20):
                    f.write(chunk)
            return
        except Exception as e:  # noqa: BLE001
            print(f"  retry {k + 1} for {url}: {type(e).__name__}: {e}", flush=True)
            time.sleep(10 * 2 ** k)
    raise RuntimeError(f"could not fetch {url}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--partitions", required=True)
    ap.add_argument("--per-task", type=int, default=8)
    ap.add_argument("--glim", type=float, default=16.5)
    ap.add_argument("--reverse", action="store_true", help="walk the list from its end (a second job meeting the first)")
    a = ap.parse_args()
    rows = [ln.strip().split(",") for ln in open(a.partitions) if ln.strip() and not ln.startswith("Norder")]
    if a.reverse:
        rows = rows[::-1]
    i = int(os.environ.get("BATCH_TASK_INDEX", "0"))
    mine = rows[i * a.per_task:(i + 1) * a.per_task]
    os.makedirs(f"{a.out}/parts", exist_ok=True)
    os.makedirs(f"{a.out}/reports", exist_ok=True)
    for norder, npix in mine:
        tag = f"N{norder}_P{npix}"
        rep = f"{a.out}/reports/{tag}.txt"
        if os.path.exists(rep):
            continue
        t = time.time()
        url = f"{BASE}/Norder={norder}/Dir={(int(npix) // 10000) * 10000}/Npix={npix}.parquet"
        tmp = f"/tmp/{tag}.parquet"
        fetch(url, tmp)
        size = os.path.getsize(tmp)
        tb = pq.read_table(tmp, columns=COLS)
        n_all = tb.num_rows
        tb = tb.filter(pc.less(tb["phot_g_mean_mag"], a.glim))
        tb = tb.append_column("norder", pa.array([int(norder)] * tb.num_rows, pa.int8()))
        tb = tb.append_column("npix", pa.array([int(npix)] * tb.num_rows, pa.int32()))
        assert tb.schema.field("source_id").type == pa.int64(), tb.schema.field("source_id").type   # never a float
        # Write locally, copy, and read the copy's footer back before reporting. The first run wrote straight to the
        # mounted bucket and 40 of 2,016 partitions ended with a report and no table (two jobs met on them).
        local = f"/tmp/{tag}.slim.parquet"
        dest = f"{a.out}/parts/{tag}.parquet"
        pq.write_table(tb, local, compression="zstd")
        shutil.copyfile(local, dest + f".tmp{os.getpid()}")
        os.replace(dest + f".tmp{os.getpid()}", dest)
        if pq.ParquetFile(dest).metadata.num_rows != tb.num_rows:
            raise RuntimeError(f"{tag}: the copy in the bucket does not hold {tb.num_rows} rows")
        os.remove(tmp)
        os.remove(local)
        with open(rep, "w") as f:
            f.write(f"{tag} rows_all={n_all} rows_kept={tb.num_rows} bytes={size} seconds={time.time() - t:.0f}\n")
        print(f"{tag}: {n_all} rows, {tb.num_rows} kept, {size / 1e6:.0f} MB, {time.time() - t:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
