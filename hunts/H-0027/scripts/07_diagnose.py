"""After the fact: why did the fitted formula (M0) miss? Not preregistered; nothing here changes a Test B verdict.

    uv run python -I hunts/H-0027/scripts/07_diagnose.py

1. In sample: the formula fitted on all six PHAT fields, scored on those same fields. If it misses here too, the form
   (or the fit) is wrong, not the transfer.
2. Which input is missing: the in-sample residual in the 50% magnitude against the field's density.
3. Catalogue incompleteness: V(>m) is summed from catalogued stars, which thin out near the limit exactly where V
   matters. The fraction of V(>m) at the artificial stars' m50 that comes from stars within 1 mag of m50.

Writes work/diagnose_insample.csv and work/diagnose.json.
"""

from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from oddsky.analysis import completeness as cp

RUN = pathlib.Path.home() / "oddsky-runs/h0027"
HERE = pathlib.Path(__file__).resolve().parents[1]


def m50(mag, value) -> float:
    c = cp.curve(mag, value)
    return cp.crossing(c.mag, c.completeness)


def main() -> None:
    feat = pd.read_parquet(RUN / "features.parquet")
    params = json.loads((HERE / "work/m0_params.json").read_text())
    rows = []
    for band in ("F475W", "F814W", "F160W"):
        p = cp.Formula.from_json(json.dumps(params[band]))
        for (survey, f), g in feat[feat.band == band].groupby(["survey", "field"]):
            pr = cp.recovery(p, g.mag, g.n, g.v, g.f)
            truth = m50(g.mag, g.recovered)
            near = g[(g.mag - truth).abs() < 0.25]
            nz2 = p.s0 ** 2 + p.c1 * near.f + p.ac * near.v
            rows.append({"survey": survey, "field": int(f), "band": band, "in_sample": survey == "phat", "n_ref": float(g.n_ref.median()), "m50_ast": truth, "m50_formula": m50(g.mag, pr),
                         "e": m50(g.mag, pr) - truth, "plateau_ast": float(g.recovered[g.mag < truth - 2].mean()), "plateau_formula": float(pr[g.mag < truth - 2].mean()),
                         "share_sky": float((p.s0 ** 2 / nz2).median()), "share_starlight": float((p.c1 * near.f / nz2).median()), "share_confusion": float((p.ac * near.v / nz2).median()),
                         "blend_loss": float(1 - np.exp(-p.ab * near.n).median()),
                         "snr_at_m50": float((cp.flux(near.mag) / np.sqrt(nz2)).median())})
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "work/diagnose_insample.csv", index=False)
    ins = t[t.in_sample]
    out = {"in_sample_median_abs_e": float(ins.e.abs().median()), "in_sample_max_abs_e": float(ins.e.abs().max()),
           "m33_median_abs_e": float(t[~t.in_sample].e.abs().median()), "m33_median_e": float(t[~t.in_sample].e.median()),
           "params": {b: {k: params[b][k] for k in ("s0", "c1", "ac", "ab", "p0", "w")} for b in ("F475W", "F814W", "F160W")}}
    (HERE / "work/diagnose.json").write_text(json.dumps(out, indent=1))
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(t.round(3).to_string())
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
