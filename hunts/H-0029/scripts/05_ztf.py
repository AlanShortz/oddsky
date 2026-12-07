"""H-0029 step 5: a second survey decides (PREREGISTRATION.md section 6.3).

A random sample of 200 coherent, non-Gaia, non-ZTF CONTRADICTED entries north of dec -28 (the first 200 by
sha256("H-0029 ztf|OID")) is checked in ZTF's public light curves from IRSA. In each band with at least 30 good points
(catflags 0), the 3-harmonic fit's R2 is taken at the catalogued period (its precision window, at P/2, P and 2P) and at
DR4's (within +/- 1/T_Gaia, at P/2, P and 2P). ZTF sides with DR4 if R2 at DR4's period exceeds R2 at the catalogued
one by 0.1 in the band with more points, with VSX if the reverse, and is undecided otherwise.

    python hunts/H-0029/scripts/05_ztf.py VERDICTS_PARQUET VSX_PARQUET OUT_CSV [--n 200]
"""

from __future__ import annotations

import hashlib
import io
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
from oddsky.data.http import request  # noqa: E402
from oddsky.sky import vsx_audit as va  # noqa: E402

API = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
MIN_POINTS = 30
MARGIN = 0.1


def key(oid: int) -> str:
    return hashlib.sha256(f"H-0029 ztf|{oid}".encode()).hexdigest()


def ztf(ra: float, dec: float, cache: Path) -> pd.DataFrame:
    path = cache / f"{ra:.5f}_{dec:+.5f}.csv"
    if not path.exists():
        params = {"POS": f"CIRCLE {ra} {dec} {1.5 / 3600:.6f}", "BANDNAME": "g,r", "FORMAT": "csv",
                  "BAD_CATFLAGS_MASK": "32768"}
        for attempt in range(4):
            try:
                r = request("GET", API, params=params, timeout=180)
                path.write_text(r.text)
                break
            except Exception as err:  # noqa: BLE001
                print(f"  ZTF {ra} {dec}: {err}; retry", flush=True)
                time.sleep(20 * (attempt + 1))
        else:
            return pd.DataFrame()
    df = pd.read_csv(io.StringIO(path.read_text()))
    if df.empty:
        return df
    return df[(df["catflags"] == 0) & np.isfinite(df["mag"]) & (df["magerr"] > 0)]


def best_r2(t, y, w, freqs_by_k) -> float:
    return max(float(va.harmonic_r2(t, y, w, g).max()) for g in freqs_by_k)


def judge(row, lc: pd.DataFrame, t_gaia: float) -> dict:
    out = dict(OID=row.OID, Name=row.Name, n_g=0, n_r=0, r2_cat_g=np.nan, r2_dr4_g=np.nan, r2_cat_r=np.nan,
               r2_dr4_r=np.nan, band="", side="no_data")
    if lc.empty:
        return out
    bands = {}
    for b, code in (("g", "zg"), ("r", "zr")):
        d = lc[lc["filtercode"] == code]
        out[f"n_{b}"] = len(d)
        if len(d) < MIN_POINTS:
            continue
        # the ZTF object with most points is the star (two stars in the 1.5" cone are two objects); its own fields'
        # offsets are removed by subtracting each object's median
        d = d[d["oid"] == d["oid"].value_counts().idxmax()]
        out[f"n_{b}"] = len(d)
        if len(d) < MIN_POINTS:
            continue
        y = d["mag"].to_numpy(float) - float(d["mag"].median())
        t = d["hjd"].to_numpy(float)
        o = np.argsort(t)
        t, y = t[o], y[o]
        e = np.sqrt(d["magerr"].to_numpy(float)[o] ** 2 + 0.01**2)
        w = 1 / e**2
        cat = [g for _, g in va.catalogue_windows(t, row.period, va.period_precision(row.period_text))]
        f_dr4 = row.f_best
        dr4 = [np.arange(f_dr4 / k - 1 / t_gaia, f_dr4 / k + 1 / t_gaia, 0.05 / (t[-1] - t[0])) for k in va.FAMILY]
        out[f"r2_cat_{b}"] = best_r2(t, y, w, cat)
        out[f"r2_dr4_{b}"] = best_r2(t, y, w, [g[g > 0] for g in dr4])
        bands[b] = len(d)
    if not bands:
        out["side"] = "too_few_points"
        return out
    b = max(bands, key=bands.get)
    out["band"] = b
    diff = out[f"r2_dr4_{b}"] - out[f"r2_cat_{b}"]
    out["side"] = "DR4" if diff > MARGIN else ("VSX" if diff < -MARGIN else "undecided")
    return out


def main(verdicts: str, vsx_path: str, out_csv: str, n: int = 200) -> None:
    v = pd.read_parquet(verdicts)
    s = v[(v["verdict"] == "CONTRADICTED") & (v["type_class"] == "coherent") & ~v["family"].isin(["gaia_dr3", "ztf"])]
    pos = pd.read_parquet(vsx_path, columns=["OID", "RAJ2000", "DEJ2000"])
    s = s.merge(pos, on="OID")
    s = s[s["DEJ2000"] > -28].copy()
    s["key"] = s["OID"].map(key)
    s = s.sort_values("key").head(n)
    cache = Path(out_csv).with_suffix(".cache")
    cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, row in enumerate(s.itertuples(index=False)):
        lc = ztf(row.RAJ2000, row.DEJ2000, cache)
        rows.append(judge(row, lc, row.baseline))
        if (i + 1) % 20 == 0:
            print(f"{i + 1}/{len(s)}: {pd.DataFrame(rows)['side'].value_counts().to_dict()}", flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(out_csv, index=False)
    dec = res[res["side"].isin(["DR4", "VSX"])]
    print(res["side"].value_counts().to_string())
    if len(dec):
        withdata = res[res["side"].isin(["DR4", "VSX", "undecided"])]
        print(f"ZTF sides with DR4 in {(dec['side'] == 'DR4').mean():.1%} of {len(dec)} decided entries; "
              f"{(withdata['side'] == 'DR4').mean():.1%} of {len(withdata)} with enough ZTF data, undecided counted")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(a[0], a[1], a[2], int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 200)
