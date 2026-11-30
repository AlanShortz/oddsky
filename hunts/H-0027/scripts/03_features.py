"""Attach to every artificial star what the survey's own catalogue says about crowding at its position.

    uv run python -I hunts/H-0027/scripts/03_features.py

Reads ~/oddsky-runs/h0027/phat (01_fetch.py). Writes ~/oddsky-runs/h0027/features.parquet (one row per artificial star
and band; 1.5 million rows, not committed) and work/fields.csv (one row per field: where it is, how crowded, how blue).

Recovered: the survey kept the star in that band (PHAT: an output magnitude is given; PHATTER: good-star flag) and the
output is within 1.0 mag of the input (preregistered).
"""

from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from oddsky.analysis.completeness import DensityMap

RUN = pathlib.Path.home() / "oddsky-runs/h0027"
HERE = pathlib.Path(__file__).resolve().parents[1]
BANDS = ("F475W", "F814W", "F160W")
# PHAT good-star cuts (Williams et al. 2014, Table 4) for catalogues that carry no flag: S/N, sharpness squared, crowding
GST = {"F475W": (4.0, 0.2, 2.25), "F814W": (4.0, 0.2, 2.25), "F160W": (4.0, 0.15, 2.25)}
PHATTER_CENTRES = np.array([[23.4530, 30.6598], [23.4855, 30.6921], [23.5069, 30.7634], [23.5438, 30.8162]])


def plane(ra, dec, ra0, dec0):
    return (np.asarray(ra, float) - ra0) * np.cos(np.radians(dec0)) * 3600.0, (np.asarray(dec, float) - dec0) * 3600.0


def catalogue(survey: str, f: int) -> pd.DataFrame:
    """The box catalogue with uniform columns: ra, dec, and per band mag and good."""
    c = pd.read_parquet(RUN / f"phat/{survey}_box{f}.parquet")
    out = pd.DataFrame({"ra": c.RAJ2000.values, "dec": c.DEJ2000.values})
    for b in BANDS:
        if survey == "phatter":
            out[b], out[b + "_good"] = c[b].values, c[b + "gst"].values.astype(bool)
        else:
            lb = b.lower()
            out[b] = c[lb + "_vega"].values.astype(float)
            if lb + "_gst" in c:
                out[b + "_good"] = c[lb + "_gst"].values.astype(bool)
            else:
                snr, sharp2, crowd = GST[b]
                out[b + "_good"] = ((c[lb + "_snr"] >= snr) & (c[lb + "_sharp"] ** 2 <= sharp2) & (c[lb + "_crowd"] <= crowd)).values
        out.loc[~np.isfinite(out[b]) | (out[b] > 40), b + "_good"] = False
    return out


def main() -> None:
    a = pd.read_parquet(RUN / "phat/phat_ast.parquet")
    a["field"] = np.minimum((a.recno.values + 1) // 50000, 5)
    p = pd.read_parquet(RUN / "phat/phatter_ast.parquet")
    d = (p.RAJ2000.values[:, None] - PHATTER_CENTRES[:, 0]) ** 2 * np.cos(np.radians(30.7)) ** 2 + (p.DEJ2000.values[:, None] - PHATTER_CENTRES[:, 1]) ** 2
    p["field"] = d.argmin(1)
    parts, fields, missing = [], [], []
    for survey, t in (("phat", a), ("phatter", p)):
        for f, g in t.groupby("field"):
            if not (RUN / f"phat/{survey}_box{f}.parquet").exists():
                missing.append(f"{survey} {f}")
                continue
            cat = catalogue(survey, int(f))
            ra0, dec0 = float(g.RAJ2000.median()), float(g.DEJ2000.median())
            cx, cy = plane(cat.ra, cat.dec, ra0, dec0)
            x, y = plane(g.RAJ2000, g.DEJ2000, ra0, dec0)
            maps = {b: DensityMap(cx[cat[b + "_good"].values], cy[cat[b + "_good"].values], cat[b].values[cat[b + "_good"].values]) for b in BANDS}
            area = float(np.ptp(x) * np.ptp(y))
            n_ref = maps["F814W"].at(x, y, np.full(len(g), 23.0))[0]
            raw = {f"n814_{m}": maps["F814W"].at(x, y, np.full(len(g), float(m)))[0] for m in (20, 22, 24)}
            raw["n160_195"] = maps["F160W"].at(x, y, np.full(len(g), 19.5))[0]
            colour_in = (g["F475W-in"] - g["F814W-in"]).values if survey == "phat" else (g.F475W - g.F814W).values
            for b in BANDS:
                if survey == "phat":
                    m_in, m_out = g[b + "-in"].values, g[b + "-out"].values
                    dmag = m_out - m_in
                    kept = np.isfinite(m_out)
                else:
                    m_in, dmag = g[b].values, g["d" + b].values
                    kept = g[b + "gst"].values.astype(bool) & np.isfinite(dmag)
                rec = kept & (np.abs(dmag) <= 1.0)
                n, v, ft = maps[b].at(x, y, m_in)
                parts.append(pd.DataFrame({"survey": survey, "field": int(f), "band": b, "x": x, "y": y, "mag": m_in, "colour": colour_in,
                                           "kept": kept, "recovered": rec, "dmag": np.where(rec, dmag, np.nan), "n": n, "v": v, "f": ft, "n_ref": n_ref, **raw}))
            good = cat["F814W_good"].values & cat["F475W_good"].values & (cat.F814W.values < 23)
            fields.append({"survey": survey, "field": int(f), "ra": ra0, "dec": dec0, "n_ast": len(g), "area_arcsec2": area, "catalogue_rows": len(cat),
                           **{f"good_{b}": int(cat[b + "_good"].sum()) for b in BANDS},
                           "n_ref_median": float(np.median(n_ref)), "n_ref_p10": float(np.percentile(n_ref, 10)), "n_ref_p90": float(np.percentile(n_ref, 90)),
                           "blue_fraction": float(((cat.F475W - cat.F814W)[good] < 1.0).mean()) if good.any() else np.nan,
                           **{f"recovered_{b}": float(parts[-3 + i].recovered.mean()) for i, b in enumerate(BANDS)},
                           **{f"in_out_beyond_1mag_{b}": float((parts[-3 + i].kept & ~parts[-3 + i].recovered).mean()) for i, b in enumerate(BANDS)}})
            print(fields[-1], flush=True)
    feat = pd.concat(parts, ignore_index=True)
    feat = feat[np.isfinite(feat.mag)].reset_index(drop=True)
    feat.to_parquet(RUN / "features.parquet")
    fl = pd.DataFrame(fields)
    fl["young"] = fl.blue_fraction > fl.blue_fraction.median()
    fl.to_csv(HERE / "work/fields.csv", index=False)
    print(len(feat), "rows")
    if missing:           # a field without its catalogue is untested, and the run is not complete
        raise SystemExit(f"catalogue boxes missing for {missing}: run 01_fetch.py boxes")


if __name__ == "__main__":
    main()
