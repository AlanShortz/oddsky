"""Gaia DR4 day: absence light curves. For each star, what Gaia recorded every time its scanning law crossed it:
matched at normal brightness, matched but faint, detected on board and matched to nothing, given to another source id,
not detected (with a limit), or not scanned.

    uv run python scripts/dr4_absence.py --stages probe                     # which assumed names are wrong (1-2 min)
    uv run python scripts/dr4_absence.py --targets candidates.csv           # OS-0014, its neighbours, every case, the list
    uv run python scripts/dr4_absence.py --simulate unmatched               # offline rehearsal on simulated DR4 tables

`--targets` is a CSV with a `source_id` column (Gaia DR3 ids) and, if you have them, `ra`, `dec` (degrees) and `name`.
Names the release spells differently are fixed without code: `--set abs.<key>=<value>` (keys: `--names`), and
`--set key=value` for the release preset (`src/oddsky/dr4day/config.py`).

Writes to ~/oddsky-runs/h0014/<release>/absence/ (or --out): names.csv, probe.json, gost.csv, per star
stars/<dr3 id>_lightcurve.csv and _events.csv, raw tables under raw/<dr3 id>/, summary.csv, summary.md, and for OS-0014
os0014_grade_draft.md and .json: the quantities the sealed forecast is graded on. With the real release the draft is
also copied to cases/OS-0014/predictions/dr4_occultation_grade_draft.md (a new file; the sealed forecast is never
opened for writing; --no-case-draft keeps it out of the repository).

Exit 0: every star answered. Exit 1: a name is wrong (the probe says which). Exit 2 and the word `unavailable`: the
archive, or part of it, did not answer; whatever is missing is named, and nothing missing is read as "no detection".
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from oddsky.analysis import absence as A
from oddsky.data import gost as gost_client
from oddsky.data.http import ArchiveUnavailable
from oddsky.dr4day import absence as D
from oddsky.dr4day import config
from oddsky.dr4day.archive import Archive, ArchiveError

CASE_DRAFT = Path("cases/OS-0014/predictions/dr4_occultation_grade_draft.md")
NEAR15 = Path("cases/OS-0014/reviews/gaia-2026-11-28/near15_gaiadr3.csv")


def target_list(path: str | None, with_cases: bool, root: Path = Path(".")) -> pd.DataFrame:
    """One row per DR3 id: [source_id (str), ra, dec, name, set]. OS-0014 first, then its neighbours, cases, the list."""
    o = D.OS0014
    rows = [dict(source_id=o["dr3_id"], ra=o["ra"], dec=o["dec"], name="OS-0014", set="os0014")]
    if (root / NEAR15).exists():
        near = pd.read_csv(root / NEAR15, dtype={"source_id": str}).set_index("source_id")
        rows += [dict(source_id=s, ra=float(near.ra[s]), dec=float(near.dec[s]), name=f"OS-0014 neighbour G={near.phot_g_mean_mag[s]:.1f}",
                      set="os0014_neighbour") for s in o["neighbours"] if s in near.index]
    if with_cases:
        from oddsky.dr4day import targets
        c = targets.from_cases(root)
        c = c[c.set == "cases"]
        rows += [dict(source_id=r.source_id, ra=r.ra, dec=r.dec, name=r.name, set="case") for r in c.itertuples()]
    if path:
        t = pd.read_csv(path, dtype={"source_id": str})
        if "source_id" not in t.columns:
            raise SystemExit(f"{path} has no source_id column")
        for r in t.itertuples():
            rows.append(dict(source_id=str(r.source_id).strip(), ra=float(getattr(r, "ra", np.nan)), dec=float(getattr(r, "dec", np.nan)),
                             name=str(getattr(r, "name", "")), set="candidate"))
    d = pd.DataFrame(rows)
    bad = d[~d.source_id.str.fullmatch(r"\d{6,19}")]
    if len(bad):
        raise SystemExit(f"not Gaia ids (were they read as floats?): {list(bad.source_id)[:5]}")
    return d.drop_duplicates("source_id").reset_index(drop=True)


def positions(arc, n: dict, t: pd.DataFrame, problems: list) -> pd.DataFrame:
    """Fill missing positions from the release (DR3 id -> DR4 id -> all_source_astrometry)."""
    need = t[~np.isfinite(t.ra) | ~np.isfinite(t.dec)]
    if not len(need):
        return t
    try:
        ids = D.resolve(arc, n, list(need.source_id))
        a = n["astrometry.source_id"]
        pos = arc.tap_in(f"SELECT {a} AS source_id, {n['astrometry.ra']} AS ra, {n['astrometry.dec']} AS dec FROM "
                         f"{D._tab(n, 'astrometry')} WHERE {a} IN ({{ids}})", list(ids.source_id), per=200)  # noqa: SLF001
        pos = pos.assign(source_id=pos.source_id.astype(str)).merge(ids[["dr3_source_id", "source_id"]], on="source_id").set_index("dr3_source_id")
        t = t.copy()
        for i in need.index:
            s = t.source_id[i]
            if s in pos.index:
                t.loc[i, ["ra", "dec"]] = [float(pos.ra[s]), float(pos.dec[s])]
    except (ArchiveError, ArchiveUnavailable) as e:
        problems.append(f"positions of {len(need)} targets: {type(e).__name__}: {str(e)[:200]}")
    return t


def forecasts(t: pd.DataFrame, out: Path, rel, problems: list, offline: pd.DataFrame | None) -> pd.DataFrame | None:
    """GOST for every target with a position, one upload, kept in gost.csv. None if GOST did not answer."""
    if offline is not None:
        return offline
    f = out / "gost.csv"
    have = A.parse_gost(f.read_text()) if f.exists() else None
    todo = t[np.isfinite(t.ra) & np.isfinite(t.dec)]
    if have is not None and set(todo.source_id) <= set(have.target):
        return have
    try:
        txt = gost_client.forecast([(r.source_id, float(r.ra), float(r.dec)) for r in todo.itertuples()],
                                   "2014-07-25T10:32:00", "2020-01-21T00:00:00")
    except ArchiveUnavailable as e:
        problems.append(f"GOST: {str(e)[:200]} (expected transits then come from comparison stars alone)")
        return have
    f.write_text(txt)
    return A.parse_gost(txt)


def write_star(out: Path, res: dict, row) -> dict:
    sid = row.source_id
    rec = dict(source_id=sid, name=row.name, set=row.set, status=res["status"], dr4_id=res.get("dr4_id", ""),
               problems=" | ".join(res["problems"]))
    if "lightcurve" not in res:
        return rec
    (out / "stars").mkdir(exist_ok=True)
    raw = out / "raw" / sid
    raw.mkdir(parents=True, exist_ok=True)
    res["lightcurve"].to_csv(out / "stars" / f"{sid}_lightcurve.csv", index=False)
    res["events"].to_csv(out / "stars" / f"{sid}_events.csv", index=False)
    res["field"].to_csv(raw / "all_source_field.csv", index=False)
    res["idmap"].to_csv(raw / "dr3_neighbourhood.csv", index=False)
    if res["tables"]["onboard_detection_af_xp"] is not None:
        res["tables"]["onboard_detection_af_xp"].to_csv(raw / "onboard_detection_af_xp.csv", index=False)
    for s, v in res["raw_epoch_photometry"].items():
        v.to_csv(raw / f"epoch_photometry_{s}.csv", index=False)
    for s, v in res["tables"]["epoch_astrometry"].items():
        v.to_csv(raw / f"epoch_astrometry_{s}.csv", index=False)
    s = res["summary"]
    ev = res["events"]
    rec.update(target_mag=res["target_mag"], baseline=s["baseline"], n_expected=s["n_expected"], n_informative=s["n_informative"],
               **{c: s[c] for c in A.CLASSES}, have_onboard=s["have_onboard"], reconcile=res["reconcile"]["statement"],
               n_events=len(ev), longest_run=int(ev.n_transits.max()) if len(ev) else 0,
               most_visits=int(ev.n_visits.max()) if len(ev) else 0,
               deepest_measured=float(ev.depth_max.max()) if len(ev) and ev.depth_max.notna().any() else np.nan,
               deepest_limit=float(ev.depth_limit.max()) if len(ev) and ev.depth_limit.notna().any() else np.nan,
               min_p_mundane=float(ev.p_mundane_run.min()) if len(ev) and ev.p_mundane_run.notna().any() else np.nan)
    return rec


def summary_md(recs: pd.DataFrame, probe: dict, rel_name: str, problems: list, simulated: bool) -> str:
    lines = [f"# Absence light curves, {rel_name}", "",
             ("**SIMULATED TABLES: a rehearsal of the code, not a result.**\n" if simulated else ""),
             f"{len(recs)} stars: " + ", ".join(f"{v} {k}" for k, v in recs.status.value_counts().items()) + ".", ""]
    if probe.get("fixes"):
        lines += ["## Names the release spells differently", ""] + [f"- {x}" for x in probe["fixes"]] + [""]
    if problems:
        lines += ["## Did not answer", ""] + [f"- {x}" for x in problems] + [""]
    ok = recs[recs.status != "unavailable"] if "n_expected" in recs.columns else recs.iloc[0:0]
    if len(ok):
        lines += ["## Per star", "", "| star | status | expected | normal | faint | unmatched | 2nd source | absent | no cover | events | longest run | deepest (mag) | limit (mag) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        f = lambda x: "" if pd.isna(x) else f"{x:.2f}"  # noqa: E731
        for r in ok.sort_values(["most_visits", "longest_run"], ascending=False).itertuples():
            lines.append(f"| {r.name or r.source_id} | {r.status} | {r.n_expected} | {r.matched_normal} | {r.matched_faint} | "
                         f"{r.unmatched_detection} | {r.second_source} | {r.no_detection} | {r.no_coverage + r.unknown_coverage} | "
                         f"{r.n_events} | {r.longest_run} | {f(r.deepest_measured)} | {f(r.deepest_limit)} |")
        lines += ["", f"Mundane-loss model: {A.DR3_LOSS.source}: p_loss {A.DR3_LOSS.p_loss}, p_repeat {A.DR3_LOSS.p_repeat} "
                      "(DR3's; re-measure on DR4 before quoting a false-alarm probability)."]
    bad = recs[recs.status == "unavailable"]
    if len(bad):
        lines += ["", "## unavailable", ""] + [f"- {r.name or r.source_id}: {r.problems}" for r in bad.itertuples()]
    return "\n".join(lines) + "\n"


def run(argv: list[str] | None = None, arc=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--targets", help="CSV with a source_id column (Gaia DR3 ids); optional ra, dec, name")
    ap.add_argument("--release", default="dr4")
    ap.add_argument("--set", action="append", default=[], metavar="key=value")
    ap.add_argument("--stages", default="probe,run")
    ap.add_argument("--out")
    ap.add_argument("--no-cases", action="store_true", help="leave out the cases in cases/")
    ap.add_argument("--no-case-draft", action="store_true", help="do not copy the OS-0014 draft grade into cases/OS-0014/predictions/")
    ap.add_argument("--simulate", choices=["ok", "unmatched", "second_source", "no_flux", "closed"],
                    help="run offline against simulated DR4 tables for OS-0014 with this cross-match behaviour")
    ap.add_argument("--names", action="store_true", help="print every table and column name relied on, with its status, and exit")
    ap.add_argument("--limit", type=int, help="at most this many stars (after OS-0014 and its neighbours)")
    a = ap.parse_args(argv)
    rel_over, abs_over = D.split_overrides(config.parse_overrides(a.set))
    n = D.names(abs_over)
    if a.names:
        print(D.names_table(n).to_string(index=False))
        return 0
    simulated = bool(a.simulate) or (arc is not None and getattr(arc.rel, "stand_in", False))
    offline_gost = None
    if a.simulate:
        from oddsky.dr4day import absence_sim
        offline_gost = A.parse_gost(Path("cases/OS-0014/data/external/gost_2014_2020.csv").read_text())
        sims = [] if a.simulate == "closed" else [absence_sim.os0014(a.simulate)]
        arc = absence_sim.SimArchive(sims, closed=a.simulate == "closed")
        interval = (56863.44, 58868.92)
        out = Path(a.out) if a.out else config.run_root() / "sim" / "absence"
        rel_name = f"simulated ({a.simulate})"
    else:
        rel = config.release(a.release, rel_over)
        if "schema" not in abs_over:
            n["schema"] = rel.schema
        arc = arc or Archive(rel)
        interval = (rel.epoch_start_mjd, rel.epoch_end_mjd)
        out = Path(a.out) if a.out else config.run_dir(rel) / "absence"
        rel_name = arc.rel.name
    out.mkdir(parents=True, exist_ok=True)
    D.names_table(n).to_csv(out / "names.csv", index=False)
    stages = set(a.stages.split(","))
    problems: list[str] = []
    probe: dict = {}
    if "probe" in stages:
        try:
            probe = D.probe(arc, n)
        except (ArchiveError, ArchiveUnavailable) as e:
            (out / "probe.json").write_text(json.dumps({"ok": False, "unavailable": str(e)[:400]}, indent=1))
            print(f"unavailable: the archive did not answer the probe ({type(e).__name__}: {str(e)[:200]}). Nothing was measured.")
            return 2
        (out / "probe.json").write_text(json.dumps(probe, indent=1, default=str))
        if probe["wrong"]:
            print("names the release does not have:")
            for x in probe["fixes"]:
                print("  ", x)
        else:
            print(f"probe: every table and column name is served by {n['schema']}")
        print("on-board table by position:", probe.get("onboard_by_position", "not tried"))
        if not probe["ok"]:
            print("a table or column the measurement needs is missing: fix the names above with --set and run again")
            return 1
    if "run" not in stages:
        return 0
    t = target_list(a.targets, with_cases=not a.no_cases and not a.simulate)
    if a.simulate:
        t = t[t.set.str.startswith("os0014")]
    if a.limit:
        t = pd.concat([t[t.set.str.startswith("os0014")], t[~t.set.str.startswith("os0014")].head(a.limit)])
    t = positions(arc, n, t, problems)
    gost = forecasts(t, out, arc.rel, problems, offline_gost)
    recs, os14 = [], None
    for k, row in enumerate(t.itertuples()):
        if not (np.isfinite(row.ra) and np.isfinite(row.dec)):
            recs.append(dict(source_id=row.source_id, name=row.name, set=row.set, status="unavailable", dr4_id="",
                             problems="no position: not in the target file and not found in the release"))
            continue
        g = None
        if gost is not None:
            g = gost[gost.target == row.source_id]
            if not len(g) and a.simulate:      # the rehearsal has one forecast; the neighbours are 5 arcsec away
                g = gost
        is14 = row.source_id == D.OS0014["dr3_id"]
        st = D.Settings(extra_dr3_ids=D.OS0014["neighbours"] if is14 else ())
        pr = A.Params(baseline_before=D.OS0014["baseline_before"]) if is14 else A.Params()
        res = D.star(arc, n, dr3_id=row.source_id, ra=float(row.ra), dec=float(row.dec), gost=g, interval=interval, settings=st, params=pr)
        recs.append(write_star(out, res, row))
        if is14:
            os14 = res
        print(f"[{k + 1}/{len(t)}] {row.name or row.source_id}: {res['status']}"
              + (f"; {res['summary']['n_expected']} expected, {len(res['events'])} event(s)" if "summary" in res else "")
              + ("; " + "; ".join(res["problems"]) if res["problems"] else ""), flush=True)
    recs = pd.DataFrame(recs)
    recs.to_csv(out / "summary.csv", index=False)
    (out / "summary.md").write_text(summary_md(recs, probe, rel_name, problems, simulated))
    if os14 is not None and "tables" in os14:
        q = D.os0014_quantities(os14)
        when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        md = D.os0014_grade_draft(q, os14, release=rel_name, when=when, simulated=simulated)
        (out / "os0014_grade_draft.json").write_text(json.dumps(q, indent=1, default=str))
        (out / "os0014_grade_draft.md").write_text(md)
        print(f"OS-0014 draft: outcome by test order {q['outcome_by_test_order']}; ingress band {q['ingress']['band']}; "
              f"on-board forecast {q['onboard']['result']}  ->  {out / 'os0014_grade_draft.md'}")
        if not simulated and not a.no_case_draft and a.release == "dr4":
            CASE_DRAFT.write_text(md)
            print(f"copied to {CASE_DRAFT} (a draft; the sealed forecast is untouched)")
    elif os14 is not None:
        print("OS-0014: unavailable, no draft grade written:", "; ".join(os14["problems"]))
    print(f"summary: {out / 'summary.md'}")
    n_bad = int((recs.status != "ok").sum())
    if n_bad or problems:
        print(f"unavailable: {n_bad} of {len(recs)} stars are not complete"
              + (f"; {'; '.join(problems)}" if problems else "") + ". See the problems column of summary.csv.")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(run())
