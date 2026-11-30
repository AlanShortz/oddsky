"""After the fact, one variant, declared before it was run: the formula without its starlight term.

    uv run python -I hunts/H-0027/scripts/08_posthoc.py

The preregistered formula failed B1, B2 and B5, and 07_diagnose.py shows why: the fit put the sky term and the
confusion term at zero and explained everything with photon noise of catalogued starlight (c1·F) and blending by
brighter stars. That is a degenerate solution (F, a 6 arcsec average of catalogued flux, is nearly one number per
field), it misses in sample by 0.23 mag in the median, and it is not the physics the formula was written to hold.

The single repair tried here, fixed before running: c1 = 0, so noise² = s0² + Ac·V(>m). Sky noise, confusion by fainter
stars, blending by brighter ones: the two-term analytic model the critics asked for, with fitted constants. Same data,
same cells, same splits, same scoring as 04_test_b.py. Whatever it gives is reported; no second variant follows.
This is exploratory: it was chosen after seeing held-out results, and a pass here is not a preregistered pass.

Writes work/posthoc_cells.csv, work/posthoc_summary.csv, work/m0b_params.json.
"""

from __future__ import annotations

import importlib.util
import json
import pathlib

import numpy as np
import pandas as pd

from oddsky.analysis import completeness as cp

HERE = pathlib.Path(__file__).resolve().parents[1]
RUN = pathlib.Path.home() / "oddsky-runs/h0027"
spec = importlib.util.spec_from_file_location("test_b", HERE / "scripts/04_test_b.py")
tb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tb)


def fit(tr: pd.DataFrame, band: str, label: str) -> cp.Formula:
    s = tr.sample(min(len(tr), tb.MAX_FIT), random_state=tb.SEED)
    p = cp.fit_recovery(s.mag, s.n, s.v, s.f, s.recovered, band=band, trained_on=label, fixed={"c1": 0.0})
    r = tr[tr.recovered]
    return cp.fit_kernel(p, r.mag, r.v, r.f, r.dmag)


def score(p: cp.Formula, te: pd.DataFrame, band: str, test: str) -> tuple[list[dict], pd.DataFrame]:
    te = te.copy()
    te["third"] = tb.third(te)
    te["p"] = cp.recovery(p, te.mag, te.n, te.v, te.f)
    rows = []
    for t, g in te.groupby("third"):
        truth = tb.m50(g.mag, g.recovered)
        te.loc[g.index, "m50_cell"] = truth
        rec = g[g.recovered & ((g.mag - truth).abs() < 1.5)]
        rows.append({"test": test, "survey": g.survey.iloc[0], "field": int(g.field.iloc[0]), "band": band, "third": int(t), "n_ref": float(g.n_ref.median()),
                     "m50_ast": truth, "m50_m0b": tb.m50(g.mag, g.p),
                     "scatter_ratio": float(np.median(cp.scatter(p, rec.mag, rec.v, rec.f)) / (np.subtract(*np.percentile(rec.dmag, [84, 16])) / 2)) if len(rec) > 200 else np.nan,
                     "offset_err": float(np.median(cp.offset(p, rec.mag, rec.v, rec.f)) - rec.dmag.median()) if len(rec) > 200 else np.nan})
    return rows, te[["recovered", "p", "mag", "m50_cell"]].assign(test=test)


def main() -> None:
    feat = pd.read_parquet(RUN / "features.parquet")
    phat, phatter = feat[feat.survey == "phat"], feat[feat.survey == "phatter"]
    cells, stars, params = [], [], {}
    for band in tb.BANDS:
        a, m = phat[phat.band == band], phatter[phatter.band == band]
        for f in sorted(a.field.unique()):
            c, s = score(fit(a[a.field != f], band, ""), a[a.field == f], band, "B1 held-out field")
            cells += c
            stars.append(s)
        p_all = fit(a, band, f"PHAT (M31, Williams et al. 2014 reduction: ACS/WFC and WFC3/IR, DOLPHOT, good-star cuts), six fields, {band}; formula without starlight term (post hoc)")
        params[band] = json.loads(p_all.to_json())
        c, s = score(p_all, a, band, "in sample (all six PHAT fields)")
        cells += c
        stars.append(s)
        for f in sorted(m.field.unique()):
            c, s = score(p_all, m[m.field == f], band, "B2 sister survey (M31 to M33)")
            cells += c
            stars.append(s)
        print(band, {k: (float(f"{v:.3g}") if isinstance(v, float) else v) for k, v in params[band].items() if k in ("s0", "ac", "ab", "p0", "w", "a", "floor", "b")}, flush=True)
    cells, stars = pd.DataFrame(cells), pd.concat(stars)
    cells["e"] = cells.m50_m0b - cells.m50_ast
    cells.to_csv(HERE / "work/posthoc_cells.csv", index=False)
    rows = []
    for test, c in cells.groupby("test"):
        st = stars[(stars.test == test) & ((stars.mag - stars.m50_cell).abs() < 3)]
        ece, _ = cp.calibration_error(st.p, st.recovered)
        lo, hi = tb.boot(c.e.abs().values)
        rows.append({"test": test, "n_cells": len(c), "median_abs_e": float(c.e.abs().median()), "lo": lo, "hi": hi, "p90": float(np.nanpercentile(c.e.abs(), 90)), "median_signed": float(c.e.median()),
                     "no_prediction": int(c.e.isna().sum()), "calibration_error": ece, "scatter_ratio_median": float(c.scatter_ratio.median()), "offset_err_median_abs": float(c.offset_err.abs().median()),
                     **{f"median_abs_e_{b}": float(c[c.band == b].e.abs().median()) for b in tb.BANDS}})
    s = pd.DataFrame(rows)
    s.to_csv(HERE / "work/posthoc_summary.csv", index=False)
    (HERE / "work/m0b_params.json").write_text(json.dumps(params, indent=1))
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(s.round(3).to_string())


if __name__ == "__main__":
    main()
