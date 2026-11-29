"""H-0021 step 10: the after-the-fact splits quoted in the README, in one place (work/explore.json).

None of this was preregistered. Each split was made after the test it belongs to had failed. The definitions (the
bound, q) were written down before those tests were graded; using them to split the results was not.

    uv run python hunts/H-0021/scripts/10_explore.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

WORK = Path(__file__).resolve().parents[1] / "work"


def main() -> None:
    out: dict = {}
    # E1: stars selected as a search would select them, on the catalogue difference
    d = pd.read_csv(WORK / "e1_stars.csv")
    u = d[(d.status == "ok") & (d.n_first >= 8) & (d.n_added >= 8) & np.isfinite(d.r_epoch)]

    def row(x: pd.DataFrame) -> dict:
        return {"n": int(len(x)), "sign_agreement": float((np.sign(x.r) == np.sign(x.r_epoch)).mean()),
                "median_r_epoch_over_r": float(np.median(x.r_epoch / x.r)),
                "spearman": float(sps.spearmanr(x.r, x.r_epoch).statistic)}

    out["e1_selected_on_r"] = {
        "abs_r_gt_5mmag": row(u[u.r.abs() > 0.005]),
        "abs_r_gt_5mmag_and_abs_q_le_1": row(u[(u.r.abs() > 0.005) & (u.q.abs() <= 1.0)]),
        "abs_r_gt_10mmag_and_abs_q_le_1": row(u[(u.r.abs() > 0.010) & (u.q.abs() <= 1.0)]),
        "abs_q_gt_1.43": row(u[u.q.abs() > 1.43])}

    # E1 by |q|, stars with |r| > 5 mmag (the referee's table: the break is at |q| = 1, not at the 1.43 first used)
    big = u[(u.r.abs() > 0.005) & np.isfinite(u.q)]
    out["e1_by_abs_q_r_gt_5mmag"] = {}
    for lo, hi in ((0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 1.0), (1.0, 1.43), (1.43, 99)):
        x = big[(big.q.abs() >= lo) & (big.q.abs() < hi)]
        out["e1_by_abs_q_r_gt_5mmag"][f"{lo}-{hi}"] = {"n": int(len(x)), "sign_agreement": float((np.sign(x.r) == np.sign(x.r_epoch)).mean()),
                                                       "median_r_epoch_over_r": float(np.median(x.r_epoch / x.r))}

    # the tests under the statistic as first registered (z_prereg), promised in amendment 2
    full = pd.read_parquet(WORK / "stars.parquet")
    pr = full[full.primary]
    t4 = pr[(pr.phot_variable_flag != "VARIABLE") & (pr.b.abs() > 20) & (pr.parallax_over_error > 10)].copy()
    t4["MG"] = t4.phot_g_mean_mag + 5 * np.log10(t4.parallax / 100.0)
    red, ms = t4.bp_rp > 1.0, t4.MG > 2.0 + 2.9 * t4.bp_rp
    grp = {"luminous_giants": red & (t4.MG < -1), "clump_giants": red & t4.MG.between(0, 1.5),
           "m_dwarfs": ms & (t4.bp_rp > 1.8), "fg_dwarfs": ms & t4.bp_rp.between(0.5, 0.8)}
    cnt = {k: (int((t4.z_prereg[v].abs() > 5).sum()), int(v.sum())) for k, v in grp.items()}
    out["z_prereg"] = {
        "t4_counts": cnt,
        "t4a_p": float(sps.fisher_exact([[cnt["luminous_giants"][0], cnt["luminous_giants"][1] - cnt["luminous_giants"][0]],
                                         [cnt["clump_giants"][0], cnt["clump_giants"][1] - cnt["clump_giants"][0]]], alternative="greater").pvalue),
        "t4b_fractions": [cnt["m_dwarfs"][0] / cnt["m_dwarfs"][1], cnt["fg_dwarfs"][0] / cnt["fg_dwarfs"][1]],
        "t3_selection_in_common": int(len(set(pr.nlargest(150, "z").source_id) & set(pr.nlargest(150, "z_prereg").source_id))
                                      + len(set(pr.nsmallest(150, "z").source_id) & set(pr.nsmallest(150, "z_prereg").source_id)))}
    out["t2_on_clean_stars_only"] = None
    cls = pd.read_csv(WORK / "classes.csv", dtype={"source_id": "int64"})
    cq = full.merge(cls, on="source_id")
    cq = cq[np.isfinite(cq.q)]
    cl = cq[cq.clean]
    out["t2_on_clean_stars_only"] = float(cl[cl.best_class_name == "LPV"].q.abs().median()
                                          / cl[cl.best_class_name.isin(["RR", "ECL"])].q.abs().median())

    # T3: the ground against Gaia, split by q
    t = pd.read_csv(WORK / "t3_stars.csv")
    s = pd.read_parquet(WORK / "stars.parquet", columns=["source_id", "q", "phot_variable_flag"])
    g = t.drop(columns=["q"], errors="ignore").merge(s, on="source_id")
    g = g[(g.arm != "control") & g.usable]
    out["t3_usable"] = int(len(g))
    out["t3_usable_flagged_variable_by_dr3"] = int((g.phot_variable_flag == "VARIABLE").sum())
    out["t3_median_abs_r_mmag"] = 1e3 * float(g.r.abs().median())
    g = g[np.isfinite(g.q)]
    out["t3_by_abs_q"] = {}
    for lo, hi in ((0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 1.0), (1.0, 99)):
        x = g[(g.q.abs() >= lo) & (g.q.abs() < hi)]
        if len(x) >= 5:
            out["t3_by_abs_q"][f"{lo}-{hi}"] = {
                "n": int(len(x)), "sign_agreement": float(x.agree.mean()),
                "median_ground_over_gaia": float(np.median(x.r_ground / x.r)),
                "spearman": float(sps.spearmanr(x.r, x.r_ground).statistic)}
    lo_q, hi_q = g[g.q.abs() < 0.4], g[g.q.abs().between(0.6, 1.0)]
    table = [[int(hi_q.agree.sum()), int(len(hi_q) - hi_q.agree.sum())], [int(lo_q.agree.sum()), int(len(lo_q) - lo_q.agree.sum())]]
    out["t3_high_q_vs_low_q_fisher_p"] = float(sps.fisher_exact(table, alternative="greater").pvalue)
    out["t3_trend_spearman_abs_q_vs_agree"] = float(sps.spearmanr(g.q.abs().clip(upper=1.0), g.agree.astype(float)).statistic)
    # ... and by DR3's own class: is the q trend anything more than spotted stars against pulsators and eclipsers?
    gc = g.merge(cls[["source_id", "best_class_name"]], on="source_id", how="left")
    out["t3_by_class"] = {}
    for name, x in gc.groupby("best_class_name"):
        if len(x) >= 10:
            row = {"n": int(len(x)), "sign_agreement": float(x.agree.mean()), "median_abs_q": float(x.q.abs().median())}
            for lab, sel in (("abs_q_lt_0.4", x.q.abs() < 0.4), ("abs_q_0.4_0.6", x.q.abs().between(0.4, 0.6, inclusive="left")),
                             ("abs_q_ge_0.6", x.q.abs() >= 0.6)):
                row[lab] = {"n": int(sel.sum()), "sign_agreement": float(x.agree[sel].mean()) if sel.sum() else None}
            out["t3_by_class"][name] = row
    amp = np.sqrt(np.clip(full.set_index("source_id").loc[g.source_id, "s3"].to_numpy() ** 2
                          - full.set_index("source_id").loc[g.source_id, "sigma_phot"].to_numpy() ** 2, 0, None))
    out["t3_spearman_abs_q_vs_amplitude"] = float(sps.spearmanr(g.q.abs(), amp).statistic)
    (WORK / "explore.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
