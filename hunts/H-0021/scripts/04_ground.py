"""H-0021 step 4 (test T3): does the sky agree? ASAS-SN V photometry, 2014-2017, for the stars with the largest and the
smallest z and for controls, reduced to the same quantity Gaia's two catalogues give: mean over the DR3 interval minus
mean over the DR2 interval.

    uv run python hunts/H-0021/scripts/04_ground.py select     # fixes the three lists (work/t3_targets.csv)
    uv run python hunts/H-0021/scripts/04_ground.py fetch      # resumable; one parquet per star under work/asassn/
    uv run python hunts/H-0021/scripts/04_ground.py grade      # work/t3.json, work/t3_stars.csv

A star whose light curve could not be fetched is `unavailable`, one with no ASAS-SN source is `empty`; neither counts.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from oddsky.analysis.stats import robust_std

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
T0, T2, T3 = 56863.4, 57531.0, 57901.0     # 2014-07-25, 2016-05-23, 2017-05-28 (MJD): Gaia DR2 and DR3 intervals
N_EACH, SEED = 150, 21
MIN_NIGHTS = (15, 8)                        # per camera: in the DR2 interval, in the added year


def select() -> None:
    s = pd.read_parquet(WORK / "stars.parquet")
    p = s[s.primary & np.isfinite(s.z)].copy()
    hi = p.nlargest(N_EACH, "z").assign(arm="faded")
    lo = p.nsmallest(N_EACH, "z").assign(arm="brightened")
    # controls: |z| < 1, one per selected star, nearest in magnitude among those not yet taken
    pool = p[p.z.abs() < 1].sample(frac=1.0, random_state=SEED)
    pool = pool.sort_values("phot_g_mean_mag", kind="stable")
    gpool = pool.phot_g_mean_mag.to_numpy()
    taken = np.zeros(len(pool), bool)
    picks = []
    for g in pd.concat([hi, lo]).phot_g_mean_mag.sample(N_EACH, random_state=SEED):
        i = int(np.clip(np.searchsorted(gpool, g), 0, len(pool) - 1))
        while taken[i]:
            i = (i + 1) % len(pool)
        taken[i] = True
        picks.append(i)
    ctl = pool.iloc[picks].assign(arm="control")
    cols = ["source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "r", "z", "q", "s3", "phot_variable_flag", "arm"]
    out = pd.concat([hi, lo, ctl])[cols]
    out.to_csv(WORK / "t3_targets.csv", index=False)
    print(out.groupby("arm").agg(n=("r", "size"), median_r=("r", "median"), median_G=("phot_g_mean_mag", "median")))


def fetch() -> None:
    from oddsky.data import asassn

    t = pd.read_csv(WORK / "t3_targets.csv", dtype={"source_id": "int64"})
    out = WORK / "asassn"
    out.mkdir(exist_ok=True)
    status_f = WORK / "t3_fetch_status.csv"
    status = pd.read_csv(status_f, dtype={"source_id": "int64"}) if status_f.exists() else pd.DataFrame(columns=["source_id", "status"])
    done = set(status[status.status != "unavailable"].source_id)
    rows = status[status.status != "unavailable"].to_dict("records")
    for k, r in enumerate(t.itertuples()):
        if r.source_id in done:
            continue
        df, prov = asassn.lightcurve(r.ra, r.dec, 5.0)
        st = prov.status
        if st == "unavailable" and any("NoneType" in n for n in prov.notes):
            st = "empty"   # the client returns None when no catalogued source lies in the cone
        if st == "ok":
            df.to_parquet(out / f"{r.source_id}.parquet", index=False)
        rows.append({"source_id": r.source_id, "status": st})
        pd.DataFrame(rows).to_csv(status_f, index=False)
        print(k, r.source_id, st, len(df), flush=True)


def ground_difference(df: pd.DataFrame) -> dict | None:
    """Mean over [T0, T3] minus mean over [T0, T2], per camera on nightly medians, combined with inverse-variance
    weights. Per camera because ASAS-SN cameras have zero-point offsets of a few hundredths of a magnitude."""
    v = df[(df.flag == "") & (df.band == "V") & df.t_mjd.between(T0, T3)]
    parts = []
    for _, c in v.groupby("camera"):
        night = c.assign(n=np.floor(c.t_mjd)).groupby("n").mag.median()
        a, b = night[night.index <= T2], night[night.index > T2]
        if len(a) < MIN_NIGHTS[0] or len(b) < MIN_NIGHTS[1]:
            continue
        clip = np.abs(night - night.median()) < 5 * max(robust_std(night.to_numpy()), 1e-3)
        night = night[clip]
        a = night[night.index <= T2]
        if len(a) < MIN_NIGHTS[0] or len(night) - len(a) < MIN_NIGHTS[1]:
            continue
        sd = robust_std(night.to_numpy())
        parts.append((night.mean() - a.mean(), sd * np.sqrt(1 / len(a) - 1 / len(night)), len(night)))
    if not parts:
        return None
    d, e, n = map(np.array, zip(*parts, strict=True))
    w = 1 / np.maximum(e, 1e-4) ** 2
    return {"r_ground": float((w * d).sum() / w.sum()), "se_ground": float(1 / np.sqrt(w.sum())), "nights": int(n.sum()),
            "cameras": len(parts)}


def grade() -> None:
    t = pd.read_csv(WORK / "t3_targets.csv", dtype={"source_id": "int64"})
    st = pd.read_csv(WORK / "t3_fetch_status.csv", dtype={"source_id": "int64"}).drop_duplicates("source_id", keep="last")
    t = t.merge(st, on="source_id", how="left").fillna({"status": "not fetched"})
    rows = []
    for r in t.itertuples():
        g = None
        f = WORK / "asassn" / f"{r.source_id}.parquet"
        if r.status == "ok" and f.exists():
            g = ground_difference(pd.read_parquet(f))
        rows.append({"source_id": r.source_id, "arm": r.arm, "G": r.phot_g_mean_mag, "r": r.r, "z": r.z, "status": r.status,
                     **(g or {"r_ground": np.nan, "se_ground": np.nan, "nights": 0, "cameras": 0})})
    d = pd.DataFrame(rows)
    d["usable"] = d.se_ground < 0.4 * d.r.abs()
    d["agree"] = np.sign(d.r_ground) == np.sign(d.r)
    d.to_csv(WORK / "t3_stars.csv", index=False)
    sel = d[d.arm != "control"]
    u = sel[sel.usable]
    from scipy import stats as sps
    out = {"fetch_status": d.groupby(["arm", "status"]).size().unstack(fill_value=0).to_dict("index"),
           "selected": int(len(sel)), "with_ground_value": int(sel.r_ground.notna().sum()), "usable": int(len(u)),
           "agree": int(u.agree.sum()), "agree_fraction": float(u.agree.mean()) if len(u) else None,
           "by_arm": {a: {"usable": int(len(x)), "agree": int(x.agree.sum())} for a, x in u.groupby("arm")},
           "binomial_p_vs_half": float(sps.binomtest(int(u.agree.sum()), len(u), 0.5, alternative="greater").pvalue) if len(u) else None,
           "slope_ground_on_gaia": None, "spearman": None}
    if len(u) >= 10:
        out["spearman"] = float(sps.spearmanr(u.r, u.r_ground).statistic)
        out["slope_ground_on_gaia"] = float(np.polyfit(u.r, u.r_ground, 1, w=1 / u.se_ground)[0])
    c = d[(d.arm == "control") & d.r_ground.notna()]
    out["controls"] = {"n": int(len(c)), "median_r_ground_mmag": 1e3 * float(c.r_ground.median()) if len(c) else None,
                       "robust_std_r_ground_mmag": 1e3 * robust_std(c.r_ground.to_numpy()) if len(c) > 5 else None,
                       "median_se_mmag": 1e3 * float(c.se_ground.median()) if len(c) else None,
                       "frac_positive": float((c.r_ground > 0).mean()) if len(c) else None}
    # what the usable-star rule would have passed among controls had they been "selected" with their own (tiny) r
    out["verdict"] = ("not tested (fewer than 40 usable stars)" if len(u) < 40 else
                      "pass" if u.agree.mean() >= 0.8 else "fail")
    (WORK / "t3.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"select": select, "fetch": fetch, "grade": grade}[sys.argv[1]]()
