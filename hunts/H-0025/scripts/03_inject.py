"""Efficiency of the H-0025 search by injection into the real frames of the 1-in-500 sample of searched stars.

    uv run python hunts/H-0025/scripts/03_inject.py [--run ~/oddsky-runs/h0025/sky5fade] [--per-cell 1000]

Writes work/injection_trials.parquet (one row per trial), work/efficiency.csv (duration x depth x law),
work/efficiency_by_mag.csv (the same, split by baseline W1), work/efficiency_channels.csv and
work/injection_summary.json (the depth-zero false alarms among them). Seeded: the same run gives the same tables.
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

from oddsky.analysis import injection as inj
from oddsky.sky import neowise_fade as nf

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
DURATIONS = [10, 20, 50, 100, 200, 400, 700, 1000]
DEPTHS = [0.5, 1.0, 2.0, 3.0, 4.5, 6.0]
CHROMA = [1.0, 0.5]
SEED = 25
BATCH = 4000


def load(run):
    stars = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{run}/stars/*.parquet"))], ignore_index=True)
    stars = stars[stars["sample"]].sort_values("cntr").reset_index(drop=True)
    want = set(stars.cntr)
    parts = []
    for f in sorted(glob.glob(f"{run}/frames/*.parquet")):
        d = pd.read_parquet(f)
        d = d[d.cntr.isin(want)]
        if len(d):
            parts.append(d)
    frames = pd.concat(parts, ignore_index=True).sort_values(["cntr", "mjd"], kind="mergesort", ignore_index=True)
    n_ep = int(max(stars.expected.str.len().max(), frames.ep.max() + 1))
    expected = np.zeros((len(stars), n_ep), dtype=bool)
    for i, s in enumerate(stars.expected):
        expected[i, :len(s)] = np.frombuffer(s.encode(), dtype="S1") == b"1"
    cn = frames.cntr.to_numpy()
    starts = np.searchsorted(cn, stars.cntr.to_numpy(), side="left")
    counts = np.searchsorted(cn, stars.cntr.to_numpy(), side="right") - starts
    return stars, frames.drop(columns=["cntr", "pixel"]), starts, counts, expected


def run_trials(frames, starts, counts, expected, multi, trials, rng):
    out = []
    for a in range(0, len(trials), BATCH):
        t = trials.iloc[a:a + BATCH].reset_index(drop=True)
        d = inj.neowise_trials(frames, starts, counts, expected, multi, t, rng)
        out.append(pd.concat([t, d[["parent", "event", "n_down", "n_dark", "n_other", "n_quiet", "depth1", "depth2"]]], axis=1))
    return pd.concat(out, ignore_index=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=os.path.expanduser("~/oddsky-runs/h0025/sky5fade"))
    ap.add_argument("--per-cell", type=int, default=1000)
    ap.add_argument("--out", default=WORK)
    a = ap.parse_args()
    stars, frames, starts, counts, expected = load(a.run)
    multi = stars.multi_frac.to_numpy()
    rng = np.random.default_rng(SEED)
    n = len(stars)
    # depth zero: every sample star as observed, through the same function
    null = pd.DataFrame({"star": np.arange(n), "t_mid": 58000.0, "duration": 100.0, "depth": 0.0, "chroma": 1.0})
    r0 = run_trials(frames, starts, counts, expected, multi, null, rng)
    grid = [(d, z, c) for d in DURATIONS for z in DEPTHS for c in CHROMA]
    g = np.repeat(np.arange(len(grid)), a.per_cell)
    trials = pd.DataFrame({"star": rng.integers(0, n, g.size), "t_mid": rng.uniform(nf.SURVEY_START, nf.SURVEY_END, g.size),
                           "duration": np.array([x[0] for x in grid], dtype="float64")[g],
                           "depth": np.array([x[1] for x in grid])[g], "chroma": np.array([x[2] for x in grid])[g]})
    r = run_trials(frames, starts, counts, expected, multi, trials, rng)
    r["cntr"] = stars.cntr.to_numpy()[r.star]
    r["base1"] = stars.base1.to_numpy()[r.star]
    r["was_event"] = stars.event.to_numpy()[r.star]
    r["recovered"] = r.event
    r["w1bin"] = pd.cut(r.base1, [8, 10, 12, 13.5], labels=["8-10", "10-12", "12-13.5"])
    r["channel"] = np.where(~r.event, "none", np.where(r.n_down == 0, "dark", np.where(r.n_dark == 0, "down", "both")))
    r.to_parquet(os.path.join(a.out, "injection_trials.parquet"), index=False)
    inj.recovery(r, ["chroma", "duration", "depth"]).to_csv(os.path.join(a.out, "efficiency.csv"), index=False)
    inj.recovery(r, ["chroma", "w1bin", "duration", "depth"]).to_csv(os.path.join(a.out, "efficiency_by_mag.csv"), index=False)
    ch = r.groupby(["chroma", "depth", "channel"]).size().unstack(fill_value=0).reset_index()
    ch.to_csv(os.path.join(a.out, "efficiency_channels.csv"), index=False)
    lo, hi = inj.binomial_interval(int(r0.event.sum()), n, 0.90)
    summ = {"sample_stars": n, "frames": int(len(frames)), "trials": int(len(r)), "per_cell": a.per_cell, "seed": SEED,
            "depth_zero_events": int(r0.event.sum()), "depth_zero_parent": int(r0.parent.sum()),
            "depth_zero_rate_90": [float(lo), float(hi)],
            "depth_zero_matches_run": bool((r0.event.to_numpy() == stars.event.to_numpy()).all()),
            "parent_matches_run": bool((r0.parent.to_numpy() == stars.parent.to_numpy()).all()),
            "overall_recovered": float(r.recovered.mean())}
    with open(os.path.join(a.out, "injection_summary.json"), "w") as fh:
        json.dump(summ, fh, indent=1)
    print(json.dumps(summ, indent=1))
    e = pd.read_csv(os.path.join(a.out, "efficiency.csv"))
    for c in CHROMA:
        print("chroma", c)
        print(e[e.chroma == c].pivot(index="duration", columns="depth", values="eff").round(3).to_string())


if __name__ == "__main__":
    main()
