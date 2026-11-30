"""H-0024 step 2: for every star, the transits it gained in the DR3 cycle against what its neighbours gained.

    uv run python hunts/H-0024/scripts/02_deficit.py --parts ~/oddsky-runs/h0024/parts [--workers 3]

Reads the slim per-partition tables written by infra/gcp/gaia_slim.py. Writes, under hunts/H-0024/work/:
    candidates.parquet   every star that meets the preregistered rule, with what was recorded about it
    counts.csv           per partition: stars searched, with a statistic, candidates, by magnitude and |b| bins
    ratios.csv           the histogram of ratio, by magnitude bin (so the tail can be seen, not only its end)
Per-partition results are cached in --parts/../deficit/, so the run resumes. Every constant is the preregistered one.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
K, K_MIN, RADIUS_DEG, DMAG, G_LO, G_HI = 40, 20, 0.5, 1.0, 9.0, 16.0
EXPECTED_MIN, RATIO_MAX, SHORT_MIN, SHORT_SPREADS = 6, 0.5, 4, 4.0
QUERY_K = 400          # nearest stars looked at to find K of similar magnitude
WATCH = ""             # set by --watch (the cloud task has no repository around it)


def unit(ra: np.ndarray, dec: np.ndarray) -> np.ndarray:
    r, d = np.radians(ra), np.radians(dec)
    return np.column_stack([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])


def one(path: str, out_dir: str) -> str:
    tag = Path(path).stem
    done = Path(out_dir) / f"{tag}.done"
    if done.exists():
        return tag
    d = pd.read_parquet(path)
    assert str(d.source_id.dtype) == "int64"
    rep = Path(path).parent.parent / "reports" / f"{tag}.txt"      # written by gaia_slim.py: rows_kept=N
    if rep.exists():
        kept = int(rep.read_text().split("rows_kept=")[1].split()[0])
        if kept != len(d):
            raise RuntimeError(f"{tag}: the table holds {len(d)} rows, its report says {kept}")
    xyz = unit(d.ra.to_numpy(), d.dec.to_numpy())
    g = d.phot_g_mean_mag.to_numpy()
    new = d.new_matched_transits.to_numpy(float)
    ok_nb = (d.matched_transits_removed.to_numpy() == 0) & ~d.duplicated_source.to_numpy(bool) & np.isfinite(new)
    tree = cKDTree(xyz[ok_nb])
    nb_g, nb_new = g[ok_nb], new[ok_nb]
    nb_index = np.flatnonzero(ok_nb)
    tgt = np.flatnonzero((g >= G_LO) & (g < G_HI) & np.isfinite(new))
    chord = 2 * np.sin(np.radians(RADIUS_DEG) / 2)
    expected = np.full(len(d), np.nan)
    spread = np.full(len(d), np.nan)
    n_nb = np.zeros(len(d), np.int16)
    k = min(QUERY_K, max(len(nb_g), 1))
    for s in range(0, len(tgt), 20000):
        idx = tgt[s:s + 20000]
        dist, j = tree.query(xyz[idx], k=k, distance_upper_bound=chord)
        j = np.atleast_2d(j)
        valid = j < len(nb_g)
        jj = np.where(valid, j, 0)
        valid &= np.abs(nb_g[jj] - g[idx][:, None]) < DMAG
        valid &= nb_index[jj] != idx[:, None]                    # not the star itself
        # keep the K nearest valid ones (the query returns them in order of distance)
        rank = np.cumsum(valid, axis=1)
        valid &= rank <= K
        cnt = valid.sum(axis=1)
        vals = np.where(valid, nb_new[jj], np.nan)
        with np.errstate(all="ignore"):
            med = np.nanmedian(vals, axis=1)
            mad = np.nanmedian(np.abs(vals - med[:, None]), axis=1)
        good = cnt >= K_MIN
        expected[idx[good]] = med[good]
        spread[idx[good]] = np.maximum(1.4826 * mad[good], 1.0)
        n_nb[idx] = cnt
    d["expected"], d["spread"], d["n_neighbours"] = expected, spread, n_nb
    d["ratio"] = d.new_matched_transits / d.expected
    d["short"] = d.expected - d.new_matched_transits
    searched = np.zeros(len(d), bool)
    searched[tgt] = True
    stat = searched & np.isfinite(expected)
    cand = (stat & (d.expected >= EXPECTED_MIN) & (d.ratio <= RATIO_MAX) & (d.short >= SHORT_MIN)
            & (d.short >= SHORT_SPREADS * d.spread) & (d.matched_transits_removed == 0)).to_numpy()
    c = d[cand].copy()
    if len(c):
        # a brighter star within 10 arcsec (from every star in the table, G < 16.5)
        full = cKDTree(xyz)
        near = full.query_ball_point(xyz[cand], 2 * np.sin(np.radians(10 / 3600) / 2))
        ci = np.flatnonzero(cand)
        c["brighter_within_10as"] = [bool(any(g[m] < g[i] for m in nn if m != i)) for i, nn in zip(ci, near, strict=True)]
    c.to_parquet(Path(out_dir) / f"{tag}.cand.parquet", index=False)
    # Amendment 1: every star that is short by the ratio and the count alone (no spread rule, transits removed or not),
    # with one control each: the star nearest in magnitude in the same partition that is not short and lost nothing.
    loose = (stat & (d.expected >= EXPECTED_MIN) & (d.ratio <= RATIO_MAX) & (d.short >= SHORT_MIN)).to_numpy()
    lo = d[loose].copy()
    if len(lo):
        full = cKDTree(xyz)
        li = np.flatnonzero(loose)
        near = full.query_ball_point(xyz[loose], 2 * np.sin(np.radians(10 / 3600) / 2))
        lo["brighter_within_10as"] = [bool(any(g[m] < g[i] for m in nn if m != i)) for i, nn in zip(li, near, strict=True)]
        lo["is_candidate_v1"] = cand[loose]
        pool = np.flatnonzero(stat & ~loose & (d.matched_transits_removed == 0).to_numpy() & (d.ratio > 0.8).to_numpy())
        rng = np.random.default_rng(int(d.source_id.iloc[0]) % (2 ** 32))
        pool = pool[rng.permutation(len(pool))]
        order = np.argsort(g[pool], kind="stable")
        pg, pidx = g[pool][order], pool[order]
        taken = np.zeros(len(pidx), bool)
        picks = []
        for gi in g[li]:
            if not len(pidx) or taken.all():
                break
            j = int(np.clip(np.searchsorted(pg, gi), 0, len(pg) - 1))
            while taken[j]:
                j = (j + 1) % len(pg)
            taken[j] = True
            picks.append(pidx[j])
        d.iloc[picks].to_parquet(Path(out_dir) / f"{tag}.ctl.parquet", index=False)
    lo.to_parquet(Path(out_dir) / f"{tag}.loose.parquet", index=False)
    watch_f = Path(WATCH) if WATCH else HERE / "work" / "watch_ids.csv"
    if watch_f.exists():      # stars whose statistic is wanted whatever it is (T1, T3)
        w = pd.read_csv(watch_f, dtype={"source_id": "int64"})
        d.assign(is_candidate=cand)[d.source_id.isin(w.source_id).to_numpy()].to_parquet(Path(out_dir) / f"{tag}.watch.parquet", index=False)
    # denominators and the shape of the tail
    gbin = np.floor(g).astype(int)
    absb = np.abs(d.b.to_numpy())
    bbin = np.select([absb < 10, absb < 20], ["b00", "b10"], "b20")
    cnt = (pd.DataFrame({"g": gbin, "b": bbin, "searched": searched, "stat": stat,
                         "eligible": stat & (d.expected >= EXPECTED_MIN).to_numpy() & (d.matched_transits_removed == 0).to_numpy(),
                         "cand": cand, "removed": searched & (d.matched_transits_removed > 0).to_numpy(),
                         "dup": searched & d.duplicated_source.to_numpy(bool)})
           .groupby(["g", "b"])[["searched", "stat", "eligible", "cand", "removed", "dup"]].sum().reset_index())
    cnt.insert(0, "part", tag)
    cnt.to_csv(Path(out_dir) / f"{tag}.counts.csv", index=False)
    el = stat & (d.expected >= EXPECTED_MIN).to_numpy() & (d.matched_transits_removed == 0).to_numpy()
    h = (pd.DataFrame({"g": gbin[el], "r": np.clip(np.floor(d.ratio.to_numpy()[el] / 0.05) * 0.05, 0, 2.0).round(2)})
         .groupby(["g", "r"]).size().rename("n").reset_index())
    h.to_csv(Path(out_dir) / f"{tag}.ratios.csv", index=False)
    done.write_text("ok\n")
    return tag


def main() -> None:
    global WATCH
    import os

    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out-dir", help="where per-partition results go (default: beside --parts)")
    ap.add_argument("--watch", default="", help="path of watch_ids.csv when not run from the repository")
    ap.add_argument("--per-task", type=int, default=0, help="cloud mode: this task does a slice chosen by BATCH_TASK_INDEX")
    ap.add_argument("--collect", action="store_true", help="only gather per-partition results into hunts/H-0024/work")
    a = ap.parse_args()
    WATCH = a.watch
    parts = sorted(Path(a.parts).expanduser().glob("*.parquet"))
    out_dir = Path(a.out_dir).expanduser() if a.out_dir else Path(a.parts).expanduser().parent / "deficit"
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.per_task:
        i = int(os.environ.get("BATCH_TASK_INDEX", "0"))
        for f in parts[i * a.per_task:(i + 1) * a.per_task]:
            print(one(str(f), str(out_dir)), flush=True)
        return
    if not a.collect:
        with ProcessPoolExecutor(a.workers) as ex:
            for k, tag in enumerate(ex.map(one, map(str, parts), [str(out_dir)] * len(parts), chunksize=4)):
                if k % 100 == 0:
                    print(k, tag, flush=True)
    n_done = len(list(out_dir.glob("*.done")))
    work = HERE / "work"
    work.mkdir(exist_ok=True)
    cands = [pd.read_parquet(f) for f in sorted(out_dir.glob("*.cand.parquet"))]
    c = pd.concat([x for x in cands if len(x)], ignore_index=True)
    assert str(c.source_id.dtype) == "int64"
    c.to_parquet(work / "candidates.parquet", index=False)
    for kind in ("loose", "ctl"):
        got = [pd.read_parquet(f) for f in sorted(out_dir.glob(f"*.{kind}.parquet"))]
        got = [x for x in got if len(x)]
        if got:
            pd.concat(got, ignore_index=True).to_parquet(work / f"{kind}.parquet", index=False)
    watch = [pd.read_parquet(f) for f in sorted(out_dir.glob("*.watch.parquet"))]
    watch = [x for x in watch if len(x)]
    if watch:
        pd.concat(watch, ignore_index=True).to_parquet(work / "watch.parquet", index=False)
    cnt = pd.concat([pd.read_csv(f) for f in sorted(out_dir.glob("*.counts.csv"))])
    cnt.groupby(["g", "b"])[["searched", "stat", "eligible", "cand", "removed", "dup"]].sum().reset_index().to_csv(work / "counts.csv", index=False)
    h = pd.concat([pd.read_csv(f) for f in sorted(out_dir.glob("*.ratios.csv"))])
    h.groupby(["g", "r"]).n.sum().reset_index().to_csv(work / "ratios.csv", index=False)
    print(f"{n_done} partitions done, {int(cnt.searched.sum()):,} stars searched, {int(cnt.eligible.sum()):,} eligible, {len(c):,} candidates")


if __name__ == "__main__":
    main()
