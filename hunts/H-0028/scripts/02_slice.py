"""H-0028 step 2: what a pass over the 1% slice returned. Reads the task outputs copied from the bucket.

    gcloud storage cp -r gs://oddsky-sky-br3c3-data/runs/h0028/slice_a ~/oddsky-runs/h0028/
    python hunts/H-0028/scripts/02_slice.py ~/oddsky-runs/h0028/slice_a slice_a

Writes work/<run>_summary.json (counts, cost inputs, the shuffle control, the two controls by id) and
work/<run>_candidates.csv (every candidate block with its checks). In the first pass (slice_a) some candidates are
planted; they are not marked here, and are removed by 04_unseal.py.
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
CONTROLS = {"OS-0014": 6733428488637673984, "Josh's star": 420785642573832576}
KEEP = ["source_id", "region", "gmag", "tier", "closed", "depth", "depth_class", "variable_baseline", "t_first_deep",
        "t_last_deep", "t_first_down", "t_last_down", "t_quiet_before", "t_quiet_after", "n_block", "n_down", "n_deep",
        "n_deep_visits", "n_absent", "span_deep", "n_bridged", "n_valid", "n_visits", "n_quiet", "quiet_fraction",
        "quiet_of_all", "scatter", "n_blocks", "n_comp", "comp_radius", "n_cell12", "loss", "k1", "k2", "k3", "k4",
        "k3_xp_ratio", "k10", "split_share", "k_fail", "shuffle_m", "shuffle_x", "shuffle_h", "shuffle_p", "depth_median",
        "n_unmeasured", "n_event_visits", "final"]


def load(root: Path, kind: str) -> pd.DataFrame:
    parts = [pd.read_parquet(p) for p in sorted(glob.glob(str(root / kind / "*.parquet")))]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def main(root: str, run: str) -> None:
    root = Path(root)
    reports = [json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(root / "reports" / "*.json")))]
    rep = pd.DataFrame(reports)
    bl = load(root, "blocks")
    if "shuffle_p" not in bl:          # passes made before amendment A3
        bl["shuffle_p"] = np.nan
    bl["final"] = bl.significant if "significant" in bl else bl.candidate & ~bl.k_fail & (bl.shuffle_p <= 0.02)
    nulls = load(root, "nulls")
    cand = bl[bl.candidate].copy()
    final = bl[bl.final]
    ss = load(root, "sample_stars")
    null_h = float(ss.null_h.sum() * 400) if "null_h" in ss else float("nan")
    star_first = bl.drop_duplicates("source_id")
    passing = cand[~cand.k_fail]
    out = dict(
        run=run, regions=len(rep), files=int(rep.files.sum()), bytes=int(rep.bytes.sum()), rows=int(rep.rows.sum()),
        sources=int(rep.sources.sum()), searched=int(rep.searched.sum()), stars_with_deep=int(rep.with_deep.sum()),
        blocks=int(len(bl)), stars_with_blocks=int(bl.source_id.nunique()),
        tiers_all_blocks={k or "none": int(v) for k, v in bl.tier.value_counts().items()},
        candidates=int(len(cand)), candidate_stars=int(cand.source_id.nunique()),
        candidates_by_tier={k: int(v) for k, v in cand.tier.value_counts().items()},
        candidates_by_depth={k: int(v) for k, v in cand.depth_class.value_counts().items()},
        candidates_closed=int(cand.closed.sum()), candidates_variable_baseline=int(cand.variable_baseline.sum()),
        checks={k: {v: int(n) for v, n in cand[k].value_counts().items()} for k in ("k1", "k2", "k3", "k4")},
        candidates_passing_k1_k4=int(len(passing)), passing_by_tier={k: int(v) for k, v in passing.tier.value_counts().items()},
        passing_fainter_than_g20=int((passing.gmag > 20).sum()),
        final=dict(blocks=int(len(final)), stars=int(final.source_id.nunique()),
                   by_tier={k: int(v) for k, v in final.tier.value_counts().items()},
                   by_depth={k: int(v) for k, v in final.depth_class.value_counts().items()},
                   closed=int(final.closed.sum()), steady=int((~final.variable_baseline).sum()),
                   steady_closed_dark=int((~final.variable_baseline & final.closed & (final.depth_class == "dark")).sum()),
                   note="candidates passing the in-search checks and the shuffle test of amendment A3"),
        null_significant=({} if nulls.empty else {f"{k}|{t}": int(v) * (400 if k == "sample" else 1) for (k, t), v in
                                                  nulls[nulls.significant].groupby(["kind", "tier"]).size().items()}),
        null=dict(m=int(rep.null_m.sum()) if "null_m" in rep else None, x=int(rep.null_x.sum()) if "null_x" in rep else None,
                  h_scaled_from_sample=null_h, sample_stars_tested_for_h=int(ss.null_h.notna().sum()) if "null_h" in ss else 0,
                  note="chance events expected in the final list (F3 as restated in A3)"),
        hole_prefilter=int(rep.hole_prefilter.sum()) if "hole_prefilter" in rep else None,
        shuffle=dict(stars=int(rep.shuffle_stars.sum()), expected_m=float(rep.shuffle_expected_m.sum()),
                     expected_x=float(rep.shuffle_expected_x.sum()),
                     note="expected chance candidates, to compare with candidates_by_tier (failure F3 at 20%)"),
        repeaters=int((star_first.n_blocks > 3).sum()), tier_s_blocks=int((bl.tier == "S").sum()),
        seconds=dict(total=float(rep.s_total.sum()), process=float(rep.s_process.sum()), download=float(rep.s_download.sum()),
                     longest_task=float(rep.s_total.max())),
        http=dict(retries=int(rep.http_retries.sum()), status_429=int(rep.http_429.sum()), md5_failures=int(rep.md5_failures.sum())),
        zero_point=dict(min=float(rep.zero_point.min()), max=float(rep.zero_point.max())),
        planting=bool(rep.planting.any()), code=sorted(set(rep.code)),
    )
    controls = {}
    for name, sid in CONTROLS.items():
        b = bl[bl.source_id == sid]
        controls[name] = dict(source_id=str(sid), blocks=int(len(b)),
                              rows=json.loads(b[[c for c in KEEP if c in b]].to_json(orient="records")),
                              passes=bool(len(b) and (b.candidate & ~b.k_fail).any()),
                              final=bool(len(b) and b.final.any()))
    out["controls"] = controls
    (HUNT / "work" / f"{run}_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    cand = bl[bl.candidate]
    cand[[c for c in KEEP if c in cand]].sort_values(["final", "depth"], ascending=[False, True]).to_csv(HUNT / "work" / f"{run}_candidates.csv", index=False)
    slim = {k: v for k, v in out.items() if k != "controls"}
    print(json.dumps(slim, indent=1))
    for name, c in controls.items():
        print(name, "blocks:", c["blocks"], "passes:", c["passes"], "final:", c["final"])
        for r in c["rows"]:
            print("  ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    by = pd.cut(passing.gmag, [0, 13, 15, 17, 18, 19, 20, 25]).value_counts().sort_index()
    print("passing candidates by bright level:", {str(k): int(v) for k, v in by.items()})
    assert np.isfinite(out["shuffle"]["expected_m"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
