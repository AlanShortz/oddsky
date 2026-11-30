"""Test B1, B2, B5: predict PHAT and PHATTER artificial stars for held-out fields, a held-out galaxy and a held-out camera.

    uv run python -I hunts/H-0027/scripts/04_test_b.py

Reads ~/oddsky-runs/h0027/features.parquet (03_features.py). Everything is as preregistered (PREREGISTRATION.md and its
amendment 1): cells are field × band × third of local density; e = model m50 − artificial-star m50.

Methods: M0 the fitted formula (oddsky.analysis.completeness); M1 gradient boosting; "nearest" the completeness curve of
the training field closest in median density; "olsen" the 2003 rule with nothing fitted (0.1 mag; 0.2 mag beside it).

Writes work/test_b_cells.csv, test_b_summary.csv, test_b_calibration.csv, test_b_kernel.csv, test_b_kernel_summary.csv,
test_b_colour.csv, test_b_b5.csv, m0_params.json, test_b.json.
"""

from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from oddsky.analysis import completeness as cp

RUN = pathlib.Path.home() / "oddsky-runs/h0027"
HERE = pathlib.Path(__file__).resolve().parents[1]
SEED = 20261129
RNG = np.random.default_rng(SEED)
BANDS = ("F475W", "F814W", "F160W")
FWHM = {"F475W": 0.09, "F814W": 0.10, "F160W": 0.15}
RAW = ["mag", "colour", "n814_20", "n814_22", "n814_24", "n160_195"]
MAX_FIT = 150_000


def third(g: pd.DataFrame) -> np.ndarray:
    return pd.qcut(g.n_ref.rank(method="first"), 3, labels=False).values + 1


def m50(mag, value) -> float:
    c = cp.curve(mag, value)
    return cp.crossing(c.mag, c.completeness)


def fit_m0(tr: pd.DataFrame, band: str, label: str) -> cp.Formula:
    s = tr.sample(min(len(tr), MAX_FIT), random_state=SEED)
    p = cp.fit_recovery(s.mag, s.n, s.v, s.f, s.recovered, band=band, trained_on=label)
    r = tr[tr.recovered]
    return cp.fit_kernel(p, r.mag, r.v, r.f, r.dmag)


def fit_m1(tr: pd.DataFrame) -> HistGradientBoostingClassifier:
    s = tr.sample(min(len(tr), MAX_FIT), random_state=SEED)
    return HistGradientBoostingClassifier(random_state=SEED).fit(s[RAW].values, s.recovered.values)


def nearest_field(tr: pd.DataFrame, te: pd.DataFrame) -> tuple:
    med = tr.groupby(["survey", "field"]).n_ref.median()
    key = (np.log10(med) - np.log10(te.n_ref.median())).abs().idxmin()
    return key, float(abs(np.log10(med[key]) - np.log10(te.n_ref.median())))


def photon_limit(tr: pd.DataFrame) -> float:
    """The 50% magnitude of the least crowded third of the least crowded training field."""
    med = tr.groupby(["survey", "field"]).n_ref.median()
    g = tr[(tr.survey == med.idxmin()[0]) & (tr.field == med.idxmin()[1])]
    g = g[third(g) == 1]
    return m50(g.mag, g.recovered)


def evaluate(tr: pd.DataFrame, te: pd.DataFrame, band: str, test: str, label: str, p_given: cp.Formula | None = None):
    """Score every method on one held-out field and band. Returns cell rows, per-star predictions, kernel rows."""
    te = te.copy()
    te["third"] = third(te)
    p = p_given or fit_m0(tr, band, label)
    te["p_m0"] = cp.recovery(p, te.mag, te.n, te.v, te.f)
    te["inside"] = cp.in_domain(p, te.mag, te.n, te.v, te.f)
    te["p_m1"] = fit_m1(tr).predict_proba(te[RAW].values)[:, 1] if p_given is None else np.nan
    (ns, nf), d_near = nearest_field(tr, te)
    near = tr[(tr.survey == ns) & (tr.field == nf)]
    nc = cp.curve(near.mag, near.recovered)
    te["p_nearest"] = np.interp(te.mag, nc.mag, nc.completeness, left=nc.completeness.iloc[0], right=0.0)
    mphot = photon_limit(tr)
    sig = cp.olsen_sigma(te.mag, te.v, FWHM[band])
    te["p_olsen"] = ((sig < 0.1) & (te.mag < mphot)).astype(float)
    te["p_olsen02"] = ((sig < 0.2) & (te.mag < mphot)).astype(float)
    # not preregistered (added after a partial run showed the 0.1 mag rule sits magnitudes bright): the same rule with its
    # one threshold chosen on the training stars, i.e. the 2003 formula with one fitted number
    s = tr.sample(min(len(tr), 50_000), random_state=SEED)
    sig_tr = cp.olsen_sigma(s.mag, s.v, FWHM[band])
    grid = np.geomspace(0.05, 5.0, 60)
    best = grid[int(np.argmin([np.mean((((sig_tr < g) & (s.mag < mphot)).astype(float) - s.recovered) ** 2) for g in grid]))]
    te["p_olsenfit"] = ((sig < best) & (te.mag < mphot)).astype(float)
    cells = []
    for t, g in te.groupby("third"):
        truth = m50(g.mag, g.recovered)
        row = {"test": test, "survey": g.survey.iloc[0], "field": int(g.field.iloc[0]), "band": band, "third": int(t), "n": len(g), "n_ref": float(g.n_ref.median()),
               "m50_ast": truth, "nearest": f"{ns} {nf}", "d_density_dex": d_near, "inside_domain": float(g.inside[(g.mag - truth).abs() < 1].mean()) if np.isfinite(truth) else np.nan}
        row["olsen_fitted_threshold"] = float(best)
        for meth in ("m0", "m1", "nearest", "olsen", "olsen02", "olsenfit"):
            row[f"m50_{meth}"] = m50(g.mag, g[f"p_{meth}"]) if g[f"p_{meth}"].notna().all() else np.nan
        cells.append(row)
        te.loc[g.index, "m50_cell"] = truth
    # the kernel: offset and scatter of the recovered, in bins of 0.5 mag × density third
    kern = []
    rec = te[te.recovered]
    nk = cp.kernel_table(near[near.recovered].mag, near[near.recovered].dmag)
    for t, g in rec.groupby("third"):
        g = g.assign(b=np.floor(g.mag / 0.5))
        for b, h in g.groupby("b"):
            if len(h) < 200:
                continue
            p16, p50, p84 = np.percentile(h.dmag, [16, 50, 84])
            sc_pred = cp.scatter(p, h.mag, h.v, h.f)
            off_pred = cp.offset(p, h.mag, h.v, h.f)
            kern.append({"test": test, "survey": h.survey.iloc[0], "field": int(h.field.iloc[0]), "band": band, "third": int(t), "mag": (b + 0.5) * 0.5, "n": len(h),
                         "offset": p50, "scatter": (p84 - p16) / 2, "asymmetry": (p84 - p50) / max(p50 - p16, 1e-6),
                         "beyond_3_sigma": float((np.abs(h.dmag - off_pred) > 3 * sc_pred).mean()),
                         "offset_m0": float(np.median(off_pred)), "scatter_m0": float(np.median(sc_pred)),
                         "offset_nearest": float(np.interp((b + 0.5) * 0.5, nk.mag, nk.offset)) if len(nk) else np.nan,
                         "scatter_nearest": float(np.interp((b + 0.5) * 0.5, nk.mag, nk.scatter)) if len(nk) else np.nan})
    keep = ["survey", "field", "band", "third", "mag", "colour", "recovered", "p_m0", "p_m1", "p_nearest", "m50_cell", "inside"]
    return cells, te[keep].assign(test=test), kern, p


def boot(x: np.ndarray, n: int = 2000) -> tuple[float, float]:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return np.nan, np.nan
    b = [np.median(x[RNG.integers(0, len(x), len(x))]) for _ in range(n)]
    return float(np.percentile(b, 16)), float(np.percentile(b, 84))


def summarise(cells: pd.DataFrame, stars: pd.DataFrame, young: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, cal = [], []
    cells = cells.assign(young=[young[(s, f)] for s, f in zip(cells.survey, cells.field, strict=True)])
    for test, c in cells.groupby("test"):
        ok = c[np.isfinite(c.m50_ast)]
        st = stars[(stars.test == test) & ((stars.mag - stars.m50_cell).abs() < 3)]
        subsets = [("all", ok)] + [(b, ok[ok.band == b]) for b in BANDS] + [("young fields", ok[ok.young]), ("old fields", ok[~ok.young]),
                                                                           ("inside training domain", ok[ok.inside_domain >= 0.9]), ("outside training domain", ok[ok.inside_domain < 0.9])]
        for label, sub in subsets:
            if not len(sub):
                continue
            row = {"test": test, "cells": label, "n_cells": len(sub), "n_no_ast_m50": int((~np.isfinite(c.m50_ast)).sum())}
            for meth in ("m0", "m1", "nearest", "olsen", "olsen02", "olsenfit"):
                e = (sub[f"m50_{meth}"] - sub.m50_ast).values
                if not np.isfinite(e).any():
                    continue
                lo, hi = boot(np.abs(e))
                row |= {f"{meth}_median_abs": float(np.nanmedian(np.abs(e))), f"{meth}_lo": lo, f"{meth}_hi": hi, f"{meth}_p90": float(np.nanpercentile(np.abs(e), 90)),
                        f"{meth}_median_signed": float(np.nanmedian(e)), f"{meth}_no_prediction": int((~np.isfinite(e)).sum())}
            if label == "all":
                for meth in ("m0", "m1", "nearest"):
                    if st[f"p_{meth}"].notna().all() and len(st):
                        ece, tab = cp.calibration_error(st[f"p_{meth}"], st.recovered)
                        row[f"{meth}_calibration_error"] = ece
                        cal.append(tab.assign(test=test, method=meth))
            rows.append(row)
    return pd.DataFrame(rows), pd.concat(cal)


def main() -> None:
    feat = pd.read_parquet(RUN / "features.parquet")
    fl = pd.read_csv(HERE / "work/fields.csv")
    young = {(r.survey, r.field): bool(r.young) for r in fl.itertuples()}
    phat, phatter = feat[feat.survey == "phat"], feat[feat.survey == "phatter"]
    cells, stars, kern, params = [], [], [], {}
    for band in BANDS:
        a, m = phat[phat.band == band], phatter[phatter.band == band]
        for f in sorted(a.field.unique()):                                   # B1: leave one PHAT field out
            c, s, k, _ = evaluate(a[a.field != f], a[a.field == f], band, "B1 held-out field", f"PHAT fields except {f}, {band}")
            cells += c
            stars.append(s)
            kern += k
            print("B1", band, f, [(r["third"], round(r["m50_ast"], 2), round(r["m50_m0"], 2), round(r["m50_m1"], 2), round(r["m50_nearest"], 2), round(r["m50_olsen"], 2)) for r in c], flush=True)
        p_all = fit_m0(a, band, f"PHAT (M31, Williams et al. 2014 reduction), six fields, {band}")
        params[band] = json.loads(p_all.to_json())
        for f in sorted(m.field.unique()):                                   # B2: M31 to M33, nothing refitted
            c, s, k, _ = evaluate(a, m[m.field == f], band, "B2 sister survey (M31 to M33)", "")
            cells += c
            stars.append(s)
            kern += k
            print("B2", band, f, [(r["third"], round(r["m50_ast"], 2), round(r["m50_m0"], 2), round(r["m50_m1"], 2), round(r["m50_nearest"], 2), round(r["m50_olsen"], 2)) for r in c], flush=True)
    # B5: the F814W formula carried to F160W: crowding areas × (0.15/0.10)², sky term from the least crowded field alone
    p814 = cp.Formula.from_json(json.dumps(params["F814W"]))
    a160, m160 = phat[phat.band == "F160W"], phatter[phatter.band == "F160W"]
    ratio = FWHM["F160W"] / FWHM["F814W"]
    f0 = a160[a160.field == 0]
    s0 = cp.fit_recovery(f0.mag, f0.n, f0.v, f0.f, f0.recovered, fixed={"c1": p814.c1, "ac": p814.ac * ratio ** 2, "ab": p814.ab * ratio ** 2, "p0": p814.p0, "w": p814.w}).s0
    p160 = p814.scaled_to_psf(ratio, s0, "F160W")
    params["F160W carried from F814W (B5)"] = json.loads(p160.to_json())
    b5 = []
    for name, t, flds in (("B5 held-out camera, M31", a160, [1, 2, 3, 4, 5]), ("B5 held-out camera, M33", m160, sorted(m160.field.unique()))):
        for f in flds:
            if not (t.field == f).any():
                raise SystemExit(f"{name}: no artificial stars for field {f}; run 03_features.py on complete data")
            c, s, _, _ = evaluate(a160[a160.field == 0], t[t.field == f], "F160W", name, "", p_given=p160)
            b5 += c
    b5 = pd.DataFrame(b5)
    cells, stars = pd.DataFrame(cells), pd.concat(stars, ignore_index=True)
    # the floor for B5: the F160W formula fitted directly (the B1 and B2 rows of the same cells)
    direct = cells[cells.band == "F160W"].set_index(["survey", "field", "third"]).m50_m0
    b5["m50_direct"] = [direct.get((r.survey, r.field, r.third), np.nan) for r in b5.itertuples()]
    b5.to_csv(HERE / "work/test_b_b5.csv", index=False)
    cells.to_csv(HERE / "work/test_b_cells.csv", index=False)
    summ, cal = summarise(cells, stars, young)
    summ.to_csv(HERE / "work/test_b_summary.csv", index=False)
    cal.to_csv(HERE / "work/test_b_calibration.csv", index=False)
    kern = pd.DataFrame(kern)
    kern.to_csv(HERE / "work/test_b_kernel.csv", index=False)
    ks = []
    for test, k in kern.groupby("test"):
        ks.append({"test": test, "bins": len(k), "offset_err_m0": float(np.median(np.abs(k.offset_m0 - k.offset))), "offset_err_nearest": float(np.nanmedian(np.abs(k.offset_nearest - k.offset))),
                   "scatter_ratio_m0": float(np.median(k.scatter_m0 / k.scatter)), "scatter_ratio_nearest": float(np.nanmedian(k.scatter_nearest / k.scatter)),
                   "scatter_ratio_m0_p10": float(np.percentile(k.scatter_m0 / k.scatter, 10)), "scatter_ratio_m0_p90": float(np.percentile(k.scatter_m0 / k.scatter, 90)),
                   "median_offset_observed": float(k.offset.median()), "most_negative_offset": float(k.offset.min()),
                   "beyond_3_sigma_median": float(k.beyond_3_sigma.median()), "asymmetry_median": float(k.asymmetry.median())})
    ks = pd.DataFrame(ks)
    ks.to_csv(HERE / "work/test_b_kernel_summary.csv", index=False)
    # M0's held-out residual against colour, for stars within 1 mag of their cell's m50
    nearlim = stars[(stars.mag - stars.m50_cell).abs() < 1].copy()
    nearlim["colour_third"] = nearlim.groupby(["test", "band"]).colour.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=False) + 1)
    col = nearlim.groupby(["test", "band", "colour_third"]).agg(n=("recovered", "size"), colour=("colour", "median"), observed=("recovered", "mean"), m0=("p_m0", "mean"), m1=("p_m1", "mean")).reset_index()
    col.to_csv(HERE / "work/test_b_colour.csv", index=False)
    (HERE / "work/m0_params.json").write_text(json.dumps(params, indent=1))
    # verdicts against the preregistered bars
    out = {}
    for test, med_bar, ece_bar, p90_bar in (("B1 held-out field", 0.15, 0.03, 0.40), ("B2 sister survey (M31 to M33)", 0.25, 0.05, None)):
        r = summ[(summ.test == test) & (summ.cells == "all")].iloc[0]
        for meth in ("m0", "m1"):
            beats = bool(r[f"{meth}_median_abs"] < r.nearest_median_abs and r[f"{meth}_median_abs"] < r.olsen_median_abs)
            ok = bool(r[f"{meth}_median_abs"] <= med_bar and r[f"{meth}_calibration_error"] <= ece_bar and (p90_bar is None or r[f"{meth}_p90"] <= p90_bar) and beats)
            out[f"{test}: {meth}"] = {"median_abs_e": float(r[f"{meth}_median_abs"]), "p90": float(r[f"{meth}_p90"]), "calibration_error": float(r[f"{meth}_calibration_error"]),
                                      "nearest_median_abs_e": float(r.nearest_median_abs), "olsen_median_abs_e": float(r.olsen_median_abs), "olsenfit_median_abs_e": float(r.olsenfit_median_abs), "beats_both_baselines": beats, "pass": ok}
        k = ks[ks.test == test].iloc[0]
        out[f"{test}: kernel"] = {"offset_err_m0": float(k.offset_err_m0), "scatter_ratio_m0": float(k.scatter_ratio_m0), "offset_err_nearest": float(k.offset_err_nearest), "scatter_ratio_nearest": float(k.scatter_ratio_nearest),
                                  "pass": bool(k.offset_err_m0 <= 0.02 and 0.8 <= k.scatter_ratio_m0 <= 1.25 and k.offset_err_m0 < k.offset_err_nearest)}
    for name, g in b5.groupby("test"):
        e, eo, ed = (g.m50_m0 - g.m50_ast).abs(), (g.m50_olsen - g.m50_ast).abs(), (g.m50_direct - g.m50_ast).abs()
        out[name] = {"cells": int(np.isfinite(g.m50_ast).sum()), "median_abs_e": float(e.median()), "olsen_median_abs_e": float(eo.median()), "direct_fit_median_abs_e": float(ed.median()),
                     "olsenfit_median_abs_e": float((g.m50_olsenfit - g.m50_ast).abs().median()),
                     "no_prediction": int((~np.isfinite(g.m50_m0) & np.isfinite(g.m50_ast)).sum()), "pass": bool(e.median() <= 0.25 and e.median() < eo.median())}
    b1, b2 = out["B1 held-out field: m0"], out["B2 sister survey (M31 to M33): m0"]
    g1, g2 = out["B1 held-out field: m1"], out["B2 sister survey (M31 to M33): m1"]
    out["m1_earns_it"] = bool(all((a["median_abs_e"] - g["median_abs_e"] >= 0.03) or (a["calibration_error"] - g["calibration_error"] >= 0.01) for a, g in ((b1, g1), (b2, g2))))
    (HERE / "work/test_b.json").write_text(json.dumps(out, indent=1))
    pd.set_option("display.width", 250, "display.max_columns", 60)
    print(summ.round(3).to_string())
    print(ks.round(3).to_string())
    print(col.round(3).to_string())
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
