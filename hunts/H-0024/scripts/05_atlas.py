"""H-0024 step 5 (amendment 2): the sky test again, with ATLAS forced photometry, after ASAS-SN failed its own control.

    uv run python hunts/H-0024/scripts/05_atlas.py select          # work/atlas_targets.csv
    uv run python hunts/H-0024/scripts/05_atlas.py submit          # queue every target (resumable); work/atlas_tasks.csv
    uv run python hunts/H-0024/scripts/05_atlas.py collect         # download finished tasks to ~/oddsky-runs/h0024/atlas/
    uv run python hunts/H-0024/scripts/05_atlas.py grade           # work/atlas_vet.csv, work/t4_atlas.json

Rule (fixed in amendment 2). Nightly median flux from every row with a positive flux error, saturated or not: a star that
is saturated when bright is still bright. Reference = the median nightly flux outside the window MJD 57531-57901.
A "deep night" has flux below a quarter of the reference. Judged: at least 5 nights in the window, at least 15 outside,
reference at least 10 times the median nightly error. Confirmed: at least 3 deep nights in the window and, more than 60
days from it, at most 2% of nights deep (or one night). A task that failed or returned nothing is `unavailable` or `empty`, never "not confirmed".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

HERE = Path(__file__).resolve().parents[1]
WORK = HERE / "work"
RUNS = Path.home() / "oddsky-runs" / "h0024" / "atlas"
T2, T3 = 57531.0, 57901.0
MJD_MIN, MJD_MAX = 57230.0, 58270.0      # a year either side of the window
N_CONTROLS, SEED = 120, 24
GUARD = 60.0                              # days either side of the window that count as neither in nor out


def judge(raw: pd.DataFrame) -> dict:
    d = raw[(raw.dujy > 0) & np.isfinite(raw.ujy)]
    night = d.assign(n=np.floor(d.mjd)).groupby("n").agg(f=("ujy", "median"), e=("dujy", "median"))
    inw = (night.index > T2) & (night.index <= T3)
    out = night[(night.index < T2 - GUARD) | (night.index > T3 + GUARD)]     # an event need not end with the window
    if inw.sum() < 5 or len(out) < 15:
        return {"judged": False, "nights_in": int(inw.sum()), "nights_out": int(len(out))}
    ref = float(out.f.median())
    if ref < 10 * float(night.e.median()):
        return {"judged": False, "nights_in": int(inw.sum()), "nights_out": int(len(out)), "note": "too faint for ATLAS"}
    deep_in = int((night.f[inw] < 0.25 * ref).sum())
    deep_out = int((out.f < 0.25 * ref).sum())
    return {"judged": True, "ref_ujy": ref, "nights_in": int(inw.sum()), "nights_out": int(len(out)), "deep_in": deep_in,
            "deep_out": deep_out, "min_frac_in": float(night.f[inw].min() / ref),
            "confirmed": bool(deep_in >= 3 and deep_out <= max(1, 0.02 * len(out)))}


def select() -> None:
    t = pd.read_csv(WORK / "vet_targets.csv", dtype={"source_id": "int64"})
    S = t[(t.arm == "S") & (t.dec > -50)]                       # ATLAS did not reach the far south in 2016-17
    ctl = t[(t.arm == "S_control") & (t.dec > -50)].sample(N_CONTROLS, random_state=SEED)
    out = pd.concat([S, ctl])
    out.to_csv(WORK / "atlas_targets.csv", index=False)
    print(out.arm.value_counts().to_dict(), "| arm S south of -50 and left out:", int(((t.arm == "S") & (t.dec <= -50)).sum()))


def submit() -> None:
    from oddsky.data import atlas

    t = pd.read_csv(WORK / "atlas_targets.csv", dtype={"source_id": "int64"})
    f = WORK / "atlas_tasks.csv"
    rows = pd.read_csv(f, dtype={"source_id": "int64"}).to_dict("records") if f.exists() else []
    have = {r["source_id"] for r in rows}
    t["rank"] = t.groupby("arm").cumcount()
    for r in t.sort_values(["rank", "arm"]).itertuples():
        if r.source_id in have:
            continue
        try:
            url = atlas.submit(r.ra, r.dec, mjd_min=MJD_MIN, mjd_max=MJD_MAX, use_reduced=True, max_wait_s=3600)
        except Exception as e:  # noqa: BLE001
            print(r.source_id, "submit failed:", str(e)[:120], flush=True)
            continue
        rows.append({"source_id": r.source_id, "arm": r.arm, "task": url})
        pd.DataFrame(rows).to_csv(f, index=False)
        print(len(rows), r.source_id, r.arm, url, flush=True)


def collect() -> None:
    from oddsky.data import atlas

    RUNS.mkdir(parents=True, exist_ok=True)
    tasks = pd.read_csv(WORK / "atlas_tasks.csv", dtype={"source_id": "int64"})
    n = 0
    for r in tasks.itertuples():
        f = RUNS / f"{r.source_id}.txt"
        if f.exists():
            n += 1
            continue
        try:
            st = atlas.status(r.task)
            if st.get("finishtimestamp") and st.get("result_url"):
                f.write_text(atlas.download(st["result_url"]))
                n += 1
            elif st.get("finishtimestamp"):
                (RUNS / f"{r.source_id}.failed").write_text(json.dumps(st)[:500])
        except Exception as e:  # noqa: BLE001
            print(r.source_id, "not collected:", str(e)[:100], flush=True)
    print(f"{n} of {len(tasks)} collected", flush=True)


def grade() -> None:
    from oddsky.data import atlas

    t = pd.read_csv(WORK / "atlas_targets.csv", dtype={"source_id": "int64"})
    rows = []
    for r in t.itertuples():
        f = RUNS / f"{r.source_id}.txt"
        if not f.exists():
            rows.append({"source_id": r.source_id, "arm": r.arm, "G": r.phot_g_mean_mag, "status": "unavailable", "judged": False})
            continue
        raw = atlas.parse(f.read_text())
        j = judge(raw) if len(raw) else {"judged": False}
        rows.append({"source_id": r.source_id, "arm": r.arm, "G": r.phot_g_mean_mag, "status": "ok" if len(raw) else "empty", **j})
    d = pd.DataFrame(rows)
    d["confirmed"] = d.get("confirmed", False)
    d["confirmed"] = d.confirmed.where(d.confirmed.notna(), False).astype(bool)
    d.to_csv(WORK / "atlas_vet.csv", index=False)
    out: dict = {"status": d.groupby(["arm", "status"]).size().unstack(fill_value=0).to_dict("index")}
    for arm, x in d.groupby("arm"):
        j = x[x.judged.astype(bool)]
        out[arm] = {"targets": int(len(x)), "judged": int(len(j)), "confirmed": int(j.confirmed.sum()),
                    "confirmed_ids": [int(i) for i in j[j.confirmed].source_id]}
    os14 = d[d.source_id == 6733428488637673984]
    out["instrument_check_os0014"] = os14.drop(columns=["source_id"]).iloc[0].to_dict() if len(os14) else None
    if out.get("S", {}).get("judged") and out.get("S_control", {}).get("judged"):
        a, b = out["S"], out["S_control"]
        p = float(sps.fisher_exact([[a["confirmed"], a["judged"] - a["confirmed"]], [b["confirmed"], b["judged"] - b["confirmed"]]], alternative="greater").pvalue)
        out["T4_atlas"] = {"fisher_p": p, "pass": bool(p < 0.001)}
    (WORK / "t4_atlas.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    {"select": select, "submit": submit, "collect": collect, "grade": grade}[sys.argv[1]]()
