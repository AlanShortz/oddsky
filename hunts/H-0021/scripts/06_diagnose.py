"""H-0021 step 6: calibration or stars? The two checks fixed in amendment 3, for every group of T4, plus the same
question asked of the whole colour-magnitude diagram (exploratory).

    uv run python hunts/H-0021/scripts/06_diagnose.py     # work/diagnose.json, figures/*.png

(i) A calibration error moves r without touching a star's scatter: the median r of a group, in fine colour steps, shows
    whether the cells the calibration used were too coarse for it.
(ii) A real change of the mean must come with excess scatter: A >= |r| / sqrt((n3-n2)/n2). The rank correlation between
    |r| and s3/sigma_phot within a group shows whether the changes are real.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats as sps

from oddsky.analysis.stats import robust_std

HERE = Path(__file__).resolve().parents[1]
WORK, FIG = HERE / "work", HERE / "figures"


def groups(t: pd.DataFrame) -> dict[str, pd.Series]:
    red = t.bp_rp > 1.0
    ms = t.MG > 2.0 + 2.9 * t.bp_rp
    return {"luminous_giants": red & (t.MG < -1), "clump_giants": red & t.MG.between(0, 1.5),
            "m_dwarfs": ms & (t.bp_rp > 1.8), "k_dwarfs": ms & t.bp_rp.between(1.0, 1.8),
            "fg_dwarfs": ms & t.bp_rp.between(0.5, 0.8)}


def main() -> None:
    s = pd.read_parquet(WORK / "stars.parquet")
    p = s[s.primary & (s.b.abs() > 20) & (s.parallax_over_error > 10)].copy()
    p["MG"] = p.phot_g_mean_mag + 5 * np.log10(p.parallax / 100.0)
    p["excess"] = p.s3 / p.sigma_phot
    nv = p[p.phot_variable_flag != "VARIABLE"]
    out: dict = {"n": int(len(nv)), "groups": {}}
    for name, sel in groups(nv).items():
        g = nv[sel]
        if len(g) < 30:
            out["groups"][name] = {"n": int(len(g)), "note": "too few"}
            continue
        steps = []
        for lo in np.arange(np.floor(g.bp_rp.min() / 0.05) * 0.05, g.bp_rp.max(), 0.05):
            c = g[(g.bp_rp >= lo) & (g.bp_rp < lo + 0.05)]
            if len(c) >= 25:
                steps.append({"bp_rp": round(float(lo), 2), "n": int(len(c)), "median_r_mmag": 1e3 * float(c.r.median()),
                              "se_mmag": 1e3 * 1.2533 * robust_std(c.r.to_numpy()) / np.sqrt(len(c))})
        med = np.array([x["median_r_mmag"] for x in steps]) if steps else np.array([np.nan])
        # the bound: a star with mean change r must have rms variability of at least |r| / sqrt((n3-n2)/n2)
        n2, n3 = g.dr2_phot_g_n_obs.astype(float), g.phot_g_n_obs.astype(float)
        a_min = g.r.abs() / np.sqrt((n3 - n2) / n2)
        a_obs = np.sqrt(np.clip(g.s3 ** 2 - g.sigma_phot ** 2, 0, None))
        big = g.z.abs() > 5
        out["groups"][name] = {
            "n": int(len(g)), "median_r_mmag": 1e3 * float(g.r.median()), "robust_std_r_mmag": 1e3 * robust_std(g.r.to_numpy()),
            "frac_r_negative": float((g.r < 0).mean()), "median_abs_z": float(g.z.abs().median()),
            "frac_abs_z_gt_5": float(big.mean()),
            "colour_steps": steps, "colour_step_median_spread_mmag": float(np.nanstd(med)),
            "colour_step_median_range_mmag": [float(np.nanmin(med)), float(np.nanmax(med))],
            "spearman_abs_r_vs_excess_scatter": float(sps.spearmanr(g.r.abs(), g.excess).statistic),
            "median_excess_scatter": float(g.excess.median()),
            "median_excess_scatter_abs_z_gt_5": float(g.excess[big].median()) if big.sum() else None,
            "median_excess_scatter_abs_z_lt_1": float(g.excess[g.z.abs() < 1].median()) if (g.z.abs() < 1).sum() else None,
            "frac_violating_bound_among_abs_z_gt_5": float((a_obs[big] < 0.7 * a_min[big]).mean()) if big.sum() else None,
            "spearman_r_vs_G": float(sps.spearmanr(g.r, g.phot_g_mean_mag).statistic),
            "spearman_r_vs_MG": float(sps.spearmanr(g.r, g.MG).statistic),
        }
    (WORK / "diagnose.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "colour_steps"} for k, v in out["groups"].items()}, indent=1))

    FIG.mkdir(exist_ok=True)
    # 1. the colour-magnitude diagram, coloured by the fraction of stars whose mean changed, and by median r
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.2), sharey=True)
    x, y = nv.bp_rp.to_numpy(), nv.MG.to_numpy()
    xe, ye = np.arange(0.2, 3.4, 0.1), np.arange(-3, 12, 0.4)
    cnt, _, _ = np.histogram2d(x, y, [xe, ye])
    for a, (val, title, kw) in zip(ax, [
            ((nv.z.abs() > 5).to_numpy(float), "fraction with |z| > 5", dict(vmin=0, vmax=0.5, cmap="magma")),
            (1e3 * nv.r.to_numpy(), "median r (mmag)", dict(vmin=-3, vmax=3, cmap="RdBu_r")),
            (nv.excess.to_numpy(), "median s3 / sigma_phot", dict(vmin=0.9, vmax=1.6, cmap="viridis"))], strict=True):
        if "median" in title:
            stat = sps.binned_statistic_2d(x, y, val, "median", [xe, ye]).statistic
        else:
            stat = sps.binned_statistic_2d(x, y, val, "mean", [xe, ye]).statistic
        stat[cnt < 15] = np.nan
        im = a.pcolormesh(xe, ye, stat.T, **kw)
        fig.colorbar(im, ax=a)
        a.set_title(title)
        a.set_xlabel("BP - RP")
    ax[0].set_ylabel("M_G (no extinction correction)")
    ax[0].invert_yaxis()
    fig.suptitle(f"H-0021: {len(nv):,} clean stars, 12 <= G < 15, |b| > 20 deg, not flagged variable by DR3 (cells with >= 15 stars)")
    fig.tight_layout()
    fig.savefig(FIG / "cmd_slow_change.png", dpi=130)
    plt.close(fig)

    # 2. r against colour for dwarfs and giants: is the calibration resolved?
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    gr = groups(nv)
    dw = nv[gr["m_dwarfs"] | gr["k_dwarfs"] | gr["fg_dwarfs"]]
    gi = nv[(nv.bp_rp > 0.9) & (nv.MG < 2.0)]
    for lab, d, col in (("main sequence", dw, "C0"), ("giants", gi, "C3")):
        ax[0].scatter(d.bp_rp, 1e3 * d.r, s=1, alpha=0.15, color=col, rasterized=True)
        b = np.floor(d.bp_rp / 0.05) * 0.05
        m = d.groupby(b).r.agg(["median", "size"])
        m = m[m["size"] >= 25]
        ax[0].plot(m.index + 0.025, 1e3 * m["median"], color=col, lw=2, label=f"{lab}: median")
    ax[0].set_ylim(-15, 15)
    ax[0].axhline(0, color="k", lw=0.5)
    ax[0].set_xlabel("BP - RP")
    ax[0].set_ylabel("r (mmag)")
    ax[0].legend()
    ax[0].set_title("is the calibration resolved in colour?")
    md = nv[gr["m_dwarfs"]]
    ax[1].scatter(md.excess, 1e3 * md.r.abs(), s=3, alpha=0.3, rasterized=True)
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("s3 / sigma_phot (single-observation scatter over measurement noise)")
    ax[1].set_ylabel("|r| (mmag)")
    ax[1].set_title("M dwarfs: does a change of the mean come with scatter?")
    fig.tight_layout()
    fig.savefig(FIG / "calibration_or_stars.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
