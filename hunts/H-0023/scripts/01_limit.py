"""H-0023: the H-0012 null as a limit on the failed-supernova fraction.

    uv run python hunts/H-0023/scripts/01_limit.py

Everything is fixed in ../PREREGISTRATION.md (written first). Inputs are H-0012's on-disk products
only; nothing is fetched and no H-0012 pipeline is rerun:

    hunts/H-0012/work/targets_10mpc.csv              galaxies, UNGC distances, log SFR
    hunts/H-0012/work/triage_h0012a_v2_summary.json  candidates per galaxy (injection eligibility)
    hunts/H-0012/work/injection_h0012a_v2.csv        ranking injection: 8,000 synthetic fades
    hunts/H-0012/work/completeness_{M31,NGC6946}.json raw-image injection: candidate creation
    hunts/H-0012/work/mask_census_v2.csv             masked light, 7 galaxies
    hunts/H-0012/work/triage_h0012b_benchmarks.csv   supernovae recorded in the sample (model M2)
    ~/oddsky-runs/h0012a/<tile>/report.json          OPTIONAL, outside the repo: epochs per galaxy

Outputs (hunts/H-0023/work/): ingredients.json, efficiency_cells.csv, completeness_nodes.csv,
per_galaxy.csv, variants.csv, expected_vs_f.csv, limits.json, and epochs_per_galaxy.csv if the
run directory is present.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from oddsky.analysis import ratelimit as rl

HERE = Path(__file__).resolve().parents[1]
H12 = HERE.parent / "H-0012" / "work"
OUT = HERE / "work"
RUN_DIR = Path("~/oddsky-runs/h0012a").expanduser()

SEED = 23
DRAWS = 20_000
CL = 0.90
BAYES_THIN = 10  # posterior grids use every 10th sorted exposure draw (2,000 of 20,000)

# --- rate model (PREREGISTRATION section 3)
IMF_SLOPE = 2.35  # Salpeter
IMF_RANGE = (0.1, 100.0)  # Msun, the range the SFR calibration integrates over
CC_RANGE = (8.0, 100.0)  # Msun, stars that undergo core collapse
RATE_SIGMA_DEX = 0.2
SN_WINDOW_YR = 15.0  # 2009.5-2024.5, the benchmark list's stated window
CC_TYPES = ("SN II", "SN IIP", "SN IIL", "SN IIb", "SN IIn", "SN IIn-pec", "SN Ib", "SN Ic",
            "SN Ic-BL", "SN Ibn", "SN Ib/c")

# --- efficiency model (section 5)
DIST_EDGES = (0.0, 2.0, 5.0, 8.0, 11.0)
L_NODES = (4e3, 1e4, 2.5e4, 6e4)  # pre-event nu L_nu (W1), L_sun: the injection grid
KINDS = ("DS1", "BH1")
SHAPE_OF = {"DS1": "ds1", "BH1": "vanish"}  # completeness.py shape per injection template
T_WINDOW = {"DS1": (2012.5, 2020.0), "BH1": (2010.8, 2019.0)}  # merge_triage.injection_recovery
T_FULL = (2010.0, 2024.5)
MIN_CANDIDATES = 3  # merge_triage.injection_recovery: hosts from galaxies with >= 3 candidates
A_DEFAULT = 0.94  # H-0012 README: masks remove about 6% of NGC 6946's search area

# --- photometry constants, as hunts/H-0012/scripts/merge_triage.py
LAMBDA_W1_UM = 3.368
C_UM_HZ = 2.99792458e14
LSUN_W = 3.828e26
MPC_M = 3.0856775814913673e22
F0_W1_JY = 309.54
HC_OVER_K_UM_K = 14387.77


def cc_per_msun() -> float:
    """Stars in CC_RANGE per solar mass formed, power-law IMF over IMF_RANGE."""
    a = IMF_SLOPE
    num = (CC_RANGE[0] ** (1 - a) - CC_RANGE[1] ** (1 - a)) / (a - 1)
    den = (IMF_RANGE[1] ** (2 - a) - IMF_RANGE[0] ** (2 - a)) / (2 - a)
    return num / den


def w1_fraction(t_eff: float) -> float:
    """nu L_nu at W1 over L_bol for a blackbody of temperature t_eff."""
    x = HC_OVER_K_UM_K / (LAMBDA_W1_UM * t_eff)
    return 15.0 / math.pi**4 * x**4 / math.expm1(x)


def w1_ujy(l_w1: np.ndarray, dist_mpc: float) -> np.ndarray:
    """W1 flux density (uJy) of nu L_nu = l_w1 (L_sun) at dist_mpc."""
    nu = C_UM_HZ / LAMBDA_W1_UM
    return l_w1 * LSUN_W / (4 * math.pi * (dist_mpc * MPC_M) ** 2 * nu) * 1e26 * 1e6


@dataclass(frozen=True)
class Progenitor:
    key: str
    label: str
    l_w1: tuple[float, ...]  # equally weighted quadrature points, L_sun


def progenitors() -> dict[str, Progenitor]:
    rsg, ysg = w1_fraction(3500.0), w1_fraction(5500.0)

    def uniform(lo: float, hi: float, n: int = 41) -> tuple[float, ...]:
        return tuple(float(rsg * 10**x) for x in np.linspace(lo, hi, n))

    return {
        "P1": Progenitor("P1", "missing RSGs, log L 5.1-5.5, 3500 K", uniform(5.1, 5.5)),
        "P2": Progenitor("P2", "all RSGs, log L 4.5-5.5, 3500 K", uniform(4.5, 5.5)),
        "P3": Progenitor("P3", "bare yellow supergiant, log L 5.0, 5500 K", (ysg * 1e5,)),
        "P4": Progenitor("P4", "DS1 twin, nu L_nu(W1) = 1.6e4", (1.6e4,)),
    }


@dataclass(frozen=True)
class Config:
    """One row of the variants table. Defaults are the preregistered baseline."""

    name: str = "baseline"
    progenitor: str = "P1"
    n_review: int = 30
    xmatch: str = "clean"
    pool: str = "both"  # both | quiet | any
    kind: str = "mean"  # mean | DS1 | BH1
    detection: str = "lowest"  # lowest | none (D = 1)
    a_default: float = A_DEFAULT
    unmeasured: str = "zero"  # zero | bin
    time: str = "window"  # window | full
    triage: str = "measured"  # measured | perfect (Tr = 1; a ceiling, not a variant of the search)
    perfect: bool = False  # efficiency 1 everywhere: the core collapses in the sample


# ------------------------------------------------------------------------------ inputs


def load_galaxies() -> pd.DataFrame:
    t = pd.read_csv(H12 / "targets_10mpc.csv")
    per = json.loads((H12 / "triage_h0012a_v2_summary.json").read_text())["per_galaxy"]
    inj = pd.read_csv(H12 / "injection_h0012a_v2.csv", usecols=["galaxy", "dist_mpc"])
    d_inj = inj.drop_duplicates("galaxy").set_index("galaxy").dist_mpc
    cen = pd.read_csv(H12 / "mask_census_v2.csv").set_index("galaxy")
    g = pd.DataFrame({"galaxy": t.Name, "dist_ungc": t.Dist, "log_sfr": t.logSFR,
                      "sfr_basis": t.sfr_basis, "separate_project": t.separate_project.astype(bool)})
    g["sfr"] = np.where(g.log_sfr.notna(), 10.0 ** g.log_sfr.fillna(0.0), 0.0)
    g["dist"] = g.galaxy.map(d_inj).fillna(g.dist_ungc)
    g["dist_source"] = np.where(g.galaxy.isin(d_inj.index), "injection file", "UNGC")
    g["n_candidates"] = g.galaxy.map({k: v["n"] for k, v in per.items()}).fillna(0).astype(int)
    g["in_injection"] = g.galaxy.isin(d_inj.index)
    g["searched"] = ~g.separate_project
    g["measured"] = g.searched & (g.n_candidates >= MIN_CANDIDATES)
    g["light_masked"] = g.galaxy.map(cen.light_masked_v1)
    g["dist_bin"] = np.clip(np.digitize(g.dist, DIST_EDGES[1:-1], right=True), 0, 3)
    return g


def triage_cells(n_review: int, xmatch: str, pool: str) -> tuple[np.ndarray, np.ndarray]:
    """(k, n) of shape (4 distance bins, 4 luminosity nodes, 2 templates)."""
    inj = pd.read_csv(H12 / "injection_h0012a_v2.csv")
    inj = inj[inj.inj_xmatch == xmatch]
    if pool != "both":
        inj = inj[inj.inj_pool == pool]
    b = np.clip(np.digitize(inj.dist_mpc, DIST_EDGES[1:-1], right=True), 0, 3)
    hit = (inj.inj_rank_v2.to_numpy(float) <= n_review)
    k = np.zeros((4, len(L_NODES), 2))
    n = np.zeros_like(k)
    for ki, kind in enumerate(KINDS):
        for li, lw in enumerate(L_NODES):
            m = ((inj.inj_kind == kind) & (inj.inj_Lw1 == lw)).to_numpy()
            for bi in range(4):
                mm = m & (b == bi)
                k[bi, li, ki], n[bi, li, ki] = hit[mm].sum(), mm.sum()
    return k, n


def completeness_cells() -> list[dict]:
    """Per measured region: uJy nodes (ascending) and (k, n) of shape (nodes, 2 templates)."""
    out = []
    for gal in ("M31", "NGC6946"):
        d = json.loads((H12 / f"completeness_{gal}.json").read_text())
        mags = d["mags_w1"]
        u = np.asarray(d["uJy"], float)
        order = np.argsort(u)
        for reg, r in d["regions"].items():
            npos = r["n_positions"]
            frac = np.array([[r["recovery"][f"{SHAPE_OF[kind]}|{m}"]["union"] for kind in KINDS]
                             for m in mags])[order]
            out.append({"region": f"{gal} {reg}", "ujy": u[order], "k": np.rint(frac * npos),
                        "n": np.full_like(frac, npos)})
    return out


# ------------------------------------------------------------------------------ the model


def interp_weights(x: np.ndarray, nodes: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Linear interpolation in log x on `nodes`: (lower index, weight of upper, scale).

    Below the first node the scale is 0 (efficiency zero outside the measured region); above the
    last node the last node's value is used (no credit for extra brightness)."""
    lx, ln = np.log(x), np.log(nodes)
    i = np.clip(np.searchsorted(ln, lx, side="right") - 1, 0, len(nodes) - 2)
    w = np.clip((lx - ln[i]) / (ln[i + 1] - ln[i]), 0.0, 1.0)
    scale = np.where(lx < ln[0] - 1e-12, 0.0, 1.0)
    return i, w, scale


def exposure_draws(cfg: Config, gal: pd.DataFrame, k_cc: float) -> dict:
    """Monte Carlo draws of the exposure E (core collapses found if all of them failed).

    Common random numbers: every configuration starts from the same seed, so two variants differ
    by their model, not by their noise."""
    rng = np.random.default_rng(SEED)
    prog = progenitors()[cfg.progenitor]
    l_w1 = np.asarray(prog.l_w1)
    rate_factor = rl.lognormal_factor(RATE_SIGMA_DEX, DRAWS, rng)
    sn_gamma_unit = rng.random(DRAWS)  # reused by M2 through the Gamma quantile function

    k, n = triage_cells(cfg.n_review, cfg.xmatch, cfg.pool)
    tr = rl.beta_efficiency(k, n, DRAWS, rng)  # (S, bin, node, kind)
    if cfg.triage == "perfect":
        tr = np.ones_like(tr)
    regions = completeness_cells()
    det = [rl.beta_efficiency(r["k"], r["n"], DRAWS, rng) for r in regions]  # each (S, node, kind)
    if cfg.detection == "none":
        det = [np.ones_like(d) for d in det]

    i_l, w_l, s_l = interp_weights(l_w1, np.asarray(L_NODES))
    tr_l = (tr[:, :, i_l, :] * (1 - w_l)[None, None, :, None]
            + tr[:, :, i_l + 1, :] * w_l[None, None, :, None]) * s_l[None, None, :, None]

    years = {kd: (T_FULL[1] - T_FULL[0]) if cfg.time == "full" else (T_WINDOW[kd][1] - T_WINDOW[kd][0])
             for kd in KINDS}
    kinds = list(KINDS) if cfg.kind == "mean" else [cfg.kind]
    kidx = [KINDS.index(kd) for kd in kinds]
    t_kind = np.array([years[kd] for kd in kinds])

    a_g = np.where(gal.light_masked.notna(), 1.0 - gal.light_masked.fillna(0.0), cfg.a_default)
    use = gal.searched.to_numpy() if cfg.unmeasured == "bin" else gal.measured.to_numpy()
    e = np.zeros(DRAWS)  # sum over galaxies of SFR x T x efficiency, averaged over templates
    eff_med = np.zeros(len(gal))
    contrib = np.zeros(len(gal))
    for gi, row in enumerate(gal.itertuples(index=False)):
        if not use[gi] or row.sfr <= 0:
            continue
        if cfg.perfect:
            eps = np.ones((DRAWS, len(kinds)))
        else:
            d = None  # (S, L, kind): the lowest of the measured regions' curves at this flux
            for r, dr in zip(regions, det, strict=True):
                i_f, w_f, s_f = interp_weights(w1_ujy(l_w1, row.dist), r["ujy"])
                dd = (dr[:, i_f, :] * (1 - w_f)[None, :, None]
                      + dr[:, i_f + 1, :] * w_f[None, :, None]) * s_f[None, :, None]
                d = dd if d is None else np.minimum(d, dd)
            eps = a_g[gi] * (d[:, :, kidx] * tr_l[:, row.dist_bin][:, :, kidx]).mean(axis=1)
        per_draw = row.sfr * (eps * t_kind[None, :]).mean(axis=1)
        e += per_draw
        eff_med[gi] = float(np.median(eps.mean(axis=1)))
        contrib[gi] = float(np.median(per_draw)) * k_cc
    t_mean = float(t_kind.mean())
    sfr_searched = float(gal.sfr[gal.searched].sum())
    return {"E": e * k_cc * rate_factor, "E_fixed_rate": e * k_cc, "eff_median": eff_med,
            "contrib": contrib, "years": t_mean, "sn_unit": sn_gamma_unit,
            # SFR-weighted mean efficiency over every searched galaxy, per draw (for M2)
            "eff_bar": e / (sfr_searched * t_mean)}


def odds(f: np.ndarray) -> np.ndarray:
    return f / (1.0 - f)


def summarise(cfg: Config, gal: pd.DataFrame, k_cc: float, n_sn: int) -> tuple[dict, dict]:
    from scipy import stats

    x = exposure_draws(cfg, gal, k_cc)
    e = x["E"]
    row = {**asdict(cfg), "years": x["years"],
           "E_median": float(np.median(e)), "E_p16": float(np.quantile(e, 0.16)),
           "E_p84": float(np.quantile(e, 0.84)), "E_mean": float(np.mean(e)),
           "eff_bar_median": float(np.median(x["eff_bar"]))}
    thin = np.sort(e)[BAYES_THIN // 2::BAYES_THIN]  # every 10th order statistic, for the posterior grid
    for n in (0, 1, 2):
        row[f"f90_classical_n{n}"] = rl.rate_upper_limit(n, float(np.median(e)), CL)
        row[f"f90_marginal_n{n}"] = m = rl.marginal_upper_limit(n, e, CL)
        row[f"f90_bayes_flat_n{n}"] = rl.bayes_upper_limit(n, thin, CL, prior="flat", rate_max=1.0)
        row[f"informative_n{n}"] = bool(m < 1.0)
    row["f90_bayes_jeffreys_n0"] = rl.bayes_upper_limit(0, thin, CL, prior="jeffreys", rate_max=1.0)
    row["f90_prior_only_flat"] = rl.prior_upper_limit(CL, "flat", 1.0)
    # M2: exposure normalised to recorded supernovae
    sn = stats.gamma.ppf(x["sn_unit"], n_sn + 1)
    e2 = sn * (x["years"] / SN_WINDOW_YR) * x["eff_bar"]
    row["M2_E_median"] = float(np.median(e2))
    row["M2_E_p16"], row["M2_E_p84"] = (float(np.quantile(e2, q)) for q in (0.16, 0.84))
    for n in (0, 1):
        c, b = rl.transformed_upper_limit(n, np.sort(e2)[BAYES_THIN // 2::BAYES_THIN], odds, CL)
        row[f"M2_f90_marginal_n{n}"] = c
        row[f"M2_f90_bayes_flat_n{n}"] = b
    return row, x


def epochs_per_galaxy() -> pd.DataFrame | None:
    """Epoch counts per galaxy from the run reports, if that directory (outside the repo) exists."""
    if not RUN_DIR.is_dir():
        return None
    rows = []
    for rep in sorted(RUN_DIR.glob("*/report.json")):
        d = json.loads(rep.read_text())
        for galaxy in d.get("galaxies", {}):
            rows.append({"galaxy": galaxy, "tile": d.get("tile"), "n_epochs": len(d.get("epochs", []))})
    return pd.DataFrame(rows) if rows else None


def clean(o):
    """JSON without NaN/inf (written as strings) and without numpy types."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, list | tuple):
        return [clean(v) for v in o]
    if isinstance(o, np.bool_ | bool):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, float | np.floating):
        v = float(o)
        return v if math.isfinite(v) else ("inf" if v > 0 else "nan" if v != v else "-inf")
    return o


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    gal = load_galaxies()
    k_cc = cc_per_msun()
    bench = pd.read_csv(H12 / "triage_h0012b_benchmarks.csv")
    cc = bench[bench.type.isin(CC_TYPES)]
    n_sn = int(len(cc))
    progs = progenitors()

    # --- ingredients
    pd.DataFrame([{"region": r["region"], "template": KINDS[t], "shape": SHAPE_OF[KINDS[t]],
                   "uJy": r["ujy"][j], "recovered": int(r["k"][j, t]), "injected": int(r["n"][j, t])}
                  for r in completeness_cells() for j in range(len(r["ujy"])) for t in range(2)]
                 ).to_csv(OUT / "completeness_nodes.csv", index=False, float_format="%.5g")
    cells = []
    for n_review in (10, 30, 100):
        for xm in ("clean", "inherit"):
            for pool in ("both", "quiet", "any"):
                k, n = triage_cells(n_review, xm, pool)
                for bi in range(4):
                    for li, lw in enumerate(L_NODES):
                        for ki, kind in enumerate(KINDS):
                            cells.append({"n_review": n_review, "xmatch": xm, "pool": pool,
                                          "dist_lo": DIST_EDGES[bi], "dist_hi": DIST_EDGES[bi + 1],
                                          "L_w1": lw, "template": kind, "recovered": int(k[bi, li, ki]),
                                          "injected": int(n[bi, li, ki]),
                                          "fraction": k[bi, li, ki] / max(n[bi, li, ki], 1)})
    pd.DataFrame(cells).to_csv(OUT / "efficiency_cells.csv", index=False, float_format="%.4g")
    ep = epochs_per_galaxy()
    if ep is not None:
        ep.to_csv(OUT / "epochs_per_galaxy.csv", index=False)

    searched, measured = gal[gal.searched], gal[gal.measured]
    ingredients = {
        "preregistration": "hunts/H-0023/PREREGISTRATION.md",
        "seed": SEED, "draws": DRAWS, "cl": CL,
        "k_cc_per_msun": k_cc, "imf": {"slope": IMF_SLOPE, "range": IMF_RANGE, "cc_range": CC_RANGE},
        "rate_sigma_dex": RATE_SIGMA_DEX,
        "w1_fraction_3500K": w1_fraction(3500.0), "w1_fraction_5500K": w1_fraction(5500.0),
        "progenitors": {p.key: {"label": p.label, "l_w1_min": min(p.l_w1), "l_w1_max": max(p.l_w1)}
                        for p in progs.values()},
        "n_targets": int(len(gal)), "n_searched": int(len(searched)),
        "n_no_sfr": int(gal.log_sfr.isna().sum()),
        "n_measured": int(len(measured)), "n_in_injection_file": int(gal.in_injection.sum()),
        "sfr_total_searched": float(searched.sfr.sum()), "sfr_total_measured": float(measured.sfr.sum()),
        "sfr_fraction_measured": float(measured.sfr.sum() / searched.sfr.sum()),
        "sfr_separate_project": float(gal.sfr[gal.separate_project].sum()),
        "cc_per_year_searched": float(k_cc * searched.sfr.sum()),
        "cc_per_century_searched": float(100 * k_cc * searched.sfr.sum()),
        "sfr_by_distance_bin_searched": {f"{DIST_EDGES[b]:g}-{DIST_EDGES[b + 1]:g}":
                                         float(searched.sfr[searched.dist_bin == b].sum()) for b in range(4)},
        "sfr_by_distance_bin_measured": {f"{DIST_EDGES[b]:g}-{DIST_EDGES[b + 1]:g}":
                                         float(measured.sfr[measured.dist_bin == b].sum()) for b in range(4)},
        "time_windows": T_WINDOW, "time_full": T_FULL,
        "n_cc_sn_benchmarks": n_sn, "cc_sn_types": cc.type.value_counts().to_dict(),
        "cc_sn_names": sorted(cc.name.tolist()), "cc_sn_window_yr": SN_WINDOW_YR,
        "cc_sn_first_last": [str(cc.disc.min()), str(cc.disc.max())],
        "cc_sn_per_year_observed": n_sn / SN_WINDOW_YR,
        "cc_sn_expected_from_sfr_15yr": float(k_cc * searched.sfr.sum() * SN_WINDOW_YR),
        "mask_census": gal[gal.light_masked.notna()].set_index("galaxy").light_masked.to_dict(),
        "a_default": A_DEFAULT,
        "epochs_per_galaxy": None if ep is None else {
            "source": str(RUN_DIR) + "/*/report.json (outside the repo)",
            "n_galaxy_tile_rows": int(len(ep)), "min": int(ep.n_epochs.min()),
            "median": float(ep.n_epochs.median()), "max": int(ep.n_epochs.max())},
    }

    # --- variants
    base = Config()
    variants = [
        base,
        replace(base, name="progenitor P2", progenitor="P2"),
        replace(base, name="progenitor P3", progenitor="P3"),
        replace(base, name="progenitor P4", progenitor="P4"),
        replace(base, name="N_review 10", n_review=10),
        replace(base, name="N_review 100", n_review=100),
        replace(base, name="xmatch inherit", xmatch="inherit"),
        replace(base, name="quiet hosts only", pool="quiet"),
        replace(base, name="any hosts only", pool="any"),
        replace(base, name="DS1 template only", kind="DS1"),
        replace(base, name="BH1 template only", kind="BH1"),
        replace(base, name="D = 1 (no candidate-creation loss)", detection="none"),
        replace(base, name="masked 20% elsewhere", a_default=0.80),
        replace(base, name="unmeasured galaxies get bin efficiency", unmeasured="bin"),
        replace(base, name="T = 14.5 yr", time="full"),
        replace(base, name="everything optimistic (upper bound)", n_review=100, pool="quiet",
                detection="none", unmeasured="bin", time="full"),
        replace(base, name="everything optimistic, P2", progenitor="P2", n_review=100, pool="quiet",
                detection="none", unmeasured="bin", time="full"),
        replace(base, name="ceiling: perfect triage (Tr = 1)", triage="perfect"),
        replace(base, name="ceiling: perfect triage, all galaxies", triage="perfect", unmeasured="bin"),
        replace(base, name="ceiling: efficiency 1, measured galaxies", perfect=True),
        replace(base, name="ceiling: efficiency 1, all searched galaxies", perfect=True, unmeasured="bin"),
    ]
    rows, base_x = [], None
    for cfg in variants:
        row, x = summarise(cfg, gal, k_cc, n_sn)
        rows.append(row)
        if cfg.name == "baseline":
            base_x = x
        print(f"{cfg.name:48s} E = {row['E_median']:.3f} [{row['E_p16']:.3f}, {row['E_p84']:.3f}]"
              f"  f90(n=0) marg = {row['f90_marginal_n0']:.3g}  M2 E = {row['M2_E_median']:.3f}")
    var = pd.DataFrame(rows)
    var.to_csv(OUT / "variants.csv", index=False, float_format="%.5g")

    # --- expected detections against f
    fs = (0.05, 0.1, 0.14, 0.16, 0.2, 0.3, 0.5, 1.0)
    exp_rows = []
    for r in rows:
        for f in fs:
            exp_rows.append({"variant": r["name"], "f": f, "N_median": f * r["E_median"],
                             "N_p16": f * r["E_p16"], "N_p84": f * r["E_p84"],
                             "P_zero_at_median": math.exp(-f * r["E_median"]),
                             "M2_N_median": (f / (1 - f) * r["M2_E_median"]) if f < 1 else float("inf")})
    pd.DataFrame(exp_rows).to_csv(OUT / "expected_vs_f.csv", index=False, float_format="%.5g")

    # --- per galaxy (baseline)
    pg = gal[["galaxy", "dist", "dist_source", "dist_ungc", "log_sfr", "sfr", "sfr_basis", "searched",
              "n_candidates", "measured", "in_injection", "light_masked"]].copy()
    pg["cc_per_century"] = 100 * k_cc * pg.sfr
    pg["eff_baseline_P1"] = base_x["eff_median"]
    pg["E_contribution"] = base_x["contrib"]
    pg["E_share"] = pg.E_contribution / max(pg.E_contribution.sum(), 1e-300)
    pg.sort_values("E_contribution", ascending=False).to_csv(OUT / "per_galaxy.csv", index=False,
                                                             float_format="%.5g")
    top = pg.sort_values("E_contribution", ascending=False).head(8)

    # --- what would tighten it: the exposure a 90% limit of f needs
    b = rows[0]
    limits = {
        "ingredients": ingredients,
        "baseline": b,
        "uninformative_n0": not b["informative_n0"],
        "E_needed": {"any limit (f90 < 1, n=0)": rl.poisson_upper_limit(0, CL),
                     "f90 = 0.35 (n=0)": rl.poisson_upper_limit(0, CL) / 0.35,
                     "f90 = 0.35 (n=1)": rl.poisson_upper_limit(1, CL) / 0.35},
        "factor_short_of_any_limit": rl.poisson_upper_limit(0, CL) / b["E_median"],
        "factor_short_of_0.35": rl.poisson_upper_limit(0, CL) / 0.35 / b["E_median"],
        "top_galaxies_baseline": top[["galaxy", "dist", "sfr", "eff_baseline_P1", "E_contribution",
                                      "E_share"]].to_dict("records"),
        "variants": {r["name"]: {k: r[k] for k in r if k.startswith(("E_", "f90", "M2", "informative",
                                                                   "eff_bar", "years"))} for r in rows},
    }
    (OUT / "ingredients.json").write_text(json.dumps(clean(ingredients), indent=1))
    (OUT / "limits.json").write_text(json.dumps(clean(limits), indent=1))
    print(f"\nk_cc = {k_cc:.5f} /Msun; SFR searched = {ingredients['sfr_total_searched']:.2f} Msun/yr "
          f"({ingredients['sfr_fraction_measured']:.0%} in measured galaxies); "
          f"{ingredients['cc_per_century_searched']:.1f} core collapses per century; "
          f"{n_sn} CC SNe recorded in {SN_WINDOW_YR:g} yr "
          f"(SFR predicts {ingredients['cc_sn_expected_from_sfr_15yr']:.1f})")
    print(f"baseline: E = {b['E_median']:.3f}; uninformative (n=0): {limits['uninformative_n0']}")


if __name__ == "__main__":
    main()
