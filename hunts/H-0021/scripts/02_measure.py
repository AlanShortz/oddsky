"""H-0021 step 2: from the fetched pixels to r, z and q for every star, and the tests that need nothing else (T1, T4).

    uv run python hunts/H-0021/scripts/02_measure.py

Writes work/stars.parquet (one row per matched star, all columns), work/measure.json (the numbers the README quotes).
Every cut is the preregistered one; the constants are named at the top.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

from oddsky.analysis import releasediff as rd
from oddsky.analysis.stats import robust_std

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
MAX_SEP, RUWE_MAX, MULTI_PEAK_MAX, N2_MIN, DN_MIN, CSTAR_SIGMA = 0.25, 1.4, 2, 70, 30, 3.0
G_PRIMARY = (12.0, 15.0)


def load() -> pd.DataFrame:
    parts = []
    for f in sorted((WORK / "pixels").glob("*.parquet")):
        d = pd.read_parquet(f)
        for c in ("duplicated_source", "dr2_duplicated_source"):
            d[c] = d[c].astype(str).str.lower().isin(("true", "1", "t"))
        for c in ("phot_variable_flag", "dr2_phot_variable_flag", "mirror"):
            if c in d:
                d[c] = d[c].astype(str)
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    for c in ("source_id", "dr2_source_id", "dr3_source_id"):
        assert str(d[c].dtype) in ("Int64", "int64"), f"{c} is {d[c].dtype}: a 19-digit id went through a float"
    return d


def main() -> None:
    d = load()
    out: dict = {"pixels": int(d.pixel.nunique()), "rows_fetched": int(len(d)),
                 "dr3_sources": int(d.source_id.nunique())}
    # the same DR3 star can be listed once per DR2 neighbour; counts come from the neighbourhood table itself
    d["matched"] = d.dr2_source_id.notna() & d.dr2_phot_g_mean_mag.notna()
    out["dr3_without_any_dr2_neighbour"] = int(d[d.dr2_source_id.isna()].source_id.nunique())
    out["dr2_mate_not_fetched"] = int((d.dr2_source_id.notna() & d.dr2_phot_g_mean_mag.isna()).sum())
    one = d[d.matched & (d.n_dr2_mates == 1) & (d.n_dr3_mates == 1) & (d.angular_distance < MAX_SEP)].copy()
    out["one_to_one"] = int(len(one))
    assert one.source_id.is_unique

    one["m"] = one.phot_g_mean_mag - one.dr2_phot_g_mean_mag
    one["s3"] = rd.per_obs_scatter(one.phot_g_mean_flux, one.phot_g_mean_flux_error, one.phot_g_n_obs)
    one["s2"] = rd.per_obs_scatter(one.dr2_phot_g_mean_flux, one.dr2_phot_g_mean_flux_error, one.dr2_phot_g_n_obs)
    one["cstar"] = rd.c_star(one.bp_rp, one.phot_bp_rp_excess_factor)
    one["clean"] = ((one.ruwe < RUWE_MAX) & (one.ipd_frac_multi_peak <= MULTI_PEAK_MAX) & ~one.duplicated_source
                    & ~one.dr2_duplicated_source & one.bp_rp.notna()
                    & (one.cstar.abs() < CSTAR_SIGMA * rd.sigma_c_star(one.phot_g_mean_mag))
                    & (one.dr2_phot_g_n_obs >= N2_MIN) & (one.phot_g_n_obs - one.dr2_phot_g_n_obs >= DN_MIN))
    one["primary"] = one.clean & one.phot_g_mean_mag.between(*G_PRIMARY, inclusive="left")
    out["clean"] = int(one.clean.sum())
    out["primary"] = int(one.primary.sum())

    colour = one.bp_rp.fillna(one.bp_rp.median())
    one["c"] = rd.calibrate(one.m, one.phot_g_mean_mag, colour, one.pixel, one.clean)
    one["r"] = one.m - one.c
    # sigma_phot from clean stars, applied to all: quantile per 0.1-mag bin
    gb = np.floor(one.phot_g_mean_mag / 0.1).astype(int)
    sp = one[one.clean].groupby(gb[one.clean]).s3.quantile(0.25)
    cnt = one[one.clean].groupby(gb[one.clean]).s3.size()
    sp = sp[cnt >= 30]
    one["sigma_phot"] = np.interp(gb, sp.index.to_numpy(), sp.to_numpy())
    n2, n3 = one.dr2_phot_g_n_obs.astype(float), one.phot_g_n_obs.astype(float)
    ok_n = n3 > n2
    v_phot = one.sigma_phot ** 2 * (1 / n2 - 1 / n3).where(ok_n)
    # the quiet third: smallest s3 within each 0.5-mag bin, among clean stars
    b5 = np.floor(one.phot_g_mean_mag / 0.5).astype(int)
    rank = one[one.clean].groupby(b5[one.clean]).s3.rank(pct=True)
    one["quiet"] = False
    one.loc[rank.index, "quiet"] = rank <= 1 / 3
    f2 = rd.noise_floor(one.r, v_phot, one.quiet, one.phot_g_mean_mag)
    one["floor"] = np.sqrt(f2)
    one["z"] = rd.significance(one.r, one.sigma_phot, n2, n3, f2)
    one["q"] = rd.slowness(one.r, one.s3, one.sigma_phot, n2, n3)
    # the statistic as first preregistered (see amendment 2), for comparison
    v_old = one.s3 ** 2 * (1 / n2 - 1 / n3).where(ok_n)
    f2_old = rd.noise_floor(one.r, v_old, one.quiet, one.phot_g_mean_mag)
    one["z_prereg"] = one.r / np.sqrt(v_old + f2_old)

    # ---- T1: precision ----
    t1 = []
    for k, grp in one[one.primary & one.quiet].groupby(b5):
        t1.append({"G_lo": k * 0.5, "n": int(len(grp)), "scatter_mmag": 1e3 * robust_std(grp.r.to_numpy()),
                   "floor_mmag": 1e3 * float(grp["floor"].iloc[0]), "median_m_mmag": 1e3 * float(grp.m.median())})
    out["T1"] = {"bins": t1, "max_scatter_mmag": max(b["scatter_mmag"] for b in t1),
                 "pass": bool(max(b["scatter_mmag"] for b in t1) < 5.0),
                 "calibration_limited": bool(max(b["scatter_mmag"] for b in t1) > 8.0)}
    p = one[one.primary]
    out["z_distribution_primary"] = {
        "n": int(len(p)), "robust_std": robust_std(p.z.to_numpy()),
        **{f"frac_abs_gt_{k}": float((p.z.abs() > k).mean()) for k in (3, 5, 10)},
        "n_gt_5": int((p.z > 5).sum()), "n_lt_minus_5": int((p.z < -5).sum()),
        "gaussian_expected_abs_gt_5": float(2 * sps.norm.sf(5) * len(p))}
    # what could make it the scanning law and not the stars
    q3 = p[p.quiet]
    out["systematics"] = {
        "spearman_r_vs_n3": float(sps.spearmanr(q3.r, q3.phot_g_n_obs).statistic),
        "spearman_r_vs_dn": float(sps.spearmanr(q3.r, q3.phot_g_n_obs - q3.dr2_phot_g_n_obs).statistic),
        "spearman_r_vs_abs_ecl_lat": float(sps.spearmanr(q3.r, q3.ecl_lat.abs()).statistic),
        "spearman_r_vs_G": float(sps.spearmanr(q3.r, q3.phot_g_mean_mag).statistic),
        "spearman_r_vs_colour": float(sps.spearmanr(q3.r, q3.bp_rp).statistic),
        "pixel_median_m_std_mmag": 1e3 * float(q3.groupby("pixel").m.median().std()),
        "pixel_median_r_std_mmag": 1e3 * float(q3.groupby("pixel").r.median().std()),
    }

    # ---- T4: where slow change lives (clean, primary, not flagged variable by DR3, |b| > 20, parallax/error > 10) ----
    t = p[(p.phot_variable_flag != "VARIABLE") & (p.b.abs() > 20) & (p.parallax_over_error > 10)].copy()
    t["MG"] = t.phot_g_mean_mag + 5 * np.log10(t.parallax / 100.0)
    red = t.bp_rp > 1.0
    # "main sequence" was not defined in the preregistration. Fixed before any z was looked at: fainter than the line
    # M_G = 2.0 + 2.9 (BP-RP), which runs about 0.6 mag above the main sequence and below the subgiant and giant branches.
    ms = t.MG > 2.0 + 2.9 * t.bp_rp
    groups = {"luminous_giants": red & (t.MG < -1), "clump_giants": red & t.MG.between(0, 1.5),
              "m_dwarfs": ms & (t.bp_rp > 1.8), "fg_dwarfs": ms & t.bp_rp.between(0.5, 0.8)}
    res = {k: {"n": int(v.sum()), "n_abs_z_gt_5": int((t.z[v].abs() > 5).sum()),
               "frac": float((t.z[v].abs() > 5).mean()) if v.sum() else None,
               "robust_std_z": robust_std(t.z[v].to_numpy()) if v.sum() > 10 else None} for k, v in groups.items()}

    def one_sided(a: str, b: str) -> float | None:
        if not res[a]["n"] or not res[b]["n"]:
            return None
        table = [[res[a]["n_abs_z_gt_5"], res[a]["n"] - res[a]["n_abs_z_gt_5"]],
                 [res[b]["n_abs_z_gt_5"], res[b]["n"] - res[b]["n_abs_z_gt_5"]]]
        return float(sps.fisher_exact(table, alternative="greater").pvalue)

    pa, pb = one_sided("luminous_giants", "clump_giants"), one_sided("m_dwarfs", "fg_dwarfs")
    out["T4"] = {"groups": res, "p_a_giants": pa, "p_b_dwarfs": pb,
                 "pass_a": bool(pa is not None and pa < 0.01), "pass_b": bool(pb is not None and pb < 0.01),
                 "note": "Fisher's exact test, one-sided (the preregistration said binomial; with two groups this is it)"}

    one.to_parquet(WORK / "stars.parquet", index=False)
    (WORK / "measure.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
