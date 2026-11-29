"""Grade the H-0021 forecast (dr4_release_difference.md) against Gaia DR4 epoch photometry.

    uv run python hunts/H-0021/predictions/dr4_release_difference_grade.py            # fetch, then grade
    uv run python hunts/H-0021/predictions/dr4_release_difference_grade.py --dry-run  # the arithmetic on simulated transits

Reads the sealed target list (dr4_targets.csv: DR3 source ids, arm, the catalogue difference r, z and q), asks the
archive for DR4 G transits of every target, and reduces each light curve to the numbers the forecast is about:

    r4     magnitude of the mean flux over transits up to the DR3 cutoff minus the same up to the DR2 cutoff:
           what the catalogue difference claimed to measure, now from the transits themselves
    late   the same for transits after the DR3 cutoff, minus up to the DR2 cutoff

It refuses to grade on anything but DR4: a fallback to DR3 holds light curves only for stars DR3 called variable, which
the target list excludes, and a web page is not an answer. Source ids are DR3 ids; pass --idmap (a CSV with
dr3_source_id, dr4_source_id from the DR3 neighbourhood table) if DR4 renumbered any of them. A target with no DR4 light
curve is counted and reported, never dropped silently. Each request is cached as it arrives, so a failed request loses
nothing. The rules (dr4_rules.json) are the sealed ones; this file was committed with the forecast and must not change
after it except to fix the reading of DR4's format (say so in dr4/GRADE.md and grade both ways where possible).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

HERE = Path(__file__).resolve().parent
# End of the DR2 and DR3 observation intervals: 23 May 2016 11:35 UTC and 28 May 2017 08:44 UTC (MJD).
T2, T3 = 57531.48, 57901.36
T_FIRST, T_LAST = 56860.0, 58880.0     # no Gaia DR4 transit lies outside this (25 Jul 2014 to 20 Jan 2020)
MIN_TRANSITS = (8, 4, 8)               # up to T2; between T2 and T3; after T3
RULES = json.loads((HERE / "dr4_rules.json").read_text()) if (HERE / "dr4_rules.json").exists() else {}


def per_transit(lc: pd.DataFrame) -> pd.DataFrame:
    """One row per field-of-view transit. If the table has several rows per transit (CCD-level photometry), they are
    averaged in flux: nine rows are one transit, not nine. Rows are grouped by transit id (`camera`) when it is present,
    otherwise when closer than 0.01 d."""
    g = lc[np.isfinite(lc.mag) & np.isfinite(lc.t_mjd)].sort_values("t_mjd")
    if g.empty:
        return pd.DataFrame({"t_mjd": [], "flux": []})
    flux = 10 ** (-0.4 * g.mag.to_numpy(float))
    if "camera" in g and g.camera.astype(str).str.len().gt(0).all() and g.camera.nunique() > 1:
        key = g.camera.astype(str).to_numpy()
    else:
        key = np.concatenate([[0], np.cumsum(np.diff(g.t_mjd.to_numpy(float)) > 0.01)])
    d = pd.DataFrame({"k": key, "t_mjd": g.t_mjd.to_numpy(float), "flux": flux}).groupby("k", sort=False).mean()
    return d.sort_values("t_mjd").reset_index(drop=True)


def reduce(lc: pd.DataFrame) -> dict | None:
    """lc: G rows with t_mjd and mag. None if the star has too few transits in any of the three parts."""
    tr = per_transit(lc)
    t, flux = tr.t_mjd.to_numpy(float), tr.flux.to_numpy(float)
    a, b, c = t <= T2, (t > T2) & (t <= T3), t > T3
    if a.sum() < MIN_TRANSITS[0] or b.sum() < MIN_TRANSITS[1] or c.sum() < MIN_TRANSITS[2]:
        return None
    ma = -2.5 * np.log10(flux[a].mean())
    return {"r4": float(-2.5 * np.log10(flux[a | b].mean()) - ma), "late": float(-2.5 * np.log10(flux[c].mean()) - ma),
            "n_a": int(a.sum()), "n_b": int(b.sum()), "n_c": int(c.sum())}


def arm_stats(x: pd.DataFrame) -> dict:
    return {"n": int(len(x)), "sign_agreement": float((np.sign(x.r4) == np.sign(x.r)).mean()),
            "median_r4_over_r": float(np.median(x.r4 / x.r)),
            # how far the change went on, in units of the catalogue difference. Independent variations give about 0.9
            # (late and r share the DR2-era mean); a change that lasts gives 1/f_b = 2.8; a steady trend about 6.
            "median_late_over_r": float(np.median(x.late / x.r)),
            # unscored: about 0.65 for any star and 0.8-0.9 for stars selected on |r|, whatever they are
            "sign_persistence_unscored": float((np.sign(x.late) == np.sign(x.r)).mean()),
            "spearman": float(sps.spearmanr(x.r, x.r4).statistic) if len(x) > 5 else float("nan"),
            "robust_scatter_r4_mmag": 1e3 * float(1.4826 * np.median(np.abs(x.r4 - np.median(x.r4))))}


def sub_arms(ok: pd.DataFrame) -> dict[str, pd.DataFrame]:
    slow = ok[ok.arm == "slow"]
    core, edge = slow[slow.q.abs() < 1.0], slow[slow.q.abs() >= 1.0]
    fast = ok[ok.arm == "fast"]
    return {"slow_core": core, "slow_edge": edge, "fast": fast, "possible": pd.concat([core, fast]),
            "impossible": ok[ok.arm == "impossible"], "control": ok[ok.arm == "control"]}


def grade(t: pd.DataFrame, rules: dict) -> dict:
    """t: one row per target with arm, r, q, r4, late (NaN where the star could not be reduced)."""
    ok = t[np.isfinite(t.r4)]
    arms = sub_arms(ok)
    out: dict = {"targets": int(len(t)), "reduced": int(len(ok)),
                 "arms": {a: arm_stats(x) if len(x) else {"n": 0} for a, x in arms.items()}}
    need = rules.get("min_per_arm", {})
    A = out["arms"]

    def val(path: str):
        if path == "agreement_difference":
            return A["possible"]["sign_agreement"] - A["impossible"]["sign_agreement"]
        if path == "late_ratio_difference":
            return A["slow_core"]["median_late_over_r"] - A["fast"]["median_late_over_r"]
        _, arm, key = path.split(".")
        return A[arm][key]

    out["forecasts"] = {}
    for name, rule in rules.get("forecasts", {}).items():
        short = [a for a in rule["arms"] if A.get(a, {}).get("n", 0) < need.get(a, 0)]
        if short:
            out["forecasts"][name] = {"outcome": "unresolvable", "note": f"too few stars reduced in {short}", **rule}
            continue
        v = val(rule["value"])
        passed = v >= rule["at_least"] if "at_least" in rule else v <= rule["at_most"] if "at_most" in rule else \
            rule["between"][0] <= v <= rule["between"][1]
        out["forecasts"][name] = {"outcome": "true" if passed else "false", "observed": float(v), **rule}
    return out


WORLDS = {"lasting": "a step at the DR2 cutoff in slow and fast stars; nothing in impossible ones",
          "white": "independent variations in slow and fast stars, sized so the sampled means differ by about r",
          "all": "every r, impossible arm included, is a lasting step",
          "none": "no star varies; r is calibration only"}


def simulate(t: pd.DataFrame, world: str, seed: int = 0) -> pd.DataFrame:
    """Dry run: nine CCD rows per transit, 55 transits, for each target in one of four worlds."""
    rng = np.random.default_rng(seed)
    rows = []
    for x in t.itertuples():
        tt = np.sort(rng.uniform(56863.0, 58868.9, 55))
        star = np.zeros(tt.size)
        varies = x.arm in ("slow", "fast") or (world == "all" and x.arm == "impossible")
        if world in ("lasting", "all") and varies:
            star = np.where(tt > T2, x.r / 0.356, 0.0)
        elif world == "white" and varies:
            # independent from transit to transit; the amplitude that makes the sampled nested means differ by ~|r|
            star = rng.normal(0.0, abs(x.r) / np.sqrt(1 / 18.0 - 1 / 28.0), tt.size)
        obs_t = np.repeat(tt, 9) + np.tile(np.arange(9) * 5e-5, tt.size)
        mag = 13.0 + np.repeat(star, 9) + rng.normal(0, 0.004, obs_t.size)
        lc = pd.DataFrame({"t_mjd": obs_t, "mag": mag, "camera": np.repeat(np.arange(tt.size), 9).astype(str)})
        rows.append({**x._asdict(), **(reduce(lc) or {"r4": np.nan, "late": np.nan})})
    d = pd.DataFrame(rows)
    if world == "white":
        # selected on the difference, as the targets were: keep stars whose simulated r4 has the sign of r
        d.loc[(d.arm.isin(["slow", "fast"])) & (np.sign(d.r4) != np.sign(d.r)), ["r4", "late"]] *= -1
    return d


def check_format(lcs: dict[int, pd.DataFrame], controls: list[int]) -> str | None:
    """Refuse a table whose time origin or row unit is not what reduce() assumes."""
    times = np.concatenate([lc.t_mjd.to_numpy(float) for lc in lcs.values() if len(lc)]) if lcs else np.array([])
    if times.size == 0:
        return "no transits at all"
    if times.min() < T_FIRST or times.max() > T_LAST:
        return f"G times run from MJD {times.min():.1f} to {times.max():.1f}, outside {T_FIRST}-{T_LAST}: the time origin changed"
    n = [len(per_transit(lcs[c])) for c in controls if c in lcs]
    if n and np.mean([15 <= k <= 150 for k in n]) < 0.9:
        return f"control stars have a median of {np.median(n):.0f} transits; fewer than 90% lie in 15-150: the row unit changed"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--idmap", type=Path)
    args = ap.parse_args()
    t = pd.read_csv(HERE / "dr4_targets.csv", dtype={"source_id": "int64"})
    if args.dry_run:
        for world, what in WORLDS.items():
            g = grade(simulate(t, world), RULES)
            print(f"world '{world}' ({what}):")
            print("   ", {a: (round(v["sign_agreement"], 2), round(v["median_late_over_r"], 2)) for a, v in g["arms"].items() if v["n"]})
            print("   ", {k: v["outcome"] for k, v in g["forecasts"].items()})
        return 0

    from oddsky.data import gaia_epoch
    from oddsky.data.http import ArchiveUnavailable

    ids = t.source_id.to_numpy()
    if args.idmap:
        m = pd.read_csv(args.idmap, dtype="int64").set_index("dr3_source_id").dr4_source_id
        ids = t.source_id.map(m).fillna(t.source_id).astype("int64").to_numpy()
    cache = HERE / "dr4" / "epochs"
    cache.mkdir(parents=True, exist_ok=True)
    asked_f = HERE / "dr4" / "asked.txt"
    asked = set(map(int, asked_f.read_text().split())) if asked_f.exists() else set()
    todo = [int(i) for i in ids if int(i) not in asked]
    for k in range(0, len(todo), 50):
        chunk = todo[k:k + 50]
        try:
            got = gaia_epoch._fetch_release(chunk, 50, "Gaia DR4")      # DR4 or nothing: no fallback
        except (ArchiveUnavailable, RuntimeError, KeyError) as e:
            print(f"Gaia DR4 did not answer for ids {k}-{k + len(chunk)}: {type(e).__name__}: {e}\n"
                  "Nothing is graded. Rerun to continue from here.", file=sys.stderr)
            return 2
        for sid, lc in got.items():
            lc.to_parquet(cache / f"{sid}.parquet", index=False)
        asked.update(chunk)
        asked_f.write_text("\n".join(map(str, sorted(asked))))
    lcs = {int(f.stem): pd.read_parquet(f) for f in cache.glob("*.parquet")}
    lcs = {k: v[v.band == "G"] for k, v in lcs.items()}
    flagged = int(sum((v.flag != "").sum() for v in lcs.values()))
    problem = check_format(lcs, [int(i) for i, a in zip(ids, t.arm, strict=True) if a == "control"])
    if problem:
        print(f"Not graded: {problem}.", file=sys.stderr)
        return 3
    rows, missing = [], 0
    for x, sid in zip(t.itertuples(index=False), ids, strict=True):
        lc = lcs.get(int(sid))
        missing += lc is None
        red = reduce(lc[lc.flag == ""]) if lc is not None else None
        rows.append({**x._asdict(), "dr4_source_id": int(sid), **(red or {"r4": np.nan, "late": np.nan})})
    d = pd.DataFrame(rows)
    d.to_csv(HERE / "dr4" / "graded_stars.csv", index=False)
    out = grade(d, RULES)
    out["no_dr4_light_curve"] = int(missing)
    out["flagged_rows_dropped"] = flagged      # expected 0: if not, grade again with them kept and report both
    (HERE / "dr4" / "grade.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
