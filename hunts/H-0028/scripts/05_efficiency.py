"""H-0028 step 5: the efficiency map from the injections of a pass over the slice (prediction document, section 6).

    python hunts/H-0028/scripts/05_efficiency.py ~/oddsky-runs/h0028/slice_b slice_b

Columns: `found` = a candidate overlapping the injected interval; `found_weak` = that, and no fail in the in-search
checks (what a weak event needs before outside confirmation); `found_weak_dark` = that, measured dark, tier M or X;
`found_after_checks` = significant in Gaia alone by amendments A4 and A9 (isolated, 4 event visits, shuffle_p <= 0.02).
Intervals are 68%, from a bootstrap over stars (a star's draws stay together). Cells with under 200 trials are marked
empty. Writes work/<run>_efficiency.csv (every cell of every cut), work/<run>_efficiency_summary.json and
work/<run>_efficiency.png.
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUNT.parents[1] / "src"))
from oddsky.sky import gaia_dark as gd  # noqa: E402

MAG_EDGES = [0, 13, 15, 17, 18, 19, 20, 30]
MAG_NAMES = ["<13", "13-15", "15-17", "17-18", "18-19", "19-20", ">20"]
MIN_TRIALS, N_BOOT = 200, 200


def galactic_b(source_id: np.ndarray) -> np.ndarray:
    from astropy import units as u
    from astropy.coordinates import SkyCoord
    ra, dec = gd.cell_radec(source_id)
    return SkyCoord(ra * u.deg, dec * u.deg).galactic.b.deg


def table(tr: pd.DataFrame, by: list[str], rng: np.random.Generator) -> pd.DataFrame:
    tr = tr.dropna(subset=by)        # a star whose bright level or cell could not be binned is in no cell
    g = tr.groupby(by, observed=True)
    out = g.agg(trials=("recovered", "size"), stars=("source_id", "nunique"), found=("recovered", "mean"),
                found_weak=("found_weak", "mean"), found_weak_dark=("weak_dark", "mean"),
                found_after_checks=("ok", "mean"), closed=("ok_closed", "mean"), dark=("ok_dark", "mean")).reset_index()
    ids = tr.source_id.to_numpy()
    uniq, inv = np.unique(ids, return_inverse=True)
    key = g.ngroup().to_numpy().astype(np.int64)
    n_cells = int(key.max()) + 1
    boots = np.empty((N_BOOT, n_cells))
    ok = tr.ok.to_numpy(float)
    for b in range(N_BOOT):
        w = np.bincount(rng.integers(0, len(uniq), len(uniq)), minlength=len(uniq))[inv]
        boots[b] = np.bincount(key, weights=w * ok, minlength=n_cells) / np.maximum(np.bincount(key, weights=w, minlength=n_cells), 1)
    out["lo"], out["hi"] = np.percentile(boots, 16, axis=0), np.percentile(boots, 84, axis=0)
    out["empty"] = out.trials < MIN_TRIALS
    return out


def main(root: str, run: str) -> None:
    tr = pd.concat([pd.read_parquet(p) for p in sorted(glob.glob(f"{root}/trials/*.parquet"))], ignore_index=True)
    for c in ("k_fail", "closed"):
        tr[c] = tr[c].fillna(False).astype(bool)
    tr["ok"] = tr.recovered & ~tr.k_fail & (tr.shuffle_p <= 0.02 if "shuffle_p" in tr else True)
    tr["found_weak"] = tr.recovered & ~tr.k_fail
    if "significant" in tr:      # amendments A4 and A9
        tr["ok"] = tr.significant.fillna(False).astype(bool)
        # A9: a star that fails the 8% loss rule may not lean on absences. The trial rows do not store the event's
        # own loss; the star's share of absent scans before injection (sample_stars) stands in for it.
        ss = pd.concat([pd.read_parquet(p, columns=["source_id", "n_expected", "n_absent"]) for p in sorted(glob.glob(f"{root}/sample_stars/*.parquet"))],
                       ignore_index=True).drop_duplicates("source_id").set_index("source_id")
        lossy = (ss.n_absent / ss.n_expected.clip(lower=1)) > 0.08
        tr["ok"] &= ~(tr.source_id.map(lossy).fillna(False).astype(bool) & (tr.n_absent.fillna(0) > 0))
    tr["weak_dark"] = tr.found_weak & (tr.depth_class == "dark") & tr.tier.isin(["M", "X"])
    tr["ok_closed"] = tr.ok & tr.closed
    tr["ok_dark"] = tr.ok & (tr.depth_class == "dark")
    tr["mag"] = pd.cut(tr.gmag, MAG_EDGES, labels=MAG_NAMES)
    tr["abs_b"] = pd.cut(np.abs(galactic_b(tr.source_id.to_numpy())), [0, 5, 15, 90], labels=["<5", "5-15", ">15"], include_lowest=True)
    tr["visits"] = pd.qcut(tr.n_visits, 3, labels=["few", "middle", "many"], duplicates="drop")
    tr["crowding"] = pd.qcut(tr.n_cell12.rank(method="first"), 3, labels=["sparse", "middle", "dense"])
    rng = np.random.default_rng(28)
    cuts = {"all": ["residual", "duration"], "by_mag": ["mag", "residual", "duration"], "by_b": ["abs_b", "residual", "duration"],
            "by_visits": ["visits", "residual", "duration"], "by_crowding": ["crowding", "residual", "duration"],
            "by_region": ["region", "residual", "duration"], "by_mag_b": ["mag", "abs_b", "residual", "duration"]}
    parts = []
    for name, by in cuts.items():
        t = table(tr, by, rng)
        t.insert(0, "cut", name)
        parts.append(t)
    eff = pd.concat(parts, ignore_index=True)
    eff.to_csv(HUNT / "work" / f"{run}_efficiency.csv", index=False, float_format="%.4f")

    ref = tr[(tr.residual == 0.03) & (tr.duration == 100)]
    null = tr[tr.residual == 0.30]
    rec = tr[tr.recovered & (tr.residual < 0.30)]
    migration = pd.crosstab(pd.cut(rec.residual, [0, 0.10, 0.25], labels=["injected dark", "injected deep"]), rec.depth_class)
    summary = dict(
        run=run, trials=int(len(tr)), stars=int(tr.source_id.nunique()),
        reference_event=dict(residual=0.03, duration=100, trials=int(len(ref)), found=float(ref.recovered.mean()),
                             found_after_checks=float(ref.ok.mean()), found_weak=float(ref.found_weak.mean()),
                             weak_by_mag={k: round(float(v.found_weak.mean()), 4) for k, v in ref.groupby("mag", observed=True)},
                             by_mag={k: dict(trials=int(len(v)), found_after_checks=float(v.ok.mean()))
                                     for k, v in ref.groupby("mag", observed=True)},
                             bright_high_latitude=(lambda x: dict(trials=int(len(x)), found_after_checks=float(x.ok.mean()) if len(x) else None))(
                                 ref[(ref.gmag < 17) & (ref.abs_b == ">15")])),
        null_row=dict(trials=int(len(null)), found=float(null.recovered.mean()),
                      worst_mag_cell=float(null.groupby("mag", observed=True).recovered.mean().max()),
                      f7_failed=bool((null.groupby("mag", observed=True).recovered.agg(["mean", "size"]).query("size >= 200")["mean"] > 0.02).any())),
        lost_to_checks={k: int((tr.recovered & (tr[k] == "fail")).sum()) for k in ("k1", "k2", "k3", "k4", "k10") if k in tr},
        lost_to_shuffle=int((tr.recovered & ~tr.k_fail & (tr.shuffle_p > 0.02)).sum()) if "shuffle_p" in tr else None,
        found_by_tier={k: int(v) for k, v in tr[tr.ok].tier.value_counts().items()},
        reference_by_mag_and_tier={f"{m}|{k}": int(v) for (m, k), v in ref[ref.ok].groupby(["mag", "tier"], observed=True).size().items()},
        recovered=int(tr.recovered.sum()), tiers={k: int(v) for k, v in tr[tr.recovered].tier.value_counts().items()},
        all_transits_deleted_share=float(((tr.n_dimmed > 0) & (tr.n_deleted == tr.n_dimmed)).mean()),
        depth_class_migration={str(i): {str(c): int(migration.loc[i, c]) for c in migration.columns} for i in migration.index},
        min_trials_per_cell=MIN_TRIALS)
    (HUNT / "work" / f"{run}_efficiency_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    mags = [m for m in MAG_NAMES if (tr.mag == m).sum() >= MIN_TRIALS]
    fig, axes = plt.subplots(1, len(mags) + 1, figsize=(3.1 * (len(mags) + 1), 3.6), sharey=True)
    axes = np.atleast_1d(axes)
    panels = [("all stars", eff[eff.cut == "all"])] + [(f"G {m}", eff[(eff.cut == "by_mag") & (eff.mag == m)]) for m in mags]
    for ax, (title, t) in zip(axes, panels, strict=True):
        grid = t.pivot(index="residual", columns="duration", values="found_weak" if "found_weak" in t else "found_after_checks").sort_index(ascending=False)
        small = t.pivot(index="residual", columns="duration", values="empty").sort_index(ascending=False)
        im = ax.imshow(grid.to_numpy(float), vmin=0, vmax=1, cmap="viridis", aspect="auto")
        for i in range(grid.shape[0]):
            for j in range(grid.shape[1]):
                v = grid.iat[i, j]
                ax.text(j, i, "·" if small.iat[i, j] else f"{v:.2f}", ha="center", va="center", fontsize=7,
                        color="white" if v < 0.6 else "black")
        ax.set_xticks(range(grid.shape[1]), [f"{int(d)}" for d in grid.columns], fontsize=7)
        ax.set_yticks(range(grid.shape[0]), [f"{100 * r:g}%" for r in grid.index], fontsize=7)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("duration (days)", fontsize=8)
    axes[0].set_ylabel("light remaining", fontsize=8)
    fig.colorbar(im, ax=list(axes), fraction=0.012, pad=0.01, label="share of injected events found")
    fig.suptitle(f"H-0028 {run}: share of injected events that come back as candidates passing the in-search checks "
                 f"(what an event needs before an outside survey is asked; · = under {MIN_TRIALS} trials)", fontsize=9)
    fig.savefig(HUNT / "work" / f"{run}_efficiency.png", dpi=140, bbox_inches="tight")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
