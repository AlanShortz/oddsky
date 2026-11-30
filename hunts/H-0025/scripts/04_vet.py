"""Vet the fade candidates, and as many matched controls, against independent optical photometry.

    uv run python hunts/H-0025/scripts/04_vet.py select     # the vet list and its controls (seeded)
    uv run python hunts/H-0025/scripts/04_vet.py fetch [--survey ztf|asassn] [--limit N]   # resumable; log to a file
    uv run python hunts/H-0025/scripts/04_vet.py grade      # the preregistered rule -> work/vetting.csv

Fetched light curves are cached in ~/oddsky-runs/h0025/vet/<survey>/<cntr>.parquet with a status file beside each:
"ok", "empty" (the archive answered: no source) or "unavailable" (it did not answer). Only "ok" can confirm or refute.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
CACHE = os.path.expanduser("~/oddsky-runs/h0025/vet")
SEED, MAX_VET = 25, 600
WINDOW, NEAR, PAD = 5.0, 1.5, 30.0        # days
SAT = {"ZTF": 13.0, "ASAS-SN": 10.5, "ATLAS": 12.5}   # a baseline brighter than this is not trusted


def select():
    c = pd.read_csv(os.path.join(WORK, "candidates.csv"))
    rng = np.random.default_rng(SEED)
    if len(c) > MAX_VET:
        must = (c.depth1 >= 2.0) | (c.n_dark >= 2)
        rest = c[~must]
        pick = rest.iloc[np.sort(rng.choice(len(rest), size=min(MAX_VET, len(rest)), replace=False))]
        c = pd.concat([c[must].assign(stratum="must"), pick.assign(stratum="random")], ignore_index=True)
    else:
        c = c.assign(stratum="all")
    s = pd.read_csv(os.path.join(WORK, "sample_stars.csv"))
    s = s[~s.event & ~s.mirror_event & s.parent].reset_index(drop=True)
    used = np.zeros(len(s), dtype=bool)
    rows = []
    for _, r in c.sample(frac=1.0, random_state=SEED).iterrows():   # random order, so that pairing favours nobody
        d = np.abs(s.base1.to_numpy() - r.base1)
        d[used] = np.inf
        j = int(np.argmin(d))
        used[j] = True
        rows.append({"cntr": int(s.cntr[j]), "ra": s.ra[j], "dec": s.dec[j], "base1": s.base1[j], "base2": s.base2[j],
                     "paired_with": int(r.cntr), "t_first": r.t_first, "t_last": r.t_last, "t_prev": r.t_prev,
                     "t_next": r.t_next, "role": "control"})
    cand = c[["cntr", "ra", "dec", "base1", "base2", "t_first", "t_last", "t_prev", "t_next", "stratum", "channel",
              "depth1", "depth2", "n_down", "n_dark"]].assign(role="candidate", paired_with=0)
    out = pd.concat([cand, pd.DataFrame(rows)], ignore_index=True)
    out["cntr"] = out["cntr"].astype("int64")
    out["paired_with"] = out["paired_with"].astype("int64")
    out.to_csv(os.path.join(WORK, "vet_targets.csv"), index=False)
    print(out.role.value_counts().to_dict(), out.stratum.value_counts().to_dict())


def fetch_one(survey, ra, dec):
    """(light curve, status). A failure of any kind is 'unavailable'; 'empty' only when the archive said so."""
    try:
        if survey == "ztf":
            from oddsky.data import ztf
            df, prov = ztf.lightcurve(ra, dec, radius_arcsec=2.0)
            note = "; ".join(prov.notes)
            if "south of ZTF" in note:
                return df, "out_of_footprint"
        elif survey == "atlas":
            from oddsky.data import atlas
            env = os.path.expanduser("~/.config/oddsky/atlas.env")
            if os.path.exists(env):
                for line in open(env):
                    if "=" in line and not line.lstrip().startswith("#"):
                        k, v = line.strip().removeprefix("export ").split("=", 1)
                        os.environ.setdefault(k, v.strip("'\""))
            os.makedirs(f"{CACHE}/atlas_raw", exist_ok=True)
            df, prov = atlas.lightcurve(ra, dec, mjd_min=57230.0, max_wait_s=5400,
                                        raw_cache=f"{CACHE}/atlas_raw/{ra:.5f}_{dec:.5f}.txt")
            note = "; ".join(prov.notes)
        else:
            from oddsky.data import asassn
            df, prov = asassn.lightcurve(ra, dec, radius_arcsec=5.0)
            note = "; ".join(prov.notes)
            if prov.status == "unavailable" and "NoneType" in note:
                return df, "empty"          # the client returns None for "no source in the cone"
        return df, (prov.status if prov.status in ("empty", "unavailable") else "ok")
    except Exception as e:  # noqa: BLE001
        print("  failed:", type(e).__name__, str(e)[:120], flush=True)
        return pd.DataFrame(), "unavailable"


def fetch(survey, limit):
    t = pd.read_csv(os.path.join(WORK, "vet_targets.csv"))
    if survey == "atlas":
        t = atlas_wanted(t)
        print("ATLAS targets:", t.role.value_counts().to_dict(), flush=True)
    os.makedirs(f"{CACHE}/{survey}", exist_ok=True)
    done = 0
    for i, r in t.iterrows():
        base = f"{CACHE}/{survey}/{int(r.cntr)}"
        if os.path.exists(base + ".json") and json.load(open(base + ".json"))["status"] != "unavailable":
            continue
        t0 = time.time()
        df, status = fetch_one(survey, float(r.ra), float(r.dec))
        if status == "ok":
            df.to_parquet(base + ".parquet", index=False)
        with open(base + ".json", "w") as fh:
            json.dump({"status": status, "rows": int(len(df)), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh)
        done += 1
        print(f"{i + 1}/{len(t)} {survey} {int(r.cntr)} {r.role} {status} {len(df)} rows {time.time() - t0:.1f}s", flush=True)
        if limit and done >= limit:
            break


def grade_series(df, survey, r):
    """Counts of in-event points of one survey for one target, by the preregistered definitions."""
    out = {"n_in": 0, "n_faint": 0, "n_normal": 0, "nights": 0, "near_faint": 0, "max_drop": np.nan, "groups": 0}
    nights, drops = set(), []
    cam = df["camera"] if "camera" in df else pd.Series("", index=df.index)
    for _, g in df.groupby([df["band"], cam]):
        good = g[g.flag == ""]
        outside = good[(good.t_mjd < r.t_prev - PAD) | (good.t_mjd > r.t_next + PAD)]
        if len(outside) < 20:
            continue
        base = float(outside.mag.median())
        if base < SAT[survey]:
            continue
        sc = float(1.4826 * (outside.mag - base).abs().median())
        w = g[(g.t_mjd >= r.t_first - WINDOW) & (g.t_mjd <= r.t_last + WINDOW) & g.flag.isin(["", "upper_limit"])]
        w = w[(w.flag == "") | (w.mag >= base + 0.5)]            # a limit brighter than that says nothing
        out["groups"] += 1
        if w.empty:
            continue
        faint = np.where(w.flag == "", w.mag - base >= max(0.3, 5 * sc), True)
        normal = (w.flag == "").to_numpy() & (np.abs(w.mag - base) <= max(0.15, 3 * sc)).to_numpy()
        near = (np.abs(w.t_mjd - r.t_first) <= NEAR) | (np.abs(w.t_mjd - r.t_last) <= NEAR)
        out["n_in"] += len(w)
        out["n_faint"] += int(faint.sum())
        out["n_normal"] += int(normal.sum())
        out["near_faint"] += int((faint & near.to_numpy()).sum())
        nights |= set(np.floor(w.t_mjd).astype(int))
        drops += list((w.mag - base)[w.flag == ""])
    out["nights"] = len(nights)
    out["max_drop"] = float(np.max(drops)) if drops else np.nan
    return out


def verdict(c):
    if c["n_in"] >= 2 and c["nights"] >= 2 and c["n_faint"] >= 0.8 * c["n_in"]:
        return "confirmed_long"
    if c["near_faint"] >= 1 and c["n_normal"] >= 1:
        return "confirmed_brief"
    if c["n_in"] >= 3 and c["nights"] >= 2 and c["n_normal"] >= 0.8 * c["n_in"]:
        return "refuted"
    return "untested"


def combine(by):
    """One verdict from the surveys' verdicts. Amendment A1: ASAS-SN alone cannot refute."""
    vs = list(by.values())
    conf = [v for v in vs if v.startswith("confirmed")]
    if conf and "refuted" in vs:
        return "conflict"
    for v in ("confirmed_long", "confirmed_brief"):
        if v in vs:
            return v
    if "refuted" in (by["ztf"], by["atlas"]):
        return "refuted"
    return "refuted_asassn_only" if by["asassn"] == "refuted" else "untested"


def atlas_wanted(t):
    """Amendment A1: dark or >= 1 mag candidates that ZTF neither confirms nor refutes, and their paired controls."""
    g = pd.read_csv(os.path.join(WORK, "vetting.csv"))
    c = g[(g.role == "candidate") & ((g.n_dark > 0) | (g.depth1 >= 1.0)) & (g.ztf_verdict == "untested")]
    return t[t.cntr.isin(set(c.cntr)) | t.paired_with.isin(set(c.cntr))]


def grade():
    t = pd.read_csv(os.path.join(WORK, "vet_targets.csv"))
    rows = []
    for _, r in t.iterrows():
        row = {"cntr": int(r.cntr), "role": r.role}
        vs = {}
        for survey, name in (("ztf", "ZTF"), ("asassn", "ASAS-SN"), ("atlas", "ATLAS")):
            base = f"{CACHE}/{survey}/{int(r.cntr)}"
            status = json.load(open(base + ".json"))["status"] if os.path.exists(base + ".json") else "not_asked"
            c = {"n_in": 0, "n_faint": 0, "n_normal": 0, "nights": 0, "near_faint": 0, "max_drop": np.nan, "groups": 0}
            if status == "ok":
                c = grade_series(pd.read_parquet(base + ".parquet"), name, r)
            v = verdict(c) if status == "ok" else "untested"
            vs[survey] = v
            row.update({f"{survey}_status": status, f"{survey}_verdict": v, f"{survey}_n_in": c["n_in"],
                        f"{survey}_n_faint": c["n_faint"], f"{survey}_n_normal": c["n_normal"],
                        f"{survey}_nights": c["nights"], f"{survey}_max_drop": c["max_drop"]})
        row["verdict"] = combine(vs)
        rows.append(row)
    out = t.merge(pd.DataFrame(rows), on=["cntr", "role"])
    out.to_csv(os.path.join(WORK, "vetting.csv"), index=False)
    tab = out.groupby(["role", "verdict"]).size().unstack(fill_value=0)
    print(tab.to_string())
    st = {s: out.groupby("role")[f"{s}_status"].value_counts().unstack(fill_value=0).to_dict("index") for s in ("ztf", "asassn", "atlas")}
    with open(os.path.join(WORK, "vetting_summary.json"), "w") as fh:
        json.dump({"verdicts": tab.to_dict("index"), "archive_status": st}, fh, indent=1)
    bad = sum((out[f"{s}_status"] == "unavailable").sum() for s in ("ztf", "asassn"))
    if bad > 0.5 * 2 * len(out):
        sys.exit("most fetches failed: this grading is not a result")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["select", "fetch", "grade"])
    ap.add_argument("--survey", default="ztf", choices=["ztf", "asassn", "atlas"])
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    if a.step == "select":
        select()
    elif a.step == "fetch":
        fetch(a.survey, a.limit)
    else:
        grade()
