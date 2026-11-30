"""Sky pass "sky5fade" (hunt H-0025): stars that went dark in NEOWISE, one HEALPix pixel at a time.

Reads the NEOWISE-R single exposures of every AllWISE source with 7.5 < W1(AllWISE) < 14.0 in a pixel, keeps every
associated frame whatever its quality (a frame that fails a cut can still show that the star was there), and runs
oddsky.sky.neowise_fade.detect and its sign-flip mirror. Outputs per pixel under <out>/:
  events/pixel=N.parquet    one row per star with a dark block (kind "fade") or a mirror block (kind "mirror")
  frames/pixel=N.parquet    every frame of the event stars and of a 1-in-SAMPLE random draw of the searched stars
  stars/pixel=N.parquet     one row per star whose frames are kept: position, expected epochs, flags
  census/pixel=N.parquet    searched stars per 0.5 mag of baseline W1
  reports/pixel=N.json      counts, epoch times, seconds
    python neowise_fade_job.py 11960 --out /tmp/sky5fade
"""

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.fs as pafs
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import neowise_fade as nf  # the copy next to this file on a worker
except ImportError:
    from oddsky.sky import neowise_fade as nf

BUCKET = "nasa-irsa-wise/wise/neowiser/catalogs/p1bs_psd/healpix_k5"
RELEASES = [f"year{i}" for i in range(1, 12)] + ["addendum"]
COLS = ["allwise_cntr", "r_allwise", "n_allwise", "ra", "dec", "mjd", "w1mpro", "w2mpro", "w1snr", "w2snr",
        "qual_frame", "qi_fact", "saa_sep", "moon_masked", "cc_flags", "ph_qual", "nb", "w1sat", "w2sat", "sso_flg",
        "w1mpro_allwise", "w2mpro_allwise", "w3mpro_allwise", "w4mpro_allwise"]
AW_LO, AW_HI = 7.5, 14.0     # AllWISE W1 range read (the search keeps baseline W1 8.0-13.5)
REF_LO, REF_HI = 9.0, 12.5   # reference stars for coverage
SAMPLE = 500                 # one searched star in SAMPLE keeps its frames, for injection
SAT = {"w1": 8.0, "w2": 7.0}


def s3():
    return pafs.S3FileSystem(anonymous=True, region="us-west-2", connect_timeout=30, request_timeout=120)


def quality(d, band):
    """The single-exposure cuts of the earlier passes (neowise_pixel.quality), per band."""
    i = 0 if band == "w1" else 1
    cc, ph, mm = d["cc_flags"].astype(str), d["ph_qual"].astype(str), d["moon_masked"].astype(str)
    m = d[f"{band}mpro"]
    return ((d["qual_frame"] > 0) & (d["qi_fact"] > 0) & (d["saa_sep"] > 0) & (mm.str[i] == "0") & (cc.str[i] == "0")
            & (ph.str[i].isin(["A", "B"])) & (d["nb"] == 1) & (d[f"{band}sat"].fillna(1) < 0.05)
            & (d["sso_flg"].fillna(1) == 0) & np.isfinite(m) & (m > SAT[band])).to_numpy()


def in_sample(cntr):
    """A fixed pseudo-random 1-in-SAMPLE draw by AllWISE id (multiplicative hash, top bits)."""
    h = (np.asarray(cntr, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)) >> np.uint64(40)
    return (h % np.uint64(SAMPLE)) == 0


def _read_release(fs, pixel, rel):
    path = f"{BUCKET}/{rel}/neowiser-healpix_k5-{rel}.parquet/healpix_k0={pixel >> 10}/healpix_k5={pixel}/part0.snappy.parquet"
    try:
        pf = pq.ParquetFile(fs.open_input_file(path), pre_buffer=True)
    except (FileNotFoundError, OSError):
        return [], []
    frames, pos = [], []
    for batch in pf.iter_batches(batch_size=1_000_000, columns=COLS):
        aw = batch["w1mpro_allwise"]
        batch = batch.filter(pc.and_(pc.and_(pc.is_valid(batch["allwise_cntr"]), pc.less(batch["r_allwise"], 2.0)),
                                     pc.and_(pc.greater(aw, AW_LO), pc.less(aw, AW_HI))))
        if batch.num_rows == 0:
            continue
        d = batch.to_pandas()
        frames.append(pd.DataFrame({
            "cntr": d["allwise_cntr"].to_numpy().astype("int64"), "mjd": d["mjd"].to_numpy(),
            "w1": d["w1mpro"].to_numpy(dtype="float32", na_value=np.nan),
            "w2": d["w2mpro"].to_numpy(dtype="float32", na_value=np.nan),
            "s1": d["w1snr"].to_numpy(dtype="float32", na_value=np.nan),
            "s2": d["w2snr"].to_numpy(dtype="float32", na_value=np.nan),
            "g1": quality(d, "w1"), "g2": quality(d, "w2"), "nbx": (d["nb"] > 1).to_numpy(),
            "multi": (d["n_allwise"].fillna(1) > 1).to_numpy()}))
        d["cntr"] = d["allwise_cntr"].astype("int64")
        pos.append(d.groupby("cntr", sort=False).agg(
            ra=("ra", "median"), dec=("dec", "median"), w1_aw=("w1mpro_allwise", "first"),
            w2_aw=("w2mpro_allwise", "first"), w3_aw=("w3mpro_allwise", "first"), w4_aw=("w4mpro_allwise", "first")))
        del d
    return frames, pos


def read_pixel(pixel, threads=4):
    fs = s3()
    frames, pos = [], []
    with ThreadPoolExecutor(threads) as ex:
        for f, p in ex.map(lambda rel: _read_release(fs, pixel, rel), RELEASES):
            frames += f
            pos += p
    if not frames:
        return pd.DataFrame(), pd.DataFrame()
    return pd.concat(frames, ignore_index=True), pd.concat(pos).groupby(level=0).first()


def near_mask(ra, dec, near, radius_arcsec=5.0):
    """For each star, the index of the first listed position within the radius, or -1."""
    out = np.full(len(ra), -1)
    for i, (r0, d0) in enumerate(zip(near["ra"], near["dec"], strict=True)):
        sep = np.hypot((ra - r0) * np.cos(np.radians(d0)), dec - d0) * 3600.0
        out[(sep < radius_arcsec) & (out < 0)] = i
    return out


def analyse(frames, pos, pixel, near=None):
    """Frames of one pixel -> (events, kept frames, kept stars, census, report).

    With `near` (a table of name, ra, dec) the stars at those positions keep their frames and their full detector
    row whatever it says; the rows are returned in the report under "named" (the controls of the preregistration)."""
    cntrs, star = np.unique(frames["cntr"].to_numpy(dtype="int64"), return_inverse=True)
    frames["star"] = star
    pos = pos.reindex(cntrs)
    w1_aw = pos["w1_aw"].to_numpy(dtype="float64")
    ref_like = (w1_aw > REF_LO) & (w1_aw < REF_HI)
    edges = nf.epoch_bounds(frames["mjd"].to_numpy()[ref_like[star] & frames["g1"].to_numpy()])
    frames["ep"] = np.searchsorted(edges, frames["mjd"].to_numpy())
    n_ep = len(edges) + 1
    epoch_t = frames.groupby("ep")["mjd"].median().reindex(range(n_ep)).to_numpy()
    va = nf.visit_arrays(frames, len(cntrs), n_ep)
    measured = (va.n1 >= nf.CUTS.min_frames) & (va.n2 >= nf.CUTS.min_frames)
    is_ref = ref_like & (measured.sum(axis=1) >= nf.CUTS.min_measured)
    expected = nf.expected_epochs(pos["ra"].to_numpy(), pos["dec"].to_numpy(), is_ref, va)
    multi = np.bincount(star, weights=frames["multi"].to_numpy(dtype="float64"), minlength=len(cntrs)) / np.bincount(
        star, minlength=len(cntrs))
    det = nf.detect(va, expected, multi, epoch_t=epoch_t)
    mir = nf.detect(va, expected, multi, mirror=True, epoch_t=epoch_t)
    sample = det["parent"].to_numpy() & in_sample(cntrs)
    keep = det["event"].to_numpy() | mir["event"].to_numpy() | sample
    named = []
    if near is not None and len(near):
        which = near_mask(pos["ra"].to_numpy(), pos["dec"].to_numpy(), near)
        keep = keep | (which >= 0)
        for i in np.nonzero(which >= 0)[0]:
            row = {k: (v.item() if hasattr(v, "item") else v) for k, v in det.iloc[i].items()}
            named.append({"name": str(near["name"].iloc[which[i]]), "cntr": str(int(cntrs[i])), "w1_aw": float(w1_aw[i]),
                          "mirror_event": bool(mir["event"].iloc[i]), "expected": int(expected[i].sum()), **row})
    meta = pd.DataFrame({"cntr": cntrs, "pixel": pixel, "ra": pos["ra"].to_numpy(), "dec": pos["dec"].to_numpy(),
                         "w1_aw": w1_aw, "w2_aw": pos["w2_aw"].to_numpy(), "w3_aw": pos["w3_aw"].to_numpy(),
                         "w4_aw": pos["w4_aw"].to_numpy(), "multi_frac": multi, "sample": sample,
                         "expected": ["".join("1" if x else "0" for x in row) for row in expected]})
    ev = []
    for kind, tab in (("fade", det), ("mirror", mir)):
        m = tab["event"].to_numpy()
        if m.any():
            ev.append(pd.concat([meta[m].reset_index(drop=True), tab[m].reset_index(drop=True)], axis=1).assign(kind=kind))
    events = pd.concat(ev, ignore_index=True) if ev else pd.DataFrame({"cntr": pd.Series([], dtype="int64")})
    stars = pd.concat([meta[keep].reset_index(drop=True),
                       det.loc[keep, ["parent", "event", "base1", "base2", "q1", "q2", "n_measured", "n_quiet"]]
                       .reset_index(drop=True)], axis=1)
    stars["mirror_event"] = mir["event"].to_numpy()[keep]
    kf = frames.loc[keep[star], ["cntr", "mjd", "ep", "w1", "w2", "s1", "s2", "g1", "g2", "nbx"]].assign(pixel=pixel)
    par = det[det["parent"]]
    census = (par.assign(w1bin=np.floor(par["base1"] * 2) / 2).groupby("w1bin").size().rename("n").reset_index()
              .assign(pixel=pixel))
    rep = {"pixel": pixel, "status": "ok", "frames": int(len(frames)), "stars_read": int(len(cntrs)),
           "ref_stars": int(is_ref.sum()), "parent": int(det["parent"].sum()), "fades": int(det["event"].sum()),
           "mirrors": int(mir["event"].sum()), "sample": int(sample.sum()), "n_epochs": int(n_ep),
           "expected_frac": round(float(expected[det["parent"].to_numpy()].mean()), 4) if det["parent"].any() else 0.0,
           "epoch_t": [None if not np.isfinite(x) else round(float(x), 2) for x in epoch_t], "named": named}
    return events, kf, stars, census, rep


def process(pixel, base, fs, near=None):
    t0 = time.time()
    frames, pos = read_pixel(pixel)
    if frames.empty:
        rep = {"pixel": pixel, "status": "empty"}
    else:
        t1 = time.time()
        events, kf, stars, census, rep = analyse(frames, pos, pixel, near)
        for name, tab in (("events", events), ("frames", kf), ("stars", stars), ("census", census)):
            pq.write_table(pa.Table.from_pandas(tab, preserve_index=False), f"{base}/{name}/pixel={pixel}.parquet", filesystem=fs)
        rep.update(read_s=round(t1 - t0, 1), s=round(time.time() - t0, 1))
    with fs.open_output_stream(f"{base}/reports/pixel={pixel}.json") as fh:
        fh.write(json.dumps(rep).encode())
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("pixels", nargs="*", type=int)
    ap.add_argument("--out", required=True)
    ap.add_argument("--task-index", type=int, default=int(os.environ.get("BATCH_TASK_INDEX", "-1")))
    ap.add_argument("--pixels-per-task", type=int, default=40)
    ap.add_argument("--pixel-list", default=None)
    ap.add_argument("--keep-near", default=None, help="csv of name, ra, dec: stars whose detector rows go in the report")
    a = ap.parse_args(argv)
    allpix = [int(x) for x in open(a.pixel_list).read().split()] if a.pixel_list else list(range(12288))
    pixels = a.pixels or allpix[a.task_index * a.pixels_per_task:(a.task_index + 1) * a.pixels_per_task]
    near = pd.read_csv(a.keep_near) if a.keep_near else None
    fs, base = (pafs.FileSystem.from_uri(a.out) if "://" in a.out else (pafs.LocalFileSystem(), a.out))
    for d in ("events", "frames", "stars", "census", "reports"):
        fs.create_dir(f"{base}/{d}", recursive=True)
    failed = []
    for p in pixels:
        if fs.get_file_info(f"{base}/reports/pixel={p}.json").type == pafs.FileType.File:
            continue
        for attempt in range(3):
            try:
                print(json.dumps({k: v for k, v in process(p, base, fs, near).items() if k not in ("epoch_t", "named")}), flush=True)
                break
            except Exception as e:  # noqa: BLE001
                print(json.dumps({"pixel": p, "status": "error", "attempt": attempt, "error": str(e)[:300]}), flush=True)
                time.sleep(10 * (attempt + 1))
        else:
            failed.append(p)
    return 1 if failed else 0  # fail loudly so Cloud Batch retries; finished pixels are skipped


if __name__ == "__main__":
    sys.exit(main())
