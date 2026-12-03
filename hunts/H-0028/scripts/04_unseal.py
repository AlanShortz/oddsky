"""H-0028 step 4: reveal the planted events of the first pass over the slice and score them (failure F2).

    python hunts/H-0028/scripts/04_unseal.py ~/oddsky-runs/h0028/slice_a ~/oddsky-runs/h0028/sealed/slice_a SALT_FILE

Checks the salt against the sha256 printed in the prediction document, recomputes which stars were planted from the
salt alone, and compares with what the task wrote to the sealed directory. A plant is recovered if a candidate block
that passes K1 to K4 overlaps its interval. The prediction for each plant is the recovered share of the injections
made in the same pass with the same loss rule (--inject-model plant), in the same cell of residual flux, duration
and bright level. Writes work/plants.csv, work/plants_summary.json and work/planted_ids.txt (to purge them).
"""

from __future__ import annotations

import glob
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
SALT_SHA256 = "305894e8b53e95cc2249bca18410e660cb806a00496da375b4e073ca0913fd6f"
sys.path.insert(0, str(HUNT.parents[1] / "src"))
from oddsky.sky import gaia_dark as gd  # noqa: E402

RES_EDGES = [0, 0.005, 0.016, 0.05, 0.127, 1]          # between the grid's residuals, in the logarithm
DUR_EDGES = [0, 14, 32, 71, 141, 283, 566, 1e9]
MAG_EDGES = [0, 15, 17, 18, 19, 20, 30]


def load(pattern: str) -> pd.DataFrame:
    parts = [pd.read_parquet(p) for p in sorted(glob.glob(pattern))]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def cell(df: pd.DataFrame) -> pd.Series:
    return (pd.cut(df.residual, RES_EDGES, labels=False).astype(str) + "|" + pd.cut(df.duration, DUR_EDGES, labels=False).astype(str)
            + "|" + pd.cut(df.gmag, MAG_EDGES, labels=False).astype(str))


def main(run: str, sealed: str, salt_file: str) -> None:
    salt = Path(salt_file).read_text().strip()
    digest = hashlib.sha256(salt.encode()).hexdigest()
    if digest != SALT_SHA256:
        raise SystemExit(f"salt does not match the prediction document: {digest}")
    plants = load(f"{sealed}/plants/*.parquet")
    for sid, tm in zip(plants.source_id, plants.t_mid, strict=True):
        ev = gd.plant_event(salt, int(sid))
        assert ev is not None and abs(ev["t_mid"] - tm) < 1e-6, f"{sid}: the sealed record does not follow from the salt"
    bl = load(f"{run}/blocks/*.parquet")
    good = bl[bl.candidate & ~bl.k_fail]
    rows = []
    for p in plants.itertuples():
        t0, t1 = p.t_mid - p.duration / 2, p.t_mid + p.duration / 2
        mine = bl[bl.source_id == p.source_id]
        hit = good[(good.source_id == p.source_id) & (good.t_first <= t1) & (good.t_last >= t0)]
        cand = mine[mine.candidate & (mine.t_first <= t1) & (mine.t_last >= t0)]
        rows.append(dict(source_id=p.source_id, region=p.region, gmag=p.gmag, t_mid=p.t_mid, duration=p.duration,
                         residual=p.residual, n_dimmed=p.n_dimmed, n_deleted=p.n_deleted, candidate=bool(len(cand)),
                         recovered=bool(len(hit)), tier=hit.tier.iloc[0] if len(hit) else "",
                         depth=float(hit.depth.iloc[0]) if len(hit) else np.nan,
                         closed=bool(hit.closed.iloc[0]) if len(hit) else False))
    out = pd.DataFrame(rows)
    tr = load(f"{run}/trials/*.parquet")
    tr["ok"] = tr.recovered & ~tr.k_fail.fillna(False).astype(bool)
    eff = tr.assign(cell=cell(tr)).groupby("cell").ok.agg(["mean", "size"])
    out["cell"] = cell(out)
    out["predicted"] = out.cell.map(eff["mean"])
    out["cell_trials"] = out.cell.map(eff["size"]).fillna(0).astype(int)
    use = out[out.cell_trials >= 30]
    rng = np.random.default_rng(28)
    sims = (rng.random((20000, len(use))) < use.predicted.to_numpy()).sum(axis=1)
    observed = int(use.recovered.sum())
    summary = dict(salt_sha256=digest, planted=int(len(out)), candidates=int(out.candidate.sum()),
                   recovered=int(out.recovered.sum()), with_prediction=int(len(use)), recovered_with_prediction=observed,
                   expected=float(use.predicted.sum()), p_value_fewer=float((sims <= observed).mean()),
                   f2_failed=bool((sims <= observed).mean() < 0.01),
                   never_dimmed=int((out.n_dimmed == 0).sum()),
                   note="expected: sum over plants of the recovered share of same-rule injections in the plant's cell; "
                        "p_value_fewer: chance of this few or fewer recoveries if the plants follow the injections")
    out.drop(columns="cell").to_csv(HUNT / "work" / "plants.csv", index=False)
    (HUNT / "work" / "planted_ids.txt").write_text("\n".join(str(s) for s in sorted(out.source_id)) + "\n")
    (HUNT / "work" / "plants_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    print(out[["gmag", "duration", "residual", "n_dimmed", "n_deleted", "candidate", "recovered", "tier", "predicted"]].round(3).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:4])
