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
SAT = {"ZTF": 13.0, "ASAS-SN": 10.5, "ATLAS": 12.0}   # a baseline brighter than this is not trusted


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
    s = pd.read_parquet(os.path.join(WORK, "sample_stars.parquet"))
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


SNAD = "https://db.ztf.snad.space/api/v3/data/latest/circle/full/json"


def fetch_ztf_snad(ra, dec, radius_arcsec=2.0):
    """ZTF data-release light curves from the SNAD mirror (db.ztf.snad.space).

    IRSA's own light-curve service did not answer on 2026-11-29 (every request timed out), so `oddsky.data.ztf` could
    not be used. SNAD serves the same public data release, good detections only, one object per field, filter and
    readout channel. An empty answer is 'empty'; anything else that is not data is 'unavailable'."""
    import httpx

    if dec < -31:
        return pd.DataFrame(), "out_of_footprint"
    r = httpx.get(SNAD, params={"ra": ra, "dec": dec, "radius_arcsec": radius_arcsec}, timeout=90,
                  headers={"User-Agent": "astro-research-script"})
    r.raise_for_status()
    js = r.json()
    if not isinstance(js, dict):
        raise RuntimeError("SNAD did not answer with a table of objects")
    rows = []
    for oid, o in js.items():
        m = o["meta"]
        for x in o["lc"]:
            rows.append((x["mjd"], x["mag"], x["magerr"], "ZTF_" + m["filter"][-1], f"{m['fieldid']}:{m['rcid']}", oid))
    if not rows:
        return pd.DataFrame(), "empty"
    df = pd.DataFrame(rows, columns=["t_mjd", "mag", "err", "band", "camera", "oid"])
    return df.assign(survey="ZTF", flag="").sort_values("t_mjd").reset_index(drop=True), "ok"


def fetch_one(survey, ra, dec):
    """(light curve, status). A failure of any kind is 'unavailable'; 'empty' only when the archive said so."""
    try:
        if survey == "ztf":
            return fetch_ztf_snad(ra, dec)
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


def atlas_env():
    env = os.path.expanduser("~/.config/oddsky/atlas.env")
    if os.path.exists(env):
        for line in open(env):
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.strip().removeprefix("export ").split("=", 1)
                os.environ.setdefault(k, v.strip("'\""))


def atlas_window(r):
    """[t_prev - 400 d, t_next + 400 d], not before the survey: enough for a baseline on both sides."""
    return max(57230.0, float(r.t_prev) - 400.0), float(r.t_next) + 400.0


def fetch_atlas(t, limit=0, max_wait_s=6 * 3600):
    """ATLAS forced photometry is a queue: submit every target's window first, then collect.

    A task that fails or does not finish is 'unavailable'."""
    from oddsky.data import atlas

    atlas_env()
    os.makedirs(f"{CACHE}/atlas", exist_ok=True)
    tasks_path = f"{CACHE}/atlas/tasks.json"
    tasks = json.load(open(tasks_path)) if os.path.exists(tasks_path) else {}
    todo = []
    for _, r in t.iterrows():
        base = f"{CACHE}/atlas/{int(r.cntr)}"
        if os.path.exists(base + ".json") and json.load(open(base + ".json"))["status"] != "unavailable":
            continue
        if r.t_next + 400 < 57230.0:
            with open(base + ".json", "w") as fh:
                json.dump({"status": "before_survey", "rows": 0}, fh)
            continue
        todo.append(r)
        if limit and len(todo) >= limit:
            break
    for r in todo:
        key = str(int(r.cntr))
        if key not in tasks:
            try:
                lo, hi = atlas_window(r)
                tasks[key] = atlas.submit(float(r.ra), float(r.dec), mjd_min=lo, mjd_max=hi)
                print("submitted", key, flush=True)
            except Exception as e:  # noqa: BLE001
                print("submit failed", key, str(e)[:120], flush=True)
            with open(tasks_path, "w") as fh:
                json.dump(tasks, fh)
    t0 = time.time()
    pending = [r for r in todo if str(int(r.cntr)) in tasks]
    for r in todo:
        if str(int(r.cntr)) not in tasks:
            with open(f"{CACHE}/atlas/{int(r.cntr)}.json", "w") as fh:
                json.dump({"status": "unavailable", "rows": 0, "note": "not submitted"}, fh)
    while pending and time.time() - t0 < max_wait_s:
        still = []
        for r in pending:
            key, base = str(int(r.cntr)), f"{CACHE}/atlas/{int(r.cntr)}"
            try:
                st = atlas.status(tasks[key])
                if not st.get("finishtimestamp"):
                    still.append(r)
                    continue
                if not st.get("result_url"):       # the server finished with nothing: no images, or an error
                    status, df = ("empty" if "No data" in str(st.get("error_msg")) else "unavailable"), pd.DataFrame()
                else:
                    df = atlas.to_series(atlas.parse(atlas.download(st["result_url"])))
                    status = "ok" if len(df) else "empty"
            except Exception as e:  # noqa: BLE001
                print("  failed:", key, type(e).__name__, str(e)[:120], flush=True)
                status, df = "unavailable", pd.DataFrame()
            if status == "ok":
                df.to_parquet(base + ".parquet", index=False)
            with open(base + ".json", "w") as fh:
                json.dump({"status": status, "rows": int(len(df)), "task": tasks[key]}, fh)
            print(f"atlas {key} {r.role} {status} {len(df)} rows, {len(still)}+ waiting", flush=True)
        pending = still
        if pending:
            time.sleep(30)
    for r in pending:
        with open(f"{CACHE}/atlas/{int(r.cntr)}.json", "w") as fh:
            json.dump({"status": "unavailable", "rows": 0, "note": "not finished in time", "task": tasks[str(int(r.cntr))]}, fh)


def fetch(survey, limit):
    t = pd.read_csv(os.path.join(WORK, "vet_targets.csv"))
    if survey == "atlas":
        t = atlas_wanted(t)
        print("ATLAS targets:", t.role.value_counts().to_dict(), flush=True)
        return fetch_atlas(t, limit)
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


EMPTY = {"n_in": 0, "n_faint": 0, "n_normal": 0, "nights": 0, "near_faint": 0, "max_drop": np.nan, "groups": 0,
         "br_points": 0, "br_run": 0, "br_run_nights": 0, "br_t0": np.nan, "br_t1": np.nan, "br_depth": np.nan}


def grade_series(df, survey, r):
    """Counts of one survey's points for one target, by the preregistered definitions (and amendment A3).

    Groups are band and camera, except ATLAS, whose sites share a photometric system and are pooled per band."""
    out = dict(EMPTY)
    if df.empty:
        return out
    cam = df["camera"] if "camera" in df and survey != "ATLAS" else pd.Series("", index=df.index)
    pts = []
    for _, g in df.groupby([df["band"], cam]):
        good = g[g.flag == ""]
        outside = good[(good.t_mjd < r.t_prev - PAD) | (good.t_mjd > r.t_next + PAD)]
        if len(outside) < 20:
            continue
        base = float(outside.mag.median())
        if base < SAT[survey]:
            continue
        sc = float(1.4826 * (outside.mag - base).abs().median())
        w = g[(g.t_mjd > r.t_prev) & (g.t_mjd < r.t_next) & g.flag.isin(["", "upper_limit"])]
        w = w[(w.flag == "") | (w.mag >= base + 0.5)]            # a limit brighter than that says nothing
        out["groups"] += 1
        if w.empty:
            continue
        det = (w.flag == "").to_numpy()
        drop = (w.mag - base).to_numpy()
        pts.append(pd.DataFrame({"t": w.t_mjd.to_numpy(), "det": det, "drop": drop,
                                 "faint": np.where(det, drop >= max(0.3, 5 * sc), True),
                                 "normal": det & (np.abs(drop) <= max(0.15, 3 * sc))}))
    if not pts:
        return out
    p = pd.concat(pts).sort_values("t").reset_index(drop=True)
    w = p[(p.t >= r.t_first - WINDOW) & (p.t <= r.t_last + WINDOW)]
    near = (np.abs(w.t - r.t_first) <= NEAR) | (np.abs(w.t - r.t_last) <= NEAR)
    out.update(n_in=len(w), n_faint=int(w.faint.sum()), n_normal=int(w.normal.sum()),
               near_faint=int((w.faint & near).sum()), nights=int(np.floor(w.t).nunique()),
               max_drop=float(w["drop"][w.det].max()) if w.det.any() else np.nan)
    # A3: the longest unbroken run of faint points anywhere between the bracketing quiet NEOWISE epochs
    run = (p.faint != p.faint.shift()).cumsum()
    best = None
    for _, g in p[p.faint].groupby(run[p.faint]):
        key = (int(np.floor(g.t).nunique()), len(g))
        if best is None or key > best[0]:
            best = (key, g)
    out["br_points"] = len(p)
    if best is not None:
        g = best[1]
        out.update(br_run=len(g), br_run_nights=best[0][0], br_t0=float(g.t.min()), br_t1=float(g.t.max()),
                   br_depth=float(g["drop"][g.det].max()) if g.det.any() else np.nan)
    return out


def bracket(c):
    """A3: 'seen' if at least 3 consecutive points on at least 2 nights are faint with no normal point between."""
    if c["br_run"] >= 3 and c["br_run_nights"] >= 2:
        return "seen"
    return "not_seen" if c["br_points"] >= 10 else "untested"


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
    """A1 and A6: dark or >= 1 mag candidates that ZTF neither confirms nor refutes and that the position test did
    not already show to be association artifacts, and their paired controls."""
    g = pd.read_csv(os.path.join(WORK, "vetting.csv"))
    p = pd.read_csv(os.path.join(WORK, "position_test.csv"))
    art = set(p[(p.channel == "dark") & (p.n_seen >= 3)].cntr) | set(p[(p.channel == "down") & (p.n_seen_other >= 3)].cntr)
    c = g[(g.role == "candidate") & ((g.n_dark > 0) | (g.depth1 >= 1.0)) & (g.ztf_verdict == "untested") & ~g.cntr.isin(art)]
    return t[t.cntr.isin(set(c.cntr)) | t.paired_with.isin(set(c.cntr))]


def grade():
    t = pd.read_csv(os.path.join(WORK, "vet_targets.csv"))
    rows = []
    for _, r in t.iterrows():
        row = {"cntr": int(r.cntr), "role": r.role}
        vs, br = {}, {}
        for survey, name in (("ztf", "ZTF"), ("asassn", "ASAS-SN"), ("atlas", "ATLAS")):
            base = f"{CACHE}/{survey}/{int(r.cntr)}"
            status = json.load(open(base + ".json"))["status"] if os.path.exists(base + ".json") else "not_asked"
            c = dict(EMPTY)
            if status == "ok":
                c = grade_series(pd.read_parquet(base + ".parquet"), name, r)
            v = verdict(c) if status == "ok" else "untested"
            vs[survey] = v
            br[survey] = bracket(c) if status == "ok" else "untested"
            row.update({f"{survey}_bracket": br[survey], f"{survey}_br_run": c["br_run"],
                        f"{survey}_br_nights": c["br_run_nights"], f"{survey}_br_t0": c["br_t0"],
                        f"{survey}_br_t1": c["br_t1"], f"{survey}_br_depth": c["br_depth"]})
            row.update({f"{survey}_status": status, f"{survey}_verdict": v, f"{survey}_n_in": c["n_in"],
                        f"{survey}_n_faint": c["n_faint"], f"{survey}_n_normal": c["n_normal"],
                        f"{survey}_nights": c["nights"], f"{survey}_max_drop": c["max_drop"]})
        row["verdict"] = combine(vs)
        seen = [k for k, v in br.items() if v == "seen"]
        row["bracket"] = ("seen" if seen else "not_seen" if any(v == "not_seen" for k, v in br.items() if k != "asassn")
                          else "not_seen_asassn_only" if br["asassn"] == "not_seen" else "untested")
        row["bracket_by"] = "+".join(seen)
        rows.append(row)
    out = t.merge(pd.DataFrame(rows), on=["cntr", "role"])
    out.to_csv(os.path.join(WORK, "vetting.csv"), index=False)
    tab = out.groupby(["role", "verdict"]).size().unstack(fill_value=0)
    print(tab.to_string())
    tb = out.groupby(["role", "bracket"]).size().unstack(fill_value=0)
    print(tb.to_string())
    st = {s: out.groupby("role")[f"{s}_status"].value_counts().unstack(fill_value=0).to_dict("index") for s in ("ztf", "asassn", "atlas")}
    with open(os.path.join(WORK, "vetting_summary.json"), "w") as fh:
        json.dump({"verdicts": tab.to_dict("index"), "bracket": tb.to_dict("index"), "archive_status": st}, fh, indent=1)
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
