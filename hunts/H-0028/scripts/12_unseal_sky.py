"""H-0028 step 12: open the key of the whole-sky run's planted events, score them, and score the blind vetting.

    python hunts/H-0028/scripts/12_unseal_sky.py RUN_DIR SEALED_DIR SALT_FILE [VET_DIR]

1. The salt must hash to the value printed in amendment A3 of the prediction document, and every sealed record must
   follow from the salt alone.
2. F2: a plant is recovered if an event of its star overlaps its interval and (a) passes the in-search checks, or
   (b) is significant (A4), or (c) is grade G (A6). Each is compared with the same quantity for the injections of the
   same pass that have their midpoint inside the DR4 window (as the plants do), in the plant's cell of residual
   flux, duration and bright level.
3. The blind vetting: what ZTF and ATLAS said, without the key, about planted stars and about the others
   (VET_DIR/*_G_ztf.csv, *_W_ztf.csv, *_G_atlas.csv). And the prediction sealed in amendment A7.

Writes work/sky_planted_ids.txt, work/sky_plants_recovered.csv, work/sky_plants_summary.json.
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
SALT_SHA256 = "35f6d2ca2681d48bf74ef9f7bc77f7650d383be88dd5aa15ed5218322574fe05"
sys.path.insert(0, str(HUNT.parents[1] / "src"))
from oddsky.sky import gaia_dark as gd  # noqa: E402

RES_EDGES = [0, 0.0095, 0.049, 0.126, 0.245, 1]      # halfway, in the logarithm, between the grid's residuals
DUR_EDGES = [0, 14, 32, 71, 141, 283, 566, 1e9]
MAG_EDGES = [0, 13, 15, 17, 18, 19, 20, 30]


def load(pattern: str, columns=None) -> pd.DataFrame:
    parts = [pd.read_parquet(p, columns=columns) for p in sorted(glob.glob(pattern)) if os.path.getsize(p) > 1500]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def cell(df: pd.DataFrame) -> pd.Series:
    def idx(col, edges):
        return pd.cut(df[col], edges, labels=False).fillna(-1).astype(int).astype(str)
    return idx("residual", RES_EDGES) + "|" + idx("duration", DUR_EDGES) + "|" + idx("gmag", MAG_EDGES)


def main(run: str, sealed: str, salt_file: str, vet: str | None = None) -> None:
    salt = Path(salt_file).read_text().strip()
    digest = hashlib.sha256(salt.encode()).hexdigest()
    if digest != SALT_SHA256:
        raise SystemExit(f"salt does not match the prediction document: {digest}")
    plants = load(f"{sealed}/plants/*.parquet")
    check = plants.sample(min(2000, len(plants)), random_state=28)
    for sid, tm in zip(check.source_id, check.t_mid, strict=True):
        ev = gd.plant_event(salt, int(sid))
        assert ev is not None and abs(ev["t_mid"] - tm) < 1e-6, f"{sid}: the sealed record does not follow from the salt"
    ids = set(plants.source_id)

    bl = load(f"{run}/blocks/*.parquet")
    bl = bl[bl.candidate & bl.source_id.isin(ids)]
    m = bl.merge(plants[["source_id", "t_mid", "duration", "residual"]], on="source_id")
    t0, t1 = m.t_mid - m.duration / 2, m.t_mid + m.duration / 2
    m = m[(m.t_quiet_before <= t1) & (m.t_quiet_after >= t0)]
    m["weak"] = ~m.k_fail
    m["grade_g"] = m.significant & m.tier.isin(["M", "X"]) & (m.depth_class == "dark")
    per = m.groupby("source_id").agg(weak=("weak", "any"), significant=("significant", "any"), grade_g=("grade_g", "any"))
    out = plants.merge(per, on="source_id", how="left").fillna({"weak": False, "significant": False, "grade_g": False})

    tr = load(f"{run}/trials/*.parquet")
    tr = tr[(tr.t_mid >= gd.T_FIRST) & (tr.t_mid <= gd.T_LAST) & (tr.residual < 0.25)]
    for c in ("k_fail", "significant"):
        tr[c] = tr[c].fillna(False).astype(bool)
    tr["weak"] = tr.recovered & ~tr.k_fail
    tr["grade_g"] = tr.significant & tr.tier.isin(["M", "X"]) & (tr.depth_class == "dark")
    out["cell"], tr["cell"] = cell(out), cell(tr)
    rng = np.random.default_rng(28)
    f2 = {}
    for q in ("weak", "significant", "grade_g"):
        eff = tr.groupby("cell")[q].agg(["mean", "size"])
        pred = out.cell.map(eff["mean"])
        use = (out.cell.map(eff["size"]).fillna(0) >= 200).to_numpy()
        p = pred[use].to_numpy(float)
        observed = int(out[q][use].sum())
        expected = float(p.sum())
        sd = float(np.sqrt((p * (1 - p)).sum()))
        sims = rng.normal(expected, max(sd, 1e-9), 200000)
        f2[q] = dict(plants_with_prediction=int(use.sum()), recovered=observed, expected=round(expected, 1), sd=round(sd, 1),
                     p_fewer=float((sims <= observed).mean()), ratio=round(observed / expected, 3) if expected else None)
    summary = dict(salt_sha256=digest, planted=int(len(out)), never_dimmed=int((out.n_dimmed == 0).sum()),
                   all_dimmed_transits_lost=int(((out.n_dimmed > 0) & (out.n_deleted == out.n_dimmed)).sum()),
                   recovered={q: int(out[q].sum()) for q in ("weak", "significant", "grade_g")}, f2=f2,
                   f2_failed=bool(f2["weak"]["p_fewer"] < 0.01),
                   f2_note="F2 as registered is on candidates not failed by K1 to K4 (`weak`). The grade G comparison is "
                           "between plants at continuous depths and injections on a four-point depth grid and is not a fair "
                           "one; in windows of 25% around the grid depths the ratio is 1.01 +- 0.06 (auditor's check).")

    if vet:
        v = {}
        for kind in ("G_ztf", "W_ztf", "G_atlas"):
            parts = [pd.read_csv(p) for p in sorted(glob.glob(f"{vet}/*_{kind}.csv"))]
            if not parts:
                continue
            d = pd.concat(parts, ignore_index=True)
            d = d[~d.verdict.isin(["unavailable"])]
            d["planted"] = d.source_id.isin(ids)
            v[kind] = {("planted" if k else "not planted"): {a: int(b) for a, b in x.verdict.value_counts().items()}
                       for k, x in d.groupby("planted")}
        summary["blind_vetting"] = v
        truth = Path(vet) / "b1_G_truth.csv"
        if truth.exists():
            t = pd.read_csv(truth)
            t["planted"] = t.source_id.isin(ids)
            ref, real = t[t.truth == "not"], t[t.truth == "real"]
            summary["a7_prediction"] = dict(refuted=int(len(ref)), refuted_planted=int(ref.planted.sum()),
                                            confirmed=int(len(real)), confirmed_planted=int(real.planted.sum()),
                                            holds=bool(ref.planted.mean() >= 0.8 and real.planted.sum() == 0))
    (HUNT / "work" / "sky_planted_ids.txt").write_text("\n".join(str(s) for s in sorted(ids)) + "\n")
    out[out.weak | out.significant].drop(columns="cell").to_csv(HUNT / "work" / "sky_plants_recovered.csv", index=False)
    (HUNT / "work" / "sky_plants_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
