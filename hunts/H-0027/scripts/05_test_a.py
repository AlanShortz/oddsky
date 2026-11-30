"""Test A: twice-seen against real artificial stars (preregistered; see PREREGISTRATION.md).

    uv run python -I hunts/H-0027/scripts/05_test_a.py

A1. Five ANGST short visits graded against long visits (the pairs of hunts/H-0020), against the 50% completeness
    magnitudes ANGST measured with artificial stars (Dalcanton et al. 2009, Table 4, parsed from the arXiv HTML into
    work/angst_table4.csv). Catalogues: ~/oddsky-runs/h0019/angst (fetched by hunts/H-0020/scripts/01_twice_seen.py).
A2. GHOSTS shallow fields inside deeper GHOSTS fields, against the shallow field's own artificial-star cube read at
    each truth star's magnitude, colour and sky. Needs the two sky images (58 and 53 MB) in ~/oddsky-runs/h0027/ghosts.

Writes work/test_a1.csv, work/test_a2.csv, work/test_a2_curves.csv, work/test_a2_classes.csv, work/test_a.json.
"""

from __future__ import annotations

import json
import pathlib
import re

import numpy as np
import pandas as pd
from astropy.io import fits

from oddsky.analysis import completeness as cp
from oddsky.analysis import twiceseen

RUN = pathlib.Path.home() / "oddsky-runs"
HERE = pathlib.Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(20261129)
A1 = [  # field, short visit (test), ANGST Table 4 (proposal, target), long visit (truth)
    ("Garland", "10915-ngc3077-wide1_f606w-f814w", (10915, "NGC3077-WIDE1"), "9381-ngc3077-phoenix_f555w-f814w"),
    ("KKH 37", "9771-kkh37_f606w-f814w", (9771, "KKH37"), "10915-kkh37_f475w-f814w"),
    ("NGC 4163", "9771-ngc4163_f606w-f814w", (9771, "NGC4163"), "10915-ngc4163_f606w-f814w"),
    ("M81 field 2", "10584-m81-field-2_f606w-f814w", (10584, "M81-FIELD-2"), "10915-m81-deep_f606w-f814w"),
    ("IC 2574", "10605-ic-2574-1-copy_f555w-f814w", (10605, "IC-2574-1-COPY"), "9755-ic2574-sgs_f555w-f814w"),
]
A2 = [("NGC 891 field 3 in field 2", "ngc0891-field03", "ngc0891-field02"), ("M83 field 2 in field 1", "ngc5236-field02", "ngc5236-field01")]
STEP = 0.25


def table4() -> pd.DataFrame:
    out = HERE / "work/angst_table4.csv"
    if out.exists():
        return pd.read_csv(out)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup((RUN / "h0027/angst/angst_ar5iv.html").read_text(), "html.parser")
    tab = [t for t in soup.find_all("figure", class_=re.compile("ltx_table")) if "Table 4" in t.find("figcaption").get_text()][0]
    rows = []
    for r in tab.find_all("tr"):
        c = [x.get_text(" ", strip=True) for x in r.find_all(["td", "th"])]
        if len(c) == 8 and c[1].isdigit():
            rows.append({"catalog": c[0], "proposal": int(c[1]), "target": c[2], "instrument": c[3], "filter": c[4], "exposure": float(c[5]), "n_stars": int(c[6]), "m50": float(c[7])})
    t = pd.DataFrame(rows)
    t.to_csv(out, index=False)
    return t


def ts_curve(stars: pd.DataFrame, step: float = STEP) -> pd.DataFrame:
    """Chance-corrected recovered fraction in magnitude bins, as twiceseen.quality tabulates it."""
    b = np.floor(stars.mag.values / step).astype(int)
    g = pd.DataFrame({"b": b, "found": stars.found.values, "chance": stars.chance.values}).groupby("b").agg(n=("found", "size"), k=("found", "mean"), p=("chance", "mean"))
    g = g[g.n >= 20]
    return pd.DataFrame({"mag": (g.index.values + 0.5) * step, "n": g.n.values, "completeness": np.clip((g.k - g.p) / (1 - g.p), 0, 1).values})


def boot_m50(stars: pd.DataFrame, n: int = 300) -> tuple[float, float, float]:
    c = ts_curve(stars)
    m = cp.crossing(c.mag, c.completeness)
    bs = []
    for _ in range(n):
        s = stars.iloc[RNG.integers(0, len(stars), len(stars))]
        cc = ts_curve(s)
        bs.append(cp.crossing(cc.mag, cc.completeness))
    lo, hi = np.nanpercentile(bs, [16, 84])
    return m, float(lo), float(hi)


def angst(tag: str) -> pd.DataFrame:
    d = pd.read_parquet(RUN / f"h0019/angst/{tag}_full.parquet")
    return pd.DataFrame({"ra": d.ra, "dec": d.dec, "mag": d.mag2_acs, "snr": d.snr2, "colour": d.mag1_acs - d.mag2_acs})


def part_a1() -> list[dict]:
    t4 = table4()
    h20 = pd.read_csv(HERE.parent / "H-0020/work/shallow_deep.csv").set_index("field")
    rows = []
    for name, short, (prop, target), deep in A1:
        ref = t4[(t4.proposal == prop) & (t4.target == target) & (t4["filter"] == "F814W")]
        test, truth = angst(short), angst(deep)
        row = {"field": name, "ast_m50": float(ref.m50.iloc[0]) if len(ref) else np.nan, "ast_listed": bool(len(ref)),
               "h0020_m50": float(h20.m50.get("M81 outer" if name == "M81 field 2" else name, np.nan))}
        for label, tol in (("notol", None), ("tol", 0.75)):
            q = twiceseen.quality(truth, test, mag_tol=tol, by="colour")
            st = q["stars"]
            m, lo, hi = boot_m50(st)
            row.update({f"m50_{label}": m, f"m50_{label}_lo": lo, f"m50_{label}_hi": hi})
            if tol is not None:
                # where in the short visit's field is the common sky? the artificial stars cover the whole field
                ra0, dec0 = float(truth.ra.median()), float(truth.dec.median())
                xy = twiceseen.plane(test.ra, test.dec, ra0, dec0)
                sxy = twiceseen.plane(st.ra, st.dec, ra0, dec0)
                box = (xy[:, 0] > sxy[:, 0].min()) & (xy[:, 0] < sxy[:, 0].max()) & (xy[:, 1] > sxy[:, 1].min()) & (xy[:, 1] < sxy[:, 1].max())
                bright = test.mag.values < row["ast_m50"] - 2.0
                area_all = float(np.ptp(xy[:, 0]) * np.ptp(xy[:, 1]))
                area_box = float(np.ptp(sxy[:, 0]) * np.ptp(sxy[:, 1]))
                row.update({"n_truth": int(len(st)), "wrong_magnitude_matches": int(st.wrong.sum()), "horizon": q["horizon"], "zero_point": q["zero_point"],
                            "test_stars_in_common_box": float(box.mean()),
                            "bright_density_whole_field": float(bright.sum() / area_all), "bright_density_common_box": float((bright & box).sum() / area_box),
                            "truth_snr_at_m50": float(truth.snr[(truth.mag - m).abs() < 0.15].median()) if np.isfinite(m) else np.nan})
                for i in (1, 2, 3):
                    tt = q["table"]
                    lim = twiceseen.limit(tt, 0.5, f"colour {i} of 3")["mag"]
                    row[f"m50_colour{i}"] = lim if lim is not None else np.nan
        row["D"] = row["m50_tol"] - row["ast_m50"]
        row["D_notol"] = row["m50_notol"] - row["ast_m50"]
        row["D_h0020"] = row["h0020_m50"] - row["ast_m50"]
        rows.append(row)
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
    pd.DataFrame(rows).to_csv(HERE / "work/test_a1.csv", index=False)
    return rows


def ghosts_cat(key: str) -> tuple[pd.DataFrame, fits.Header]:
    with fits.open(RUN / f"h0027/ghosts/{key}_stars.fits.gz") as h:
        t, p = h["SPARSE"].data, h[0].header
        d = pd.DataFrame({"ra": np.asarray(t["RA"], float), "dec": np.asarray(t["DEC"], float), "mag": np.asarray(t["MAG1_ACS"], float),
                          "colour": np.asarray(t["MAG1_ACS"], float) - np.asarray(t["MAG2_ACS"], float), "snr": np.asarray(t["SNR1"], float),
                          "x": np.asarray(t["X"], float), "y": np.asarray(t["Y"], float)})
    return d, p


class Cube:
    """A GHOSTS completeness cube. The header gives each axis's origin and step; the origin is taken as the lower edge
    of the first bin (the sky axis is stored as 51 edges for 50 bins). If it is the first bin's centre instead, every
    magnitude read from the cube moves 0.125 mag brighter: a systematic carried into the result."""

    def __init__(self, key: str) -> None:
        with fits.open(RUN / f"h0027/ghosts/{key}_artificial.fits.gz") as h:
            self.c = np.asarray(h["SPARSE"].data, float)          # (sky, mag, colour)
            hd = h["SPARSE"].header
            self.col0, self.mag0, self.dc, self.dm = hd["CRPIX1"], hd["CRPIX2"], hd["CDELT1"], hd["CDELT2"]
            self.sky = np.asarray(h["SKY"].data["SkyBins"], float)

    def at(self, mag, colour, sky) -> np.ndarray:
        k = np.clip(np.searchsorted(self.sky, sky, side="right") - 1, 0, self.c.shape[0] - 1)
        j = np.floor((np.asarray(mag) - self.mag0) / self.dm).astype(int)
        i = np.clip(np.floor((np.asarray(colour) - self.col0) / self.dc).astype(int), 0, self.c.shape[2] - 1)
        out = self.c[k, np.clip(j, 0, self.c.shape[1] - 1), i]
        return np.where(j >= self.c.shape[1], 0.0, out)             # fainter than the cube: not recovered


def stats(st: pd.DataFrame, valid_to: float) -> dict:
    ts, ast = ts_curve(st), cp.curve(st.mag, st.ast, STEP, min_n=20)
    m = ts.merge(ast, on="mag", suffixes=("_ts", "_ast"))
    m = m[m.mag <= valid_to]
    m50_ts, m50_ast = cp.crossing(ts.mag, ts.completeness), cp.crossing(ast.mag, ast.completeness)
    plateau = m[m.mag < m50_ast - 0.5] if np.isfinite(m50_ast) else m.iloc[:0]
    diff = m.completeness_ts - m.completeness_ast
    return {"m50_ts": m50_ts, "m50_ast": m50_ast, "D50": m50_ts - m50_ast,
            "P": float(np.average(diff[plateau.index], weights=plateau.n_ts)) if len(plateau) else np.nan,
            "R": float(np.sqrt(np.mean(diff ** 2))) if len(m) else np.nan, "bins": int(len(m))}


def part_a2() -> list[dict]:
    rows, curves, classes = [], [], []
    for name, shallow, deep in A2:
        test, hp = ghosts_cat(shallow)
        truth, hd = ghosts_cat(deep)
        cube = Cube(shallow)
        sky_img = fits.getdata(RUN / f"h0027/ghosts/{shallow}_sky.fits.gz").astype(float)
        # truth stars in the shallow field's pixel frame: an affine fit of the shallow catalogue's own (ra, dec) to (x, y)
        ra0, dec0 = float(test.ra.median()), float(test.dec.median())
        pl = twiceseen.plane(test.ra, test.dec, ra0, dec0)
        sol, *_ = np.linalg.lstsq(np.c_[pl, np.ones(len(pl))], test[["x", "y"]].values, rcond=None)
        res = None
        for label, tol in (("tol", 0.75), ("notol", None)):
            try:
                q = twiceseen.quality(truth[["ra", "dec", "mag", "snr", "colour"]], test[["ra", "dec", "mag"]], mag_tol=tol, by="colour")
            except ValueError as e:        # the tool refused the pair: untested, not a result
                rows.append({"pair": name, "match": label, "status": f"untested: {e}", "countable": False, "exp_shallow_f606w": hp["EXPTIME1"], "exp_deep_f606w": hd["EXPTIME1"]})
                print(rows[-1], flush=True)
                continue
            st = q["stars"].copy()
            st["snr"] = truth.snr.values[st.row.values]
            pxy = np.c_[twiceseen.plane(st.ra, st.dec, ra0, dec0), np.ones(len(st))] @ sol
            ix = np.clip(np.round(pxy[:, 0]).astype(int) - 1, 0, sky_img.shape[1] - 1)
            iy = np.clip(np.round(pxy[:, 1]).astype(int) - 1, 0, sky_img.shape[0] - 1)
            st["sky"] = sky_img[iy, ix]
            st = st[st.sky > 0].reset_index(drop=True)             # zero sky: off the shallow image
            st["ast"] = cube.at(st.mag.values, st.colour.values, st.sky.values)
            snr_bin = st.groupby(np.floor(st.mag / STEP)).snr.median()
            ok = snr_bin[snr_bin >= 10]
            valid_to = float((ok.index.max() + 1) * STEP) if len(ok) else -np.inf
            s = stats(st, valid_to)
            bs = [stats(st.iloc[RNG.integers(0, len(st), len(st))], valid_to) for _ in range(1000 if tol else 200)]
            ci = {f"{k}_lo": float(np.nanpercentile([b[k] for b in bs], 16)) for k in ("D50", "P", "R")} | {f"{k}_hi": float(np.nanpercentile([b[k] for b in bs], 84)) for k in ("D50", "P", "R")}
            truth_snr = float(st.snr[(st.mag - s["m50_ast"]).abs() < 0.15].median()) if np.isfinite(s["m50_ast"]) else np.nan
            row = {"pair": name, "match": label, "n_truth": int(len(st)), "exp_shallow_f606w": hp["EXPTIME1"], "exp_deep_f606w": hd["EXPTIME1"], "valid_to": valid_to, "status": "tested",
                   "truth_snr_at_ast_m50": truth_snr, "countable": bool(truth_snr >= 10), "wrong_magnitude_matches": int(st.wrong.sum()),
                   "zero_point": q["zero_point"], "tie_rms_mas": q["tie_rms_arcsec"] * 1000, "sky_p10": float(np.percentile(st.sky, 10)), "sky_p90": float(np.percentile(st.sky, 90)), **s, **ci}
            rows.append(row)
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
            if tol:
                res = st
                ts, ast = ts_curve(st), cp.curve(st.mag, st.ast, STEP, min_n=20)
                mm = ts.merge(ast, on="mag", how="outer", suffixes=("_ts", "_ast")).assign(pair=name)
                mm["valid"] = mm.mag <= valid_to
                curves.append(mm)
        if res is None:
            continue
        # where they disagree: by colour and by sky (crowding) thirds of the truth stars
        for by in ("colour", "sky"):
            qv = pd.qcut(res[by].rank(method="first"), 3, labels=False)
            for i in range(3):
                g = res[qv == i]
                s = stats(g, valid_to)
                classes.append({"pair": name, "by": by, "third": i + 1, "lo": float(g[by].min()), "hi": float(g[by].max()), "n": len(g), **s})
    pd.DataFrame(rows).to_csv(HERE / "work/test_a2.csv", index=False)
    pd.concat(curves).to_csv(HERE / "work/test_a2_curves.csv", index=False)
    pd.DataFrame(classes).to_csv(HERE / "work/test_a2_classes.csv", index=False)
    print(pd.DataFrame(classes).round(3).to_string())
    return rows


def main() -> None:
    a1, a2 = part_a1(), part_a2()
    d = np.array([r["D"] for r in a1 if r["ast_listed"]])
    count = [r for r in a2 if r["match"] == "tol" and r["countable"]]
    a1_pass = bool((np.abs(d) <= 0.20).all() and abs(d.mean()) <= 0.10)
    a2_pass = bool(all(abs(r["D50"]) <= 0.20 and abs(r["P"]) <= 0.05 and r["R"] <= 0.10 for r in count))
    n_fields = int(len(d) + len(count))
    verdict = "not tested" if n_fields < 3 else ("agrees" if a1_pass and a2_pass else "fails")
    out = {"a1_D": d.round(3).tolist(), "a1_mean_D": float(d.mean()), "a1_median_abs_D": float(np.median(np.abs(d))), "a1_pass": a1_pass,
           "a2_countable": [r["pair"] for r in count], "a2_pass": a2_pass, "fields_tested": n_fields, "verdict": verdict}
    (HERE / "work/test_a.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    main()
