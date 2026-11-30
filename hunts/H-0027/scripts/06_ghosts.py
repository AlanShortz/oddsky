"""Test B3 and B4: predict the GHOSTS completeness cubes of held-out galaxies and held-out Hubble programmes.

    uv run python -I hunts/H-0027/scripts/06_ghosts.py

Data: 76 cubes (completeness in bins of sky level, F606W magnitude and F606W−F814W) from ~/oddsky-runs/h0027/ghosts.
The formula, in detected electrons, for each of the two bands b (both are required, at S/N 5):

    N_b      = t_b · 10^(−0.4 (m_b − ZP_b))                       the star
    Sky_b    = the cube's sky level (F814W image), times `r`·t1/t2 for F606W
    S_b      = max(Sky_b − bg·t_b, 0)                              starlight above a blank-sky rate bg
    Nbar_b   = t_b · 10^(−0.4 (Mbar_b + DM − ZP_b))                a star at the fluctuation magnitude
    noise_b² = N_b + ne·(Sky_b + rn) + ac·S_b·Nbar_b
    P        = p0 · Φ(ln(N_1/(5 noise_1))/w) · Φ(ln(N_2/(5 noise_2))/w)

Nine fitted numbers for the whole survey: ne, rn, bg, r, Mbar_F814W, Mbar_F606W, ac, w, p0.
Distance moduli are typed from memory of Radburn-Smith et al. 2011 (Table 1) and published TRGB distances, good to
about 0.2 mag; the run "no distance" replaces Mbar + DM by one apparent magnitude for every galaxy.

Writes work/ghosts_cells.csv (every held-out cell and every method), work/ghosts_summary.csv, work/ghosts_params.json.
"""

from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits
from scipy import optimize, special

from oddsky.analysis import completeness as cp

RUN = pathlib.Path.home() / "oddsky-runs/h0027/ghosts"
HERE = pathlib.Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(20261129)
DM = {"IC5052": 28.9, "NGC0253": 27.7, "NGC0891": 29.9, "NGC2403": 27.5, "NGC3031": 27.8, "NGC4244": 28.2, "NGC4565": 30.4, "NGC4631": 29.3,
      "NGC4736": 28.3, "NGC5023": 29.1, "NGC5236": 28.4, "NGC5907": 31.1, "NGC7793": 27.8, "NGC7814": 30.8}      # from memory, ±0.2
SKY_BINS = (2, 8, 14, 20, 25, 30, 36, 42, 47)       # of 50: the bins used to fit (every bin is used to score)
COLOURS = {"blue": (0.0, 1.0), "red": (1.0, 2.5)}
NAMES = ("ne", "rn", "bg", "r", "mbar2", "mbar1", "ac", "w", "p0")
START = {"ne": 10.0, "rn": 50.0, "bg": 0.06, "r": 1.0, "mbar2": -1.5, "mbar1": -0.5, "ac": 10.0, "w": 0.25, "p0": 0.97}


def load() -> list[dict]:
    inv = pd.read_csv(HERE / "work/ghosts_fields.csv").set_index("field")
    out = []
    for key, row in inv.iterrows():
        with fits.open(RUN / f"{key}_artificial.fits.gz") as h:
            c = np.asarray(h["SPARSE"].data, float)
            hd = h["SPARSE"].header
            edges = np.asarray(h["SKY"].data["SkyBins"], float)
        sky = np.sqrt(np.maximum(edges[:-1], 1e-3) * np.maximum(edges[1:], 1e-3))
        mag = hd["CRPIX2"] + (np.arange(c.shape[1]) + 0.5) * hd["CDELT2"]         # origin taken as the first bin's lower edge
        col = hd["CRPIX1"] + (np.arange(c.shape[2]) + 0.5) * hd["CDELT1"]
        out.append({"field": key, "galaxy": row.galaxy, "proposal": int(row.proposal), "t1": float(row.exptime1), "t2": float(row.exptime2),
                    "zp1": float(row.zp1), "zp2": float(row.zp2), "dm": DM[row.galaxy], "cube": c, "sky": sky, "mag": mag, "col": col})
    return out


def model(q: dict, f: dict, sky: np.ndarray, mag: np.ndarray, col: np.ndarray, use_dm: bool = True) -> np.ndarray:
    """Completeness on the grid sky × mag × colour for field `f`."""
    s, m, c = sky[:, None, None], mag[None, :, None], col[None, None, :]
    dm = f["dm"] if use_dm else 28.5
    p = q["p0"]
    for t, zp, mb, skyb, mbar in ((f["t1"], f["zp1"], m, s * q["r"] * f["t1"] / f["t2"], q["mbar1"]), (f["t2"], f["zp2"], m - c, s, q["mbar2"])):
        n = t * 10 ** (-0.4 * (mb - zp))
        star = np.maximum(skyb - q["bg"] * t, 0.0)
        nbar = t * 10 ** (-0.4 * (mbar + dm - zp))
        nz = np.sqrt(n + q["ne"] * (skyb + q["rn"]) + q["ac"] * star * nbar)
        p = p * special.ndtr(np.log(n / (5.0 * nz)) / q["w"])
    return p


def unpack(theta: np.ndarray) -> dict:
    q = {}
    for name, t in zip(NAMES, theta, strict=True):
        q[name] = float(t) if name.startswith("mbar") else float(special.expit(t)) if name == "p0" else float(np.exp(t))
    return q


def fit(train: list[dict], use_dm: bool = True) -> dict:
    sel = [(f, f["cube"][list(SKY_BINS)][:, :, (f["col"] > -0.5) & (f["col"] < 3.0)]) for f in train]

    def loss(theta: np.ndarray) -> float:
        q = unpack(theta)
        tot, cnt = 0.0, 0
        for f, y in sel:
            p = model(q, f, f["sky"][list(SKY_BINS)], f["mag"], f["col"][(f["col"] > -0.5) & (f["col"] < 3.0)], use_dm)
            ok = np.isfinite(y)
            tot += float(((p - y)[ok] ** 2).sum())
            cnt += int(ok.sum())
        return tot / cnt

    x0 = np.array([START[n] if n.startswith("mbar") else special.logit(START[n]) if n == "p0" else np.log(START[n]) for n in NAMES])
    r = optimize.minimize(loss, x0, method="Nelder-Mead", options={"maxiter": 6000, "xatol": 1e-3, "fatol": 1e-7, "adaptive": True})
    return unpack(r.x) | {"rms": float(np.sqrt(r.fun))}


def cells(f: dict, grid: np.ndarray) -> dict:
    """m50 in F606W for each sky third × colour half of a completeness grid of field `f`."""
    out = {}
    for si, sk in enumerate(np.array_split(np.arange(grid.shape[0]), 3)):
        for cn, (lo, hi) in COLOURS.items():
            cc = (f["col"] >= lo) & (f["col"] < hi)
            with np.errstate(invalid="ignore"):
                curve = np.nanmean(grid[sk][:, :, cc], axis=(0, 2))
            ok = np.isfinite(curve)
            out[(si + 1, cn)] = cp.crossing(f["mag"][ok], curve[ok]) if ok.sum() > 3 else np.nan
    return out


def run(fields: list[dict], group: str, use_dm: bool = True) -> tuple[pd.DataFrame, dict]:
    rows, params = [], {}
    for g in sorted({f[group] for f in fields}, key=str):
        train, test = [f for f in fields if f[group] != g], [f for f in fields if f[group] == g]
        q = fit(train, use_dm)
        params[str(g)] = q
        tr = pd.DataFrame([{"i": i, "logt": np.log10(f["t2"]), "logs": np.log10(np.median(f["sky"]))} for i, f in enumerate(train)])
        tcell = [cells(f, f["cube"]) for f in train]
        # pure exposure scaling: the training fields' least-crowded third, m50 = a + 1.25·log10(t1), one a per colour half
        a = {cn: np.nanmedian([c[(1, cn)] - 1.25 * np.log10(f["t1"]) for f, c in zip(train, tcell, strict=True)]) for cn in COLOURS}
        t_lo, t_hi = min(f["t2"] for f in train), max(f["t2"] for f in train)
        for f in test:
            truth, pred = cells(f, f["cube"]), cells(f, model(q, f, f["sky"], f["mag"], f["col"], use_dm))
            near = int(((tr.logt - np.log10(f["t2"])) ** 2 + (tr.logs - np.log10(np.median(f["sky"]))) ** 2).idxmin())
            for (si, cn), m50 in truth.items():
                rows.append({"held_out": g, "field": f["field"], "galaxy": f["galaxy"], "proposal": f["proposal"], "t2": f["t2"], "sky_third": si, "colour": cn,
                             "sky_median": float(np.median(np.array_split(f["sky"], 3)[si - 1])), "m50_ast": m50, "m50_formula": pred[(si, cn)],
                             "m50_nearest": tcell[near][(si, cn)], "nearest_field": train[near]["field"], "m50_exposure": a[cn] + 1.25 * np.log10(f["t1"]),
                             "exposure_outside_training": bool(f["t2"] > 2 * t_hi or f["t2"] < t_lo / 2),
                             "d_exposure_dex": float(max(np.log10(f["t2"] / t_hi), np.log10(t_lo / f["t2"]), 0.0))})
        print(group, g, {k: round(v, 3) for k, v in q.items()}, flush=True)
    return pd.DataFrame(rows), params


def boot(x: np.ndarray, n: int = 2000) -> tuple[float, float]:
    x = x[np.isfinite(x)]
    b = [np.median(x[RNG.integers(0, len(x), len(x))]) for _ in range(n)]
    return float(np.percentile(b, 16)), float(np.percentile(b, 84))


def summarise(c: pd.DataFrame, test: str) -> list[dict]:
    out = []
    ok = c[np.isfinite(c.m50_ast)]
    for label, sub in (("all", ok), ("exposure within training range", ok[~ok.exposure_outside_training]), ("exposure outside training range (>2x)", ok[ok.exposure_outside_training]),
                       ("least crowded third", ok[ok.sky_third == 1]), ("most crowded third", ok[ok.sky_third == 3])):
        if not len(sub):
            continue
        row = {"test": test, "cells": label, "n_cells": int(len(sub)), "n_no_ast_m50": int((~np.isfinite(c.m50_ast)).sum())}
        for meth in ("formula", "nearest", "exposure"):
            e = (sub[f"m50_{meth}"] - sub.m50_ast).values
            lo, hi = boot(np.abs(e))
            row |= {f"{meth}_median_abs": float(np.nanmedian(np.abs(e))), f"{meth}_lo": lo, f"{meth}_hi": hi, f"{meth}_p90": float(np.nanpercentile(np.abs(e[np.isfinite(e)]), 90)) if np.isfinite(e).any() else np.nan,
                    f"{meth}_median_signed": float(np.nanmedian(e)), f"{meth}_no_prediction": int((~np.isfinite(e)).sum())}
        out.append(row)
    return out


def main() -> None:
    fields = load()
    allc, summ, params = [], [], {}
    for test, group, use_dm in (("B3 held-out galaxy", "galaxy", True), ("B4 held-out programme", "proposal", True), ("B3 held-out galaxy, no distance", "galaxy", False)):
        c, p = run(fields, group, use_dm)
        c["test"] = test
        allc.append(c)
        params[test] = p
        summ += summarise(c, test)
    params["all fields"] = fit(fields)
    pd.concat(allc).to_csv(HERE / "work/ghosts_cells.csv", index=False)
    s = pd.DataFrame(summ)
    s.to_csv(HERE / "work/ghosts_summary.csv", index=False)
    (HERE / "work/ghosts_params.json").write_text(json.dumps(params, indent=1))
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(s.round(3).to_string())


if __name__ == "__main__":
    main()
