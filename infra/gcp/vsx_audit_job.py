"""Hunt H-0029, pass 2 ("audit"): judge every matched VSX period against its star's Gaia DR4 light curve.

One task is one shard of one region (`REGION:SHARD:NSHARDS` in the task list). It reads the light curves written by
pass 1 (`vsx_extract_job.py`) and the match table written by `hunts/H-0029/scripts/02_match.py`, and applies
`oddsky.sky.vsx_audit.audit` (copied next to this file) to:

  verdicts/  every matched VSX entry of the shard: the statistics, the verdict, and, for a CONTRADICTED or NOT_SEEN
             entry, the neighbour test (is the catalogued period on another DR4 source within 5 arcsec? -> MISIDENTIFIED)
  trials/    planted wrong periods (PREREGISTRATION.md section 5): 1 entry in 50, by a hash of OID, judged again with
             its period multiplied by a factor that is not near 1, 1/2 or 2. Measures how often a wrong period is caught.
  nullfake/  stars DR4 calls NON_VARIABLE, each judged against two periods taken from VSX: how often noise
             "confirms" a period.

    python vsx_audit_job.py --task 2220:0:1 --extract /tmp/x --matches matches.parquet --out /tmp/a
"""

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import vsx_audit as va  # the copy next to this file on a worker
except ImportError:
    from oddsky.sky import vsx_audit as va

PLANT_EVERY = 50
NULL_DRAWS = 2


NARROW = {"E", "EA", "ED", "ESD", "EA/DM", "EA/SD", "EA/WD", "EA/GS", "EA/KE"}


def is_narrow(vsx_type: str) -> bool:
    """Eclipsing types whose eclipses can fall between Gaia's visits (amendment A2)."""
    return vsx_type.split("|")[0].rstrip(":").strip().upper() in NARROW


def h01(*parts) -> float:
    """A number in [0, 1) from sha256 of the parts: the same on every machine."""
    d = hashlib.sha256("|".join(str(p) for p in parts).encode()).digest()
    return int.from_bytes(d[:8], "big") / 2**64


def plant(oid: int, period: float) -> tuple[str, float] | None:
    """(kind, planted period) for the planted wrong periods of PREREGISTRATION.md section 6 and amendment A2:
    'random' (1 in 50): the period times a factor log-uniform on [0.6, 0.87] or [1.15, 1.67];
    'alias' (1 in 100): the frequency moved by +/-1 cycle per day, the classic ground-based error;
    'multiple' (1 in 100): the period times 1.5 or 3, which a harmonic fit can confuse with the true one."""
    u = h01("H-0029 plant", oid)
    if u < 1 / PLANT_EVERY:
        lo, hi = np.log(1.15), np.log(1 / 0.6)
        x = lo + (hi - lo) * h01("H-0029 size", oid)
        return "random", period * float(np.exp(x if h01("H-0029 factor", oid) < 0.5 else -x))
    if u < 1.5 / PLANT_EVERY:
        f = 1 / period + (1.0 if h01("H-0029 alias", oid) < 0.5 else -1.0)
        return ("alias", 1 / f) if f > 0.05 else None
    if u < 2 / PLANT_EVERY:
        return "multiple", period * (1.5 if h01("H-0029 multiple", oid) < 0.5 else 3.0)
    return None


def series(lc: pd.DataFrame, sid: int):
    d = lc.get(sid)
    if d is None:
        return None
    return d["g_obs_time"], d["g_flux"], d["g_flux_error"]


def judge(job: dict) -> dict:
    """One VSX entry (or one trial). Runs in a worker process."""
    t, f, e = job["lc"]
    r = va.audit(t, f, e, job["period"], job["period_text"], job.get("amp", np.nan), job.get("narrow", False))
    out = {k: job[k] for k in job if k not in ("lc", "neigh")}
    out.update(r.as_dict())
    out["neigh_source_id"], out["neigh_p"], out["neigh_n"] = -1, np.nan, 0
    if job.get("neigh") and r.verdict in ("CONTRADICTED", "NOT_SEEN"):
        # (A2) the neighbour must show the catalogued period as its own strongest (CONFIRMED), at p_cat < P_SEEN
        # after a Bonferroni factor for the number of neighbours tested
        tried = []
        for nsid, (nt, nf, ne) in job["neigh"]:
            rn = va.audit(nt, nf, ne, job["period"], job["period_text"], np.nan, job.get("narrow", False))
            if rn.verdict == "UNTESTABLE" and not np.isfinite(rn.p_cat):
                continue
            tried.append((rn.p_cat if rn.verdict == "CONFIRMED" else 1.0, nsid))
        out["neigh_n"] = len(tried)
        if tried:
            p, nsid = min(tried)
            p = min(1.0, p * len(tried))
            out["neigh_p"], out["neigh_source_id"] = float(p), int(nsid)
            if p < va.P_SEEN:
                out["verdict"] = "MISIDENTIFIED"
                out["reason"] = "the catalogued period is a DR4 neighbour's strongest period, not the matched source's"
    return out


def run(task: str, args) -> None:
    region, shard, nshards = task.split(":")
    shard, nshards = int(shard), int(nshards)
    out = Path(args.out)
    for sub in ("verdicts", "trials", "nullfake", "reports"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    tag = f"region={region}_shard={shard}"
    rep_path = out / "reports" / f"{tag}.json"
    if rep_path.exists():
        print(f"{tag}: done already", flush=True)
        return
    t0 = time.time()
    mp = Path(args.matches)
    # a directory holds one file per region (matches/region=R.parquet); a file is filtered by region
    m = pd.read_parquet(mp / f"region={region}.parquet") if mp.is_dir() else \
        pd.read_parquet(mp, filters=[("region", "=", region)])
    m = m[(m["OID"].to_numpy() % nshards) == shard]
    lc_path = Path(args.extract) / "lightcurves" / f"region={region}.parquet"
    cols = ["source_id", "g_obs_time", "g_flux", "g_flux_error"]
    need = set(m["source_id"].tolist())
    for lst in m["neigh_ids"]:
        need.update(int(x) for x in lst)
    nulls = pd.read_parquet(Path(args.extract) / "nulls" / f"region={region}.parquet", columns=["source_id"])
    null_ids = nulls["source_id"].to_numpy()
    null_ids = null_ids[(null_ids % nshards) == shard]
    need.update(int(x) for x in null_ids)
    # read only this shard's sources (a bulge region's file holds tens of millions of transits)
    tb = pq.read_table(lc_path, columns=cols, filters=[("source_id", "in", sorted(need))]).to_pandas() if need else \
        pd.DataFrame(columns=cols)
    lc = {int(s): (g["g_obs_time"].to_numpy(float), g["g_flux"].to_numpy(float), g["g_flux_error"].to_numpy(float))
          for s, g in tb.groupby("source_id", sort=False)}
    del tb

    jobs, trials = [], []
    for row in m.itertuples(index=False):
        s = lc.get(int(row.source_id))
        if s is None:
            continue
        narrow = is_narrow(str(row.Type))
        base = dict(OID=int(row.OID), source_id=int(row.source_id), period=float(row.Period),
                    period_text=str(row.Period_text), amp=float(row.amp), narrow=narrow)
        neigh = [(int(x), lc[int(x)]) for x in row.neigh_ids if int(x) in lc]
        jobs.append(dict(base, lc=s, neigh=neigh))
        pl = plant(int(row.OID), float(row.Period))
        if pl is not None:
            kind, pp = pl
            # the planted period keeps the catalogue's relative precision
            prec = va.period_precision(str(row.Period_text)) / float(row.Period)
            digits = max(0, int(round(-np.log10(prec * pp))))
            trials.append(dict(OID=int(row.OID), source_id=int(row.source_id), kind=kind, factor=pp / float(row.Period),
                               period=pp, period_text=f"{pp:.{digits}f}", amp=float(row.amp), narrow=narrow, lc=s))
    periods = np.sort(m["Period"].to_numpy(float)) if len(m) else np.array([0.5])
    texts = m.sort_values("Period")["Period_text"].astype(str).to_numpy() if len(m) else np.array(["0.5"])
    fakes = []
    for sid in null_ids:
        s = lc.get(int(sid))
        if s is None:
            continue
        for k in range(NULL_DRAWS):
            i = int(h01("H-0029 null", int(sid), k) * len(periods))
            fakes.append(dict(OID=-1, source_id=int(sid), draw=k, period=float(periods[i]), period_text=str(texts[i]),
                              amp=np.nan, lc=s))

    with ProcessPoolExecutor(args.procs) as pool:
        res = list(pool.map(judge, jobs, chunksize=16))
        res_t = list(pool.map(judge, trials, chunksize=4))
        res_n = list(pool.map(judge, fakes, chunksize=8))
    pd.DataFrame(res).assign(region=region).to_parquet(out / "verdicts" / f"{tag}.parquet", index=False)
    pd.DataFrame(res_t).assign(region=region).to_parquet(out / "trials" / f"{tag}.parquet", index=False)
    pd.DataFrame(res_n).assign(region=region).to_parquet(out / "nullfake" / f"{tag}.parquet", index=False)
    rep = dict(task=task, code=args.code_version, n_matches=len(m), n_judged=len(res), n_trials=len(res_t),
               n_nullfake=len(res_n), s_total=time.time() - t0)
    rep_path.write_text(json.dumps(rep))
    print(json.dumps(rep), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task")
    ap.add_argument("--regions-file", help="one REGION:SHARD:NSHARDS per line; the line is BATCH_TASK_INDEX")
    ap.add_argument("--extract", required=True)
    ap.add_argument("--matches", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--code-version", default="")
    args = ap.parse_args()
    if args.task:
        tasks = [args.task]
    else:
        every = Path(args.regions_file).read_text().split()
        tasks = [every[int(os.environ.get("BATCH_TASK_INDEX", "0"))]]
    for task in tasks:
        run(task, args)


if __name__ == "__main__":
    main()
