"""H-0028 step 13: the catalogue. Every event that a survey outside Gaia confirms, with what Gaia's own tables,
SIMBAD and VSX say about its star, a class, and which systems had recorded it.

    python hunts/H-0028/scripts/13_catalogue.py VET_DIR

Reads VET_DIR/events_outside.csv (11_outside.py, planted stars already removed). For confirmed events that lack the
neighbour checks (weak events got positions only) it runs the cones of 07_gaia_context.py; for every confirmed event
it asks `oddsky.librarian.prior_art` (SIMBAD, NED, VSX and other catalogues, ADS) once and keeps the answer in
VET_DIR/prior_art/<source_id>.json.

Class, from catalogues only, first match wins:
  R CrB or DY Per        Gaia class RCB, or SIMBAD RC*, or VSX type RCB / DYPer
  cataclysmic variable   Gaia class CV, SIMBAD CV* / No* / AM* / DN*, VSX UG / NL / AM / N / VY / ZAND / IBWD / DQ
  young star             Gaia vari_yso or class YSO, SIMBAD Y*O / TT* / Or* / Ae* / HH, VSX INS / UXOR / TTS / EXOR / FUOR / YSO / CTTS / WTTS
  long-period variable   Gaia vari_long_period_variable or class LPV, SIMBAD Mi* / LP* / AB* / C* / S*, VSX M / SR / L / LPV
  eclipsing binary       Gaia vari_eclipsing_binary or class ECL, SIMBAD EB*, VSX E / EA / EB / EW
  extragalactic          Gaia QSO or galaxy candidate, SIMBAD AGN / QSO / G / Sy* / BLL, a NED redshift, Milliquas
  other catalogued       any other SIMBAD type than "*" or any VSX entry
  unexplained            none of the above; also a star catalogued as R CrB or long-period variable whose parallax
                         makes it a dwarf (absolute G > 3 and BP-RP < 2), which neither class can be
A type that its own catalogue marks uncertain (VSX "RCB:", SIMBAD "CV?") classifies like any other and sets
`class_uncertain`. These rules were written with the first 36 confirmed events in hand (amendment A9).
Grade: A = confirmed and no candidate-level check flagged (K5 neighbour at the dark brightness, K8 bright neighbour
with K5); C = confirmed with K5 flagged. K7 (scan angle) is not evaluated: it needs epoch astrometry, which ESA's
DataLink did not serve on the day.

Writes work/catalogue.csv and work/catalogue_summary.json.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUNT.parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).parent))
from oddsky import librarian  # noqa: E402

RULES = [
    ("R CrB or DY Per", {"RCB"}, r"^RC", r"\b(RCB|DYPER)"),
    ("cataclysmic variable", {"CV"}, r"^(CV|No|AM|DN|DQ)\*?", r"\b(UG\w*|NL|AM|N[ABCLR]?|VY|ZAND|IBWD|DQ|CV)\b"),
    ("young star", {"YSO"}, r"^(Y\*O|TT|Or|Ae|HH|pMS)", r"\b(INS?\w*|UXOR|TTS|CTTS?|WTTS?|EXOR|FUOR|YSO|INT|IT)\b"),
    ("long-period variable", {"LPV", "L", "M", "SR"}, r"^(Mi|LP|AB|C\*|S\*|OH|sr)", r"\b(M|SR\w*|L\w?|LPV|LB)\b"),
    ("eclipsing binary", {"ECL", "EA", "EB", "EW"}, r"^(EB|El|SB)", r"\b(E|EA|EB|EW|ELL)\b"),
    ("extragalactic", {"AGN", "QSO", "GALAXY", "BLAZAR", "SN"}, r"^(AGN|QSO|G$|Sy|BLL|Bla|SN|GiG|rG)", r"\b(AGN|QSO|BLLAC|SN)\b"),
]


# Classes the critic changed (work/kills.jsonl has its reasons), in this catalogue's words.
RECLASS = {
    4158857793840748032: "young star",
    6111807250404250112: "cataclysmic variable",
    4062270988769495552: "R CrB or DY Per",
    2082534881979041280: "main-sequence dipper, published (Tzanidakis et al. 2025)",
    4510405299420128128: "unexplained (blue and faint like a cataclysmic variable; the catalogued RR Lyrae type cannot be right)",
    5392305812066120960: "cataclysmic variable",
}


summary_extra: dict = {}


def classify(r: pd.Series) -> str:
    gaia, simbad, vsx = str(r.get("vari_class") or ""), str(r.get("simbad_otype") or ""), str(r.get("vsx_type") or "").upper()
    dwarf = pd.notna(r.get("abs_g")) and r.abs_g > 3 and pd.notna(r.get("bp_rp")) and r.bp_rp < 2
    member = {"young star": bool(r.get("in_vari_yso")), "long-period variable": bool(r.get("in_vari_lpv")),
              "eclipsing binary": bool(r.get("in_vari_eb")),
              # Gaia's quasar and galaxy candidate tables are full of blue variable stars: they count only for a source
              # with no significant parallax (abs_g is filled only where parallax / error > 5)
              "extragalactic": ((bool(r.get("in_qso_candidates")) or bool(r.get("in_galaxy_candidates")) or bool(r.get("in_vari_agn")))
                                and pd.isna(r.get("abs_g"))) or pd.notna(r.get("ned_z")) or bool(r.get("milliquas"))}
    for name, gaia_set, simbad_re, vsx_re in RULES:
        if gaia in gaia_set or re.search(simbad_re, simbad) or re.search(vsx_re, vsx) or member.get(name):
            if dwarf and name in ("R CrB or DY Per", "long-period variable"):
                return "unexplained (catalogued as a giant variable, but a dwarf by its parallax)"
            return name
    if simbad not in ("", "*", "nan", "None") or vsx not in ("", "NAN", "NONE"):
        return "other catalogued"
    return "unexplained"


def prior(vet: Path, r) -> dict:
    cache = vet / "prior_art"
    cache.mkdir(exist_ok=True)
    f = cache / f"{r.source_id}.json"
    if f.exists():
        return json.loads(f.read_text())
    try:
        pa = librarian.prior_art(float(r.ra), float(r.dec), radius_arcsec=5.0, topics=["dimming", "transient", "binary"])
    except Exception as err:  # noqa: BLE001  an unavailable library is recorded, never read as "nothing known"
        pa = {"error": f"{type(err).__name__}: {str(err)[:200]}", "complete": False}
    if "error" not in pa:          # a failed lookup is asked again next time
        f.write_text(json.dumps(pa, default=str))
    return pa


def main(vet_dir: str) -> None:
    vet = Path(vet_dir)
    ev = pd.read_csv(vet / "events_outside.csv", low_memory=False)
    summary_extra.clear()
    c = ev[ev.outside.isin(["confirmed", "conflict"])].copy()
    need = c[c.k5.isna()] if "k5" in c else c
    if len(need):          # the neighbour cones for confirmed events that only had positions
        spec = importlib.util.spec_from_file_location("ctx", Path(__file__).parent / "07_gaia_context.py")
        ctx = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ctx)
        tmp_in, tmp_out = vet / "conf_in.csv", vet / "conf_gaia.csv"
        done = pd.read_csv(tmp_out) if tmp_out.exists() else pd.DataFrame(columns=["source_id"])
        todo = need[~need.source_id.isin(done.source_id)]
        if len(todo):
            todo[["source_id", "bright", "depth", "gmag"]].to_csv(tmp_in, index=False)
            sys.argv = [sys.argv[0]]
            ctx.main(str(tmp_in), str(vet / "conf_new.csv"))
            done = pd.concat([done, pd.read_csv(vet / "conf_new.csv")], ignore_index=True)
            done.to_csv(tmp_out, index=False)
        fill = done.set_index("source_id")
        for col in ("k5", "k6", "k8", "n_within_2", "n_within_10", "nearest_sep", "nearest_g", "flux_within_2", "flux_within_5", "n_dr3", "abs_g"):
            c[col] = c[col].where(c[col].notna(), c.source_id.map(fill[col])) if col in c else c.source_id.map(fill[col])
    # the absolute magnitude from the star's bright level, not from Gaia's mean, which a long dark phase drags faint
    c["abs_g"] = np.where(c.parallax / c.parallax_error > 5, c.gmag + 5 * np.log10(c.parallax.clip(lower=1e-3) / 100), np.nan)
    # amendment A10: an event with no quiet stretch before it may be a star that brightened for good (a nova and an
    # FU Ori outburst entered that way). Without at least 3 quiet transits before it, it is not a dark event here.
    summary_extra["open_at_start_removed"] = [str(x) for x in c[c.n_quiet_before < 3].source_id]
    c = c[c.n_quiet_before >= 3].copy()
    c = library(vet, c)
    c["class"] = c.apply(classify, axis=1)
    c["class_uncertain"] = c.vsx_type.fillna("").str.contains(":", regex=False) | c.simbad_otype.fillna("").str.contains("?", regex=False)
    finish(vet, ev, c)


def library(vet: Path, c: pd.DataFrame) -> pd.DataFrame:
    """SIMBAD, VSX, NED and the paper counts for every row (one cached lookup per star)."""
    rows = []
    for r in c.itertuples():
        pa = prior(vet, r)
        hits = pa.get("catalogue_hits") or []
        vsx = next((h for h in hits if h.get("catalogue") == "vsx"), None)
        sim, ned = pa.get("simbad") or {}, pa.get("ned") or {}
        rows.append(dict(source_id=r.source_id, simbad_id=sim.get("main_id"), simbad_otype=sim.get("otype"),
                         simbad_refs=sim.get("n_refs"), vsx_name=(vsx or {}).get("object"), vsx_type=(vsx or {}).get("class"),
                         ned_z=ned.get("z"), milliquas=any(h.get("catalogue") == "milliquas" for h in hits),
                         n_papers=pa.get("n_papers"), n_topical=pa.get("n_topical"), prior_art=pa.get("verdict"),
                         prior_art_complete=bool(pa.get("complete"))))
    return c.merge(pd.DataFrame(rows).drop_duplicates("source_id"), on="source_id", how="left")


def finish(vet: Path, ev: pd.DataFrame, c: pd.DataFrame) -> None:
    # K7, scan angle (amendment A12; scripts/20_k7.py): a confirmed event that fails it is flagged, not removed
    k7 = pd.read_csv(HUNT / "work" / "k7.csv").drop_duplicates("source_id").set_index("source_id").k7 if (HUNT / "work" / "k7.csv").exists() else pd.Series(dtype=str)
    c["k7"] = c.source_id.map(k7).fillna("not evaluated")
    c["grade_final"] = np.select([c.outside == "conflict", (c.k5 == "flag") | (c.k7 == "fail"), c.k7 == "not evaluated"],
                                 ["conflict", "C", "A (K7 not evaluated)"], "A")
    # the critic's log: a kill removes the event from the catalogue (and is listed); a reclassification replaces the class
    c["critic"] = ""
    killed = []
    log = HUNT / "work" / "kills.jsonl"
    if log.exists():
        for line in log.read_text().splitlines():
            k = json.loads(line)
            m = c.source_id == int(k["source_id"])
            if not m.any():
                continue
            if k["verdict"] == "kill":
                killed.append(dict(source_id=k["source_id"], reason=k["reason"]))
                c = c[~m]
            elif k["verdict"] == "survives_reclassify":
                c.loc[m, "class"] = RECLASS.get(int(k["source_id"]), c.loc[m, "class"].iloc[0])
                c.loc[m, "critic"] = "survived; class changed by the critic: " + (k.get("suggested_class") or "")
            else:
                c.loc[m, "critic"] = "survived"
    # Oddsky's own earlier case: its class comes from the case file, not from Gaia's classifier (which says ECL, with
    # no orbital solution). The critics did not review it here.
    m = c.source_id == 6733428488637673984
    c.loc[m, "class"] = "unexplained (OS-0014: a G dwarf occulted for about 95 days; its own case file)"
    c.loc[m, "critic"] = "not reviewed in this hunt; see cases/OS-0014"
    c["designation"] = "Gaia DR4 " + c.source_id.astype(str)
    c["duration_min_d"] = c.t_last_down - c.t_first_down
    c["duration_max_d"] = c.t_quiet_after - c.t_quiet_before
    c["in_dr3_window"] = c.mjd_first < 57902
    c["recorded_by"] = c.apply(lambda r: "; ".join(x for x in (
        f"Gaia DR4 class {r.vari_class}" if pd.notna(r.vari_class) else "", f"Gaia alert {r.alert}" if pd.notna(r.alert) else "",
        f"VSX {r.vsx_name} ({r.vsx_type})" if pd.notna(r.vsx_name) else "",
        f"SIMBAD {r.simbad_id} ({r.simbad_otype})" if pd.notna(r.simbad_otype) and r.simbad_otype != "*" else "") if x), axis=1)
    keep = ["designation", "source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "abs_g", "parallax", "class", "grade_final", "grade",
            "tier", "closed", "depth", "depth_median", "mjd_first", "mjd_last", "duration_min_d", "duration_max_d", "n_deep",
            "n_event_visits", "n_absent", "n_deep_outside", "shuffle_p", "variable_baseline", "confirmed_by", "confirmed_how", "class_uncertain", "ztf_n_faint",
            "ztf_n_missing", "ztf_deepest", "atlas_n_faint", "atlas_bracket_run", "phot_variable_flag", "vari_class", "alert",
            "simbad_id", "simbad_otype", "simbad_refs", "vsx_name", "vsx_type", "n_papers", "n_topical", "prior_art",
            "prior_art_complete", "recorded_by", "critic", "k5", "k6", "k7", "k8", "n_within_2", "nearest_sep", "nearest_g", "in_dr3_window", "region"]
    cat = c[[k for k in keep if k in c]].sort_values(["class", "gmag"])
    cat.to_csv(HUNT / "work" / "catalogue.csv", index=False, float_format="%.6g")
    summary = dict(events=int(len(cat)), stars=int(cat.source_id.nunique()),
                   by_class={k: int(v) for k, v in cat["class"].value_counts().items()},
                   by_grade={k: int(v) for k, v in cat.grade_final.value_counts().items()},
                   by_search_grade={k: int(v) for k, v in cat.grade.value_counts().items()},
                   confirmed_by={k: int(v) for k, v in cat.confirmed_by.value_counts().items()},
                   confirmed_how={k: int(v) for k, v in cat.confirmed_how.value_counts().items()},
                   closed=int(cat.closed.sum()), open=int((~cat.closed).sum()),
                   after_dr3_window=int((~cat.in_dr3_window).sum()),
                   no_record_anywhere=int((cat.recorded_by == "").sum()),
                   gaia_non_variable=int((cat.phot_variable_flag != "VARIABLE").sum()),
                   gaia_no_class=int(cat.vari_class.isna().sum()),
                   critic=dict(reviewed=int((cat.critic != "").sum()), not_reviewed=int((cat.critic == "").sum()),
                               killed_after_confirmation=len(killed)),
                   unexplained=[str(s) for s in cat[cat["class"].str.contains("unexplained")].source_id])
    pd.DataFrame(killed, columns=["source_id", "reason"]).to_csv(HUNT / "work" / "killed.csv", index=False)
    # significant in Gaia alone (grade G) and not judged by any outside survey: listed, not in the catalogue
    # amendment A10: a grade G event on a star with a neighbour of at least half its flux within 5 arcsec is not
    # accepted on Gaia's evidence: none of the 18 such events was confirmed outside, and ATLAS saw the blended light
    # steady in all 5 it measured. They are counted and left out of the list.
    pair = ev.flux_within_5.fillna(0) >= 0.5
    g = ev[ev.grade == "G"]
    summary["grade_g_close_pairs"] = dict(n=int((pair & (ev.grade == "G")).sum()),
                                          confirmed=int(((g.outside == "confirmed") & pair[g.index]).sum()))
    summary["grade_g_not_pairs"] = {k: int(v) for k, v in g[~pair[g.index]].outside.value_counts().items()}
    b = ev[(ev.grade == "G") & (ev.outside == "untested") & ~pair & (ev.n_quiet_before >= 3)].copy()
    # K7 (amendment A12): with no second survey, an event that fails the scan-angle check is an artifact (section 4)
    b["k7"] = b.source_id.map(k7).fillna("not evaluated")
    summary_extra["gaia_only_k7_fail_removed"] = [str(x) for x in b[b.k7 == "fail"].source_id]
    b = b[b.k7 != "fail"]
    b["abs_g"] = np.where(b.parallax / b.parallax_error > 5, b.gmag + 5 * np.log10(b.parallax.clip(lower=1e-3) / 100), np.nan)
    b = library(vet, b)
    b["class"] = b.apply(classify, axis=1)
    b["designation"] = "Gaia DR4 " + b.source_id.astype(str)
    b["duration_min_d"], b["duration_max_d"] = b.t_last_down - b.t_first_down, b.t_quiet_after - b.t_quiet_before
    bcols = ["designation", "source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "abs_g", "class", "simbad_id", "simbad_otype", "vsx_name",
             "vsx_type", "tier", "closed", "depth", "mjd_first",
             "mjd_last", "duration_min_d", "duration_max_d", "n_deep", "n_event_visits", "variable_baseline", "phot_variable_flag",
             "vari_class", "alert", "in_vari_lpv", "in_vari_yso", "in_vari_eb", "ztf_verdict", "atlas_verdict", "k5", "k6", "k7", "k8"]
    b[[k for k in bcols if k in b]].sort_values("gmag").to_csv(HUNT / "work" / "gaia_only_untested.csv", index=False, float_format="%.6g")
    summary.update(summary_extra)
    summary["gaia_only_untested"] = int(len(b))
    summary["gaia_only_untested_by_class"] = {k: int(v) for k, v in b["class"].value_counts().items()}
    summary["grade_g_outside"] = {k: int(v) for k, v in ev[ev.grade == "G"].outside.value_counts().items()}
    (HUNT / "work" / "catalogue_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (HUNT / "work" / "catalogue_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
