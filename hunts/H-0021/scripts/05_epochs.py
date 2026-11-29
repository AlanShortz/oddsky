"""H-0021 step 5 (check E1): the catalogue difference against the transits the catalogues were made from.

    uv run python hunts/H-0021/scripts/05_epochs.py select    # work/e1_targets.csv (from the raw pixels; no calibration needed)
    uv run python hunts/H-0021/scripts/05_epochs.py fetch     # work/epochs/<id>.csv from VizieR I/355/epphot; resumable
    uv run python hunts/H-0021/scripts/05_epochs.py grade     # work/e1.json, work/e1_stars.csv (needs work/stars.parquet)
"""

from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
from scipy import stats as sps

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
T_DR2_END = 2334.0          # 23 May 2016 in Gaia's epoch-photometry days (BJD - 2455197.5): MJD 57531
N_PIXELS, N_MAX, SEED, MIN_TRANSITS = 100, 1500, 21, 8
UA = "oddsky/0.3 (+https://github.com/AlanShortz/oddsky; open-source astronomy)"


def qualifying_order() -> list[int]:
    """The preregistered random order of sky pixels, without those dropped as low-latitude."""
    order = np.random.default_rng(21).choice(12288, size=12288, replace=False)
    low = set()
    for f in WORK.glob("pixels_low_latitude_*.txt"):
        low |= set(map(int, f.read_text().split()))
    return [int(p) for p in order if int(p) not in low]


def select() -> None:
    first, missing = [], []
    for p in qualifying_order():
        f = WORK / "pixels" / f"{p:05d}.parquet"
        if not f.exists():
            missing.append(p)        # not fetched yet, or low-latitude but not yet visited: cannot tell, so stop here
            break
        first.append(f)
        if len(first) == N_PIXELS:
            break
    if len(first) < N_PIXELS:
        raise SystemExit(f"only the first {len(first)} qualifying pixels are complete (pixel {missing[0]} is not on disk)")
    d = pd.concat([pd.read_parquet(f) for f in first], ignore_index=True)
    d = d[(d.phot_variable_flag.astype(str) == "VARIABLE") & d.phot_g_mean_mag.between(12, 15, inclusive="left")
          & d.dr2_phot_g_mean_mag.notna() & (d.n_dr2_mates == 1) & (d.n_dr3_mates == 1) & (d.angular_distance < 0.25)]
    out = d[["source_id", "phot_g_mean_mag"]].sort_values("source_id")
    if len(out) > N_MAX:
        out = out.sample(N_MAX, random_state=SEED).sort_values("source_id")
    out.to_csv(WORK / "e1_targets.csv", index=False)
    print(f"{len(d)} variable-flagged one-to-one stars in the first {N_PIXELS} pixels; {len(out)} selected")


def fetch() -> None:
    t = pd.read_csv(WORK / "e1_targets.csv", dtype={"source_id": "int64"})
    out = WORK / "epochs"
    out.mkdir(exist_ok=True)
    failed = 0
    for k, sid in enumerate(t.source_id):
        f = out / f"{sid}.csv"
        if f.exists():
            continue
        try:
            r = httpx.get(VIZIER, params={"-source": "I/355/epphot", "Source": str(sid), "-out.max": "2000",
                                          "-out": ["Source", "TimeG", "FG", "e_FG", "Gmag", "noisyFlag"]},
                          timeout=120, headers={"User-Agent": UA})
            r.raise_for_status()
            lines = [ln for ln in r.text.splitlines() if ln and not ln.startswith("#")]
            if len(lines) < 3 or not lines[0].startswith("Source"):
                raise RuntimeError(f"not a table: {r.text[:120]!r}")
            rows = "\n".join([lines[0]] + lines[3:])   # header, then data (lines 1-2 are units and dashes)
            df = pd.read_csv(io.StringIO(rows), sep="\t", dtype={"Source": "int64"}, skipinitialspace=True)
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(k, sid, "FAILED", type(e).__name__, str(e)[:100], flush=True)
            time.sleep(5)
            continue
        df.to_csv(f, index=False)     # an empty table is a real answer and is stored as such
        if k % 50 == 0:
            print(k, sid, len(df), flush=True)
        time.sleep(0.2)
    print(f"done, {failed} failed (not stored; rerun to retry)")


def epoch_difference(df: pd.DataFrame, drop_noisy: bool = False) -> tuple[float, int, int]:
    d = df[np.isfinite(df.FG) & (df.FG > 0)]
    if drop_noisy:
        d = d[d.noisyFlag == 0]
    a = d[d.TimeG <= T_DR2_END]
    if len(a) == 0 or len(d) == len(a):
        return np.nan, len(a), len(d) - len(a)
    return float(-2.5 * np.log10(d.FG.mean() / a.FG.mean())), len(a), len(d) - len(a)


def grade() -> None:
    t = pd.read_csv(WORK / "e1_targets.csv", dtype={"source_id": "int64"})
    s = pd.read_parquet(WORK / "stars.parquet").set_index("source_id")
    rows = []
    for sid in t.source_id:
        f = WORK / "epochs" / f"{sid}.csv"
        if not f.exists():
            rows.append({"source_id": sid, "status": "not fetched"})
            continue
        df = pd.read_csv(f)
        if df.empty:
            rows.append({"source_id": sid, "status": "no epoch photometry"})
            continue
        re, n_a, n_b = epoch_difference(df)
        rq, _, _ = epoch_difference(df, drop_noisy=True)
        st = s.loc[sid]
        rows.append({"source_id": sid, "status": "ok", "G": st.phot_g_mean_mag, "r": st.r, "m": st.m, "z": st.z, "q": st.q,
                     "clean": bool(st.clean), "r_epoch": re, "r_epoch_quiet": rq, "n_first": n_a, "n_added": n_b,
                     "n2_cat": st.dr2_phot_g_n_obs, "n3_cat": st.phot_g_n_obs})
    d = pd.DataFrame(rows)
    d.to_csv(WORK / "e1_stars.csv", index=False)
    u = d[(d.status == "ok") & (d.n_first >= MIN_TRANSITS) & (d.n_added >= MIN_TRANSITS) & np.isfinite(d.r_epoch)]
    out: dict = {"targets": int(len(t)), "status": d.status.value_counts().to_dict(), "usable": int(len(u))}

    def summarise(x: pd.DataFrame, col: str) -> dict:
        big = x[x[col].abs() > 0.005]
        bins = pd.qcut(x[col], 10, duplicates="drop")
        med = x.groupby(bins, observed=True)[[col, "r"]].median()
        slope = float(np.polyfit(med[col], med.r, 1)[0])
        return {"n": int(len(x)), "spearman": float(sps.spearmanr(x.r, x[col]).statistic), "slope_r_on_r_epoch": slope,
                "n_abs_gt_5mmag": int(len(big)),
                "sign_agreement": float((np.sign(big.r) == np.sign(big[col])).mean()) if len(big) else None,
                "robust_scatter_of_difference_mmag": 1e3 * float(1.4826 * np.median(np.abs((x.r - x[col]) - np.median(x.r - x[col])))),
                "median_difference_mmag": 1e3 * float(np.median(x.r - x[col]))}

    if len(u) >= 30:
        out["all_transits"] = summarise(u, "r_epoch")
        uq = u[np.isfinite(u.r_epoch_quiet)]
        out["without_noisy_transits"] = summarise(uq, "r_epoch_quiet")
        out["clean_only"] = summarise(u[u.clean], "r_epoch") if u.clean.sum() >= 30 else None
        a = out["all_transits"]
        out["E1_pass"] = bool(a["spearman"] >= 0.8 and 0.8 <= a["slope_r_on_r_epoch"] <= 1.2
                              and a["sign_agreement"] is not None and a["sign_agreement"] >= 0.9)
    else:
        out["E1_pass"] = None
        out["note"] = "not tested: fewer than 30 usable stars"
    (WORK / "e1.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"select": select, "fetch": fetch, "grade": grade}[sys.argv[1]]()
