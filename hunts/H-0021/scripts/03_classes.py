"""H-0021 step 3 (test T2): Gaia DR3's own classes for the sample's variables, and whether q separates slow from fast.

    uv run python hunts/H-0021/scripts/03_classes.py

Fetches gaiadr3.vari_classifier_result for the stars DR3 flags as variable (work/classes.csv; resumable), then writes
work/t2.json. T2 takes every one-to-one matched star with a class and a q, clean or not: variables are exactly the
stars the clean cuts tend to remove, and q is a ratio of two quantities of the same star.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
spec = importlib.util.spec_from_file_location("fetch01", HERE / "scripts" / "01_fetch.py")
fetch01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch01)

SLOW = ("LPV",)
FAST = ("RR", "ECL")


def classes(ids: np.ndarray) -> pd.DataFrame:
    f = WORK / "classes.csv"
    have = pd.read_csv(f, dtype={"source_id": "int64"}) if f.exists() else pd.DataFrame(columns=["source_id", "best_class_name", "best_class_score"])
    asked_f = WORK / "classes_asked.txt"
    asked = set(map(int, asked_f.read_text().split())) if asked_f.exists() else set()
    todo = [int(i) for i in ids if int(i) not in asked]
    fetch01.MIRROR = "aip"
    for k in range(0, len(todo), 400):
        chunk = todo[k:k + 400]
        got = fetch01.tap("SELECT source_id, best_class_name, best_class_score FROM gaiadr3.vari_classifier_result "
                          f"WHERE source_id IN ({','.join(map(str, chunk))})")
        have = pd.concat([have, got], ignore_index=True)
        asked.update(chunk)
        have.to_csv(f, index=False)
        asked_f.write_text("\n".join(map(str, sorted(asked))))
        print(f"{k + len(chunk)}/{len(todo)} asked, {len(have)} classified", flush=True)
    return have


def main() -> None:
    s = pd.read_parquet(WORK / "stars.parquet")
    var = s[s.phot_variable_flag == "VARIABLE"]
    c = classes(var.source_id.to_numpy())
    c["best_class_name"] = c.best_class_name.astype(str)
    d = s.merge(c, on="source_id", how="inner")
    d = d[np.isfinite(d.q)]
    out: dict = {"variable_flagged": int(len(var)), "classified": int(len(c)), "classified_with_q": int(len(d)),
                 "by_class": {}}
    for name, g in d.groupby("best_class_name"):
        if len(g) >= 5:
            out["by_class"][name] = {"n": int(len(g)), "median_abs_q": float(g.q.abs().median()),
                                     "frac_abs_q_gt_0.5": float((g.q.abs() > 0.5).mean()),
                                     "median_abs_r_mmag": 1e3 * float(g.r.abs().median()),
                                     "median_abs_z_prereg": float(g.z_prereg.abs().median())}
    slow, fast = d[d.best_class_name.isin(SLOW)], d[d.best_class_name.isin(FAST)]
    out["T2"] = {"n_slow": int(len(slow)), "n_fast": int(len(fast))}
    if len(slow) >= 10 and len(fast) >= 10:
        ratio = float(slow.q.abs().median() / fast.q.abs().median())
        ratio_old = float(slow.z_prereg.abs().median() / fast.z_prereg.abs().median())
        rng = np.random.default_rng(21)
        boot = [np.median(np.abs(rng.choice(slow.q, len(slow)))) / np.median(np.abs(rng.choice(fast.q, len(fast)))) for _ in range(4000)]
        out["T2"].update({"median_abs_q_slow": float(slow.q.abs().median()), "median_abs_q_fast": float(fast.q.abs().median()),
                          "ratio": ratio, "ratio_90pct": [float(np.quantile(boot, 0.05)), float(np.quantile(boot, 0.95))],
                          "ratio_with_z_prereg": ratio_old,
                          "mannwhitney_p": float(sps.mannwhitneyu(slow.q.abs(), fast.q.abs(), alternative="greater").pvalue),
                          "white_expectation_abs_q_median": float(0.6745 / np.sqrt(d.phot_g_n_obs.median() / 9.0)),
                          "pass": bool(ratio >= 2.0)})
    else:
        out["T2"]["pass"] = None
        out["T2"]["note"] = "not tested: fewer than 10 stars in one of the groups"
    (WORK / "t2.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
