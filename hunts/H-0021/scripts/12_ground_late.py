"""H-0021 step 12 (exploratory, looked at before the forecast was sealed): did the changes last, from the ground?

ASAS-SN V runs to late 2018. For the T5 stars: the mean after the DR3 cutoff (to MJD 58450) minus the mean before the
DR2 cutoff, over the ground's own nested-mean difference, per camera on nightly medians. Independent variations give a
ratio near 0.9 (the two differences share the early mean); a change that lasts gives about 1/f, near 2.8; a trend more.

    uv run python hunts/H-0021/scripts/12_ground_late.py      # work/ground_late.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

WORK = Path(__file__).resolve().parents[1] / "work"
T0, T2, T3, T4 = 56863.4, 57531.48, 57901.36, 58450.0


def late_ratio(df: pd.DataFrame) -> tuple[float, float] | None:
    v = df[(df.flag == "") & (df.band == "V") & df.t_mjd.between(T0, T4)]
    best = None
    for _, c in v.groupby("camera"):
        night = c.assign(n=np.floor(c.t_mjd)).groupby("n").mag.median()
        a, b, late = night[night.index <= T2], night[(night.index > T2) & (night.index <= T3)], night[night.index > T3]
        if len(a) < 15 or len(b) < 8 or len(late) < 15:
            continue
        rg = pd.concat([a, b]).mean() - a.mean()
        lg = late.mean() - a.mean()
        if best is None or len(night) > best[2]:
            best = (rg, lg, len(night))
    return None if best is None else (best[0], best[1])


def main() -> None:
    t = pd.read_csv(WORK / "t5_stars.csv", dtype={"source_id": "int64"})
    out: dict = {}
    for sub, x in t[t.usable & t.agree].groupby("sub"):
        ratios, gaia = [], []
        for r in x.itertuples():
            f = WORK / "asassn" / f"{r.source_id}.parquet"
            if not f.exists():
                continue
            lr = late_ratio(pd.read_parquet(f))
            if lr is None or abs(lr[0]) < 0.002:
                continue
            ratios.append(lr[1] / lr[0])
            gaia.append(lr[1] / r.r)
        if len(ratios) >= 20:
            rr = np.array(ratios)
            boot = [np.median(np.random.default_rng(k).choice(rr, len(rr))) for k in range(2000)]
            out[sub] = {"n": len(rr), "median_late_over_r_ground": float(np.median(rr)),
                        "median_90pct": [float(np.quantile(boot, 0.05)), float(np.quantile(boot, 0.95))],
                        "frac_above_1.8": float((rr > 1.8).mean()), "frac_below_0.5": float((rr < 0.5).mean()),
                        "median_late_ground_over_r_gaia": float(np.median(gaia))}
    out["note"] = ("usable stars whose ground and Gaia differences agree in sign, one camera each (the one with most nights), "
                   "ground difference above 2 mmag; white noise selected this way gives about 0.9, a lasting step about 2.8")
    (WORK / "ground_late.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
