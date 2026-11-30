"""H-0026 step 1: the DR3 dress rehearsal's data. Two samples, both from Gaia DR3 epoch photometry at VizieR (I/355/epphot,
the ~12 million sources DR3 published transits for) and from GOST.

    uv run python hunts/H-0026/scripts/01_fetch.py fields > hunts/H-0026/work/fetch_fields.log 2>&1
    uv run python hunts/H-0026/scripts/01_fetch.py deep   > hunts/H-0026/work/fetch_deep.log 2>&1
    uv run python hunts/H-0026/scripts/01_fetch.py gost   > hunts/H-0026/work/fetch_gost.log 2>&1

fields  Seeded random directions at 6 < |b| < 30 deg. For each, every transit of every DR3 source with epoch photometry
        within 0.5 deg (one cone query). A field is kept when at least MIN_STARS sources with median G 11-15.5 and 15 or
        more transits lie within 0.3 deg of its centre; the first N_FIELDS kept are the sample. Targets are those sources
        (at most MAX_PER_FIELD per field, lowest ids first); every source in the cone is a possible comparison star.
        Rejected directions are logged with the reason (work/fields.csv), so the selection is reproducible.
deep    Sources whose DR3 light curve already spans a deep minimum: trimmed G range above 3 mag and median G 10-14.5
        (gaiadr3.vari_summary, from the DR3 mirror), |b| > 8 deg, a seeded sample of N_DEEP. For each, the transits of everything within 0.25 deg.
gost    The scanning-law forecast for every target, one upload per field (GOST takes a CSV of positions).

Everything is resumable: a file on disk is not fetched again. A request that fails is logged and not stored.
One request at a time, a pause after each.
"""

from __future__ import annotations

import io
import sys
import time
from pathlib import Path

import httpx
import numpy as np
import pandas as pd

from oddsky.data import gaia, gost

WORK = Path(__file__).resolve().parents[1] / "work"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
UA = "oddsky/0.3 (+https://github.com/AlanShortz/oddsky; open-source astronomy)"
SEED, N_FIELDS, MAX_TRIES, MIN_STARS, MAX_PER_FIELD, N_DEEP = 26, 12, 80, 25, 40, 150
R_FIELD, R_INNER, R_DEEP, ROW_CAP = 0.5, 0.3, 0.25, 600000
COLS = ["Source", "RA_ICRS", "DE_ICRS", "TransitID", "TimeG", "FG", "e_FG", "Gmag", "NG", "noisyFlag"]
DTYPES = {"Source": "int64", "TransitID": "int64"}
DR3_FROM, DR3_TO = "2014-07-25T10:32:00", "2017-05-28T08:45:00"


def vizier(params: dict, timeout: float = 600) -> pd.DataFrame:
    r = httpx.get(VIZIER, params=params, timeout=timeout, headers={"User-Agent": UA})
    r.raise_for_status()
    lines = [ln for ln in r.text.splitlines() if ln and not ln.startswith("#")]
    if not lines:
        if "#Column" in r.text:
            return pd.DataFrame()          # a table header and no rows. Callers decide whether "no rows" is believable
        raise RuntimeError(f"not a table: {r.text[:160]!r}")
    if len(lines) < 3 or not lines[0].startswith(("Source", "_r")):
        raise RuntimeError(f"not a table: {r.text[:160]!r}")
    return pd.read_csv(io.StringIO("\n".join([lines[0]] + lines[3:])), sep="\t", dtype=DTYPES, skipinitialspace=True,
                       na_values=[""])


def cone(ra: float, dec: float, radius: float) -> pd.DataFrame:
    return vizier({"-source": "I/355/epphot", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rd": f"{radius}",
                   "-out": COLS, "-out.max": str(ROW_CAP)})


def galactic_b(ra: float, dec: float) -> float:
    a, d = np.radians(ra), np.radians(dec)
    ag, dg = np.radians(192.85948), np.radians(27.12825)
    return float(np.degrees(np.arcsin(np.sin(d) * np.sin(dg) + np.cos(d) * np.cos(dg) * np.cos(a - ag))))


def sep_deg(ra, dec, ra0, dec0):
    return np.hypot((np.asarray(ra) - ra0) * np.cos(np.radians(dec0)), np.asarray(dec) - dec0)


def star_table(d: pd.DataFrame, ra0: float, dec0: float) -> pd.DataFrame:
    g = d[np.isfinite(d.Gmag)].groupby("Source")
    s = pd.DataFrame({"ra": g.RA_ICRS.first(), "dec": g.DE_ICRS.first(), "g_med": g.Gmag.median(), "n": g.size()})
    s["sep_deg"] = sep_deg(s.ra, s.dec, ra0, dec0)
    return s.reset_index().rename(columns={"Source": "source_id"})


def fields() -> None:
    out = WORK / "fields"
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    log_f = WORK / "fields.csv"
    done = pd.read_csv(log_f) if log_f.exists() else pd.DataFrame(columns=["k", "ra", "dec", "b", "status", "n_sources", "n_targets", "rows"])
    rows = done.to_dict("records")
    kept = int((done.status == "kept").sum()) if len(done) else 0
    for k in range(MAX_TRIES):
        ra, dec = float(rng.uniform(0, 360)), float(np.degrees(np.arcsin(rng.uniform(-1, 1))))
        b = galactic_b(ra, dec)
        if kept >= N_FIELDS:
            break
        if len(done) and k in set(done.k):
            continue
        if not 6 < abs(b) < 30:
            rows.append(dict(k=k, ra=ra, dec=dec, b=b, status="latitude", n_sources=0, n_targets=0, rows=0))
            continue
        try:
            d = cone(ra, dec, R_FIELD)
        except Exception as e:  # noqa: BLE001  logged; the direction is retried on the next run
            print(k, "FAILED", type(e).__name__, str(e)[:120], flush=True)
            time.sleep(10)
            continue
        time.sleep(1.5)
        if len(d) >= ROW_CAP:
            rows.append(dict(k=k, ra=ra, dec=dec, b=b, status="row cap", n_sources=0, n_targets=0, rows=len(d)))
        else:
            s = star_table(d, ra, dec) if len(d) else pd.DataFrame(columns=["source_id", "g_med", "n", "sep_deg"])
            t = s[s.g_med.between(11, 15.5) & (s.n >= 15) & (s.sep_deg <= R_INNER)] if len(s) else s
            ok = len(t) >= MIN_STARS
            rows.append(dict(k=k, ra=ra, dec=dec, b=b, status="kept" if ok else "sparse", n_sources=len(s),
                             n_targets=min(len(t), MAX_PER_FIELD), rows=len(d)))
            if ok:
                d.to_csv(out / f"F{k:02d}.csv.gz", index=False)
                t.sort_values("source_id").head(MAX_PER_FIELD).to_csv(out / f"F{k:02d}_targets.csv", index=False)
                kept += 1
        print(rows[-1], flush=True)
        pd.DataFrame(rows).sort_values("k").to_csv(log_f, index=False)
    pd.DataFrame(rows).sort_values("k").to_csv(log_f, index=False)
    print(f"{kept} fields kept of {len(rows)} directions drawn")


def deep() -> None:
    out = WORK / "deep"
    out.mkdir(parents=True, exist_ok=True)
    lst = WORK / "deep_candidates.csv"
    if not lst.exists():
        # VizieR answers this all-table constraint with an empty table in under a second (seen 2026-11-29): silence, not
        # an answer. The DR3 mirror (ARI Heidelberg, through oddsky.data.gaia.adql) answers it in about 200 s.
        d = gaia.adql(
            "SELECT v.source_id, g.ra, g.dec, v.num_selected_g_fov, v.min_mag_g_fov, v.max_mag_g_fov, v.median_mag_g_fov, "
            "v.trimmed_range_mag_g_fov FROM gaiadr3.vari_summary AS v JOIN gaiadr3.gaia_source AS g ON g.source_id = v.source_id "
            "WHERE v.trimmed_range_mag_g_fov > 3 AND v.median_mag_g_fov BETWEEN 10 AND 14.5", timeout=900)
        if len(d) == 0:
            raise SystemExit("unavailable: the mirror returned no deep variables, which cannot be right")
        d = d.rename(columns={"source_id": "Source", "ra": "RA_ICRS", "dec": "DE_ICRS", "num_selected_g_fov": "NG",
                              "min_mag_g_fov": "Gmagmin", "max_mag_g_fov": "Gmagmax", "median_mag_g_fov": "Gmagmed",
                              "trimmed_range_mag_g_fov": "tdGmag"})
        d.to_csv(lst, index=False)
        print(len(d), "sources with a trimmed G range above 3 mag and median G 10-14.5", flush=True)
    c = pd.read_csv(lst, dtype=DTYPES)
    c["b"] = [galactic_b(r, d) for r, d in zip(c.RA_ICRS, c.DE_ICRS, strict=True)]
    c = c[c.b.abs() > 8].sort_values("Source")
    t = c.sample(min(N_DEEP, len(c)), random_state=SEED).sort_values("Source")
    t.to_csv(WORK / "deep_targets.csv", index=False)
    print(f"{len(c)} at |b| > 8 deg; {len(t)} sampled", flush=True)
    failed = 0
    for k, row in enumerate(t.itertuples()):
        f = out / f"{row.Source}.csv.gz"
        if f.exists():
            continue
        try:
            d = cone(row.RA_ICRS, row.DE_ICRS, R_DEEP)
            if len(d) == 0 or row.Source not in set(d.Source):
                raise RuntimeError(f"cone has {len(d)} rows and not the target")
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(k, row.Source, "FAILED", type(e).__name__, str(e)[:120], flush=True)
            time.sleep(10)
            continue
        d.to_csv(f, index=False)
        if k % 10 == 0:
            print(k, row.Source, len(d), "rows", d.Source.nunique(), "sources", "ROW CAP" if len(d) >= ROW_CAP else "", flush=True)
        time.sleep(1.5)
    print(f"done, {failed} failed (not stored; rerun to retry)")


def gost_all() -> None:
    out = WORK / "gost"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(f.name.replace("_targets.csv", ""), pd.read_csv(f, dtype={"source_id": "int64"})[["source_id", "ra", "dec"]])
            for f in sorted((WORK / "fields").glob("F*_targets.csv"))]
    if (WORK / "deep_targets.csv").exists():
        d = pd.read_csv(WORK / "deep_targets.csv", dtype=DTYPES).rename(columns={"Source": "source_id", "RA_ICRS": "ra", "DE_ICRS": "dec"})
        jobs += [(f"deep{i // 50}", d.iloc[i:i + 50][["source_id", "ra", "dec"]]) for i in range(0, len(d), 50)]
    failed = 0
    for name, t in jobs:
        f = out / f"{name}.csv"
        if f.exists():
            continue
        try:
            txt = gost.forecast([(str(r.source_id), float(r.ra), float(r.dec)) for r in t.itertuples()], DR3_FROM, DR3_TO)
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(name, "FAILED", type(e).__name__, str(e)[:160], flush=True)
            time.sleep(20)
            continue
        f.write_text(txt)
        print(name, len(t), "targets", txt.count("\n") - 1, "predicted transits", flush=True)
        time.sleep(5)
    print(f"done, {failed} failed (not stored; rerun to retry)")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    {"fields": fields, "deep": deep, "gost": gost_all}[sys.argv[1]]()
