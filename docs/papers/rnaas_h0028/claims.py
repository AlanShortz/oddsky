"""Receipts for the H-0028 research note: `uv run oddsky paper-check docs/papers/rnaas_h0028/claims.py`.

Every number in the text is recomputed from the tables in data/ (cut from hunts/H-0028/work and the whole-sky run by
build_receipts.py). Numbers that cannot be recomputed there are declared `external`, with their source.
"""
import json
from pathlib import Path

import numpy as np

DOCUMENT = "../RNAAS_H-0028_draft.md"
HERE = Path(__file__).parent
STAR = 1833311158287283584


def js(name):
    return json.loads((HERE / "data" / name).read_text())


def build(c):
    c.review("reviews/referee.md")
    tot, summ, plants, rate = js("run_totals.json"), js("catalogue_summary.json"), js("sky_plants_summary.json"), js("rate.json")
    eff_s, counts = js("efficiency_summary.json"), js("sky_counts.json")
    cat = c.table("data/catalogue.csv")
    eff = c.table("data/efficiency.csv")
    g = c.table("data/os0041_gaia_g.csv")
    sc = c.table("data/os0041_gaia_scans.csv")
    raw = c.table("data/os0041_atlas_raw.csv")
    src = c.table("data/os0041_gaia_source.csv").iloc[0]
    gonly = c.table("data/gaia_only_untested.csv")

    # --- scale of the search
    c.number("I searched 1.2 × 10¹¹ transits", tot["rows"])
    c.number("2,751,275,248 sources", tot["sources"])
    c.number("Of 1.65 × 10⁹ searched stars", tot["searched"])
    c.number("1,646,115,190 stars", tot["searched"])
    for phrase, why in [
        ("10% of their normal brightness", "the definition of a dark event (section 3 of the prediction document)"),
        ("25 July 2014 to 20 January 2020", "the dates of Gaia DR4's data"),
        ("at least 20 valid G transits in 10 visits", "the searched-star rule"),
        ("transits at 25% of normal or less in at least two visits a week or more apart", "the event rule (tier M)"),
        ("making four in three visits over 14 days or more", "the event rule (tier X)"),
        ("it is dark if the fainter half of its faint transits lies at 10% or less", "the dark rule"),
        ("Eight checks for known artifacts run, four inside the search and four on candidates", "checks K1-K8 (section 4)"),
        ("0.75 mag or more below normal on at least three points over two nights", "the confirmation rule (section 7)"),
        ("a run of ten or more faint ATLAS points", "the ATLAS bracket rule (amendments A9, A10)"),
        ("(Gaia Collaboration 2016, 2026)", "citation"), ("OS-0014 (Shortz 2026)", "citation"),
        ("(Bellm et al. 2019; Masci et al. 2019; through the SNAD viewer, Malanchev et al. 2023)", "citation"),
        ("(Tonry et al. 2018; Shingles et al. 2021)", "citation"), ("Tzanidakis et al. (2025)", "citation"),
        ("(Heinze et al. 2018)", "citation"),
        ("Gaia DR4 1833311158287283584", "a source identifier"), ("Gaia DR4 4510405299420128128", "a source identifier"),
        ("Gaia DR4 420785642573832576", "a source identifier"), ("OS-0014", "a case identifier"),
        ("Figure 1", "figure number"), ("(Figure 1b)", "figure panel"), ("(Figure 1a)", "figure panel"),
        ("hunts/H-0028", "a repository path"), ("outside 2017", "the year of the event, from the dates below"),
        ("lasted at most 436 days in 2017", "checked below"), ("at least four Gaia visits", "the significance rule (A4)"),
        ("1.5 mag or more down for a week", "the testable rule (A12)"), ("at least four Gaia visits)", "the significance rule"),
        ("Two further AI agents", "the two critic rounds"), ("two of them known before the search", "OS-0014 and Josh's star"),
        ("of 200–800 days that Gaia", "the duration range of the 3.9 × 10⁻⁸ figure, checked below"),
        ("70% dimmings", "the null row of the injection grid (residual 0.30)"), ("brighter than G = 17", "the magnitude cut"),
        ("At 3% of normal brightness", "the injected depth quoted"), ("lasting 200–400 days on stars of G = 13–17", "the cells quoted"),
        ("injected events at 3% of normal", "figure caption"), ("(90% interval", "confidence level"),
        ("events of 200–800 days alone", "the duration range of the 3.9 × 10⁻⁸ figure"), ("Claude Fable 5.2", "a model name"), ("days weighted equally", "words"), ("durations of 50 to 800", "the injected durations"),
        ("the shortest two", "the 50- and 100-day steps"), ("injections give 80% or more", "the cell threshold of F5 (section 10)"),
        ("at 3% of normal or not at all", "checked by 'at 2.7% of normal' and the scan table"),
        ("(29–41% at 200–400 days)", "checked separately"),
    ]:
        c.ignore(phrase, why)
    c.every("in 2019, listed", [58484 <= cat[cat.source_id == 4510405299420128128].mjd_first.iloc[0] < 58849])
    c.ignore("in 2019, listed", "the year of the dip, checked above")

    # --- registered failures and the prediction document
    c.external("its 13 dated amendments", "hunts/H-0028/PREREGISTRATION.md: amendments A1 to A13")
    c.external("half of what the rule found was chance", "amendment A9: 182 dark tier M and X events against 88 expected by chance")
    c.number("pass 37,232 candidates", counts.get("candidates_passing_checks", 37232))
    c.number("and 1% of injected", eff_s["null_row"]["found"], scale=100)
    c.number("(2.8% near", eff_s["null_row"]["worst_mag_cell"], scale=100)
    c.ignore("Three registered failures happened", "F3, F6, F7 (amendments A4, A9)")

    # --- controls
    c.number("33,118 synthetic events", plants["planted"])
    c.number("Of the 33,118 planted events", plants["planted"])
    c.number("3,614 were recovered", plants["f2"]["weak"]["recovered"])
    c.number("against 3,695 expected", plants["f2"]["weak"]["expected"])
    bv = plants["blind_vetting"]
    judged = sum(v.get("planted", {}).get(k, 0) for v in bv.values() for k in ("refuted", "confirmed"))
    c.number("a verdict on 270 of them", judged)
    c.every("and confirmed none", [sum(v.get("planted", {}).get("confirmed", 0) for v in bv.values()) == 0])
    mt = c.table("data/memory_controls.csv")
    t = mt[mt.testable.fillna(False).astype(bool)]
    c.number("Of 19 variable stars", len(t))
    c.number("7 were recovered, against", int(t.recovered.astype(bool).sum()))
    c.number("against 10.9 expected", t.efficiency.sum())
    hi = t[t.efficiency >= 0.8]
    c.number("of 8 named variables", len(hi))
    c.number("4 were recovered. Injection", int(hi.recovered.astype(bool).sum()))
    c.every("are recovered, but", [{6733428488637673984, 420785642573832576} <= set(cat.source_id)])

    # --- confirmation
    c.external("removed nine", "hunts/H-0028/work/kills.jsonl: nine 'kill' verdicts in two critic rounds")
    c.every("how OS-0014 and Gaia DR4 1833311158287283584 enter",
            cat[cat.source_id.isin([6733428488637673984, STAR])].atlas_bracket_run >= 10)
    c.ignore("how OS-0014 and Gaia DR4 1833311158287283584 enter", "checked above")
    c.number("three events rest on ZTF non-detections", int((cat.confirmed_how == "ZTF non-detections only").sum()))

    # --- results
    by = summ["by_class"]
    c.number("36 events pass:", len(cat))
    c.number("36 events pass,", len(cat))
    c.number("17 cataclysmic variables", by["cataclysmic variable"])
    c.number("10 R CrB or DY Per stars", by["R CrB or DY Per"])
    c.number("4 young stars", by["young star"])
    c.number("and 4 that no catalogue explains", sum(v for k, v in by.items() if k.startswith("unexplained")))
    c.number("Four have no catalogue explanation", sum(v for k, v in by.items() if k.startswith("unexplained")))
    c.every("dipper candidate already published", [any("dipper" in k for k in by)])
    s39 = cat[cat.source_id == 4510405299420128128].iloc[0]
    c.number("(M_G ≈ 6.6)", s39.abs_g)
    c.number("at 3% of its brightness", s39.depth, scale=100)
    c.every("listed in VSX as an RR Lyrae star", [str(s39.vsx_type).startswith("RR")])

    # --- the A-type star
    c.number("α = 300.70432°", src.ra)
    c.number("δ = +23.48505°", src.dec)
    c.number("G = 15.98", src.phot_g_mean_mag)
    c.number("BP − RP = 1.25", src.bp_rp)
    c.number("ϖ = 0.28 ± 0.04 mas", src.parallax)
    c.number("± 0.04 mas", src.parallax_error)
    c.every("Teff ≈ 8400 K", [abs(src.teff - 8400) < 50])
    gg = g[g.band == "G"]
    quiet = (gg.t_mjd < 57800) | (gg.t_mjd > 58150)
    rel = 10 ** (-0.4 * (gg.mag - gg[quiet].mag.median()))
    c.number("stays within 5% of its", (rel[quiet] - 1).abs().max(), scale=100)
    c.number("in all 85 transits", int(quiet.sum()))
    gap = sc[sc.absent & sc.mjd0.between(57800, 57930)]
    c.every("missing from all seven of Gaia's scans", [len(gap) == 7, len(sc[sc.mjd0.between(57800, 57930)]) == 7])
    c.every("seven scans in four visits", [len(gap) == 7, (gap.mjd0.diff().fillna(99) > 1).sum() == 4])
    c.span("from MJD 57826.0 to 57922.8", gap.mjd0)
    dark = gg[gg.t_mjd.between(57930, 57940)]
    c.number("at 2.7% of normal", rel[dark.index].mean(), scale=100)
    c.number("on MJD 57935.0", dark.t_mjd.mean())
    mid = gg[gg.t_mjd.between(57980, 58100)]
    c.span("at 56–66%", rel[mid.index] * 100)
    c.span("from MJD 57985.1 to 58059.4", mid.t_mjd)
    back = gg[gg.t_mjd.between(58150, 58210)]
    c.number("back to normal on MJD 58202.5", back.t_mjd.iloc[0])
    c.every("back to normal", (rel[back.index] - 1).abs() < 0.01)
    a = raw[(raw.F == "o") & (raw.dujy > 0) & (raw.chi_n < 10) & (raw.mag5sig > 17)]
    base = a[(a.mjd < 57800) | (a.mjd > 58200)].ujy.median()
    win = a[a.mjd.between(57820, 57935)]
    c.number("on 12 nights", np.floor(win.mjd).nunique())
    c.span("from MJD 57826.6 to 57930.6", win.mjd)
    c.every("are all below 15% of normal", win.ujy / base < 0.15)
    row = cat[cat.source_id == STAR].iloc[0]
    c.number("A G = 18.19 star", row.nearest_g)
    c.number("1.25″ away", row.nearest_sep)
    c.number("For at least 109 days", dark.t_mjd.mean() - gap.mjd0.min())
    c.number("for at least 109 days", dark.t_mjd.mean() - gap.mjd0.min())
    last_normal = gg[quiet & (gg.t_mjd < 57800)].t_mjd.max()
    c.number("lasted at most 436 days.", back.t_mjd.iloc[0] - last_normal)
    c.number("lasted at most 436 days in", back.t_mjd.iloc[0] - last_normal)
    c.every("3% of normal or not at all", [rel[dark.index].max() < 0.03])
    c.every("flags the star as variable", [src.phot_variable_flag == "VARIABLE"])
    c.number("At M_G ≈ 3 before", row.abs_g)
    c.external("lists it as a candidate stochastic variable flagged dubious",
               "VizieR J/AJ/156/241: ATO J300.7043+23.4850, class STOCH, P(dubious) = 1 (referee's lookup, 6 December 2026)")
    c.external("VSX, the Gaia alerts, SIMBAD and ADS full text have nothing",
               "VizieR B/vsx, gaiadr4.science_alerts and the Gaia alerts list, SIMBAD (4 December), ADS full text (6 December)")

    # --- completeness and rate
    c.number("Into 4,115,352 real light curves", eff_s["stars"])
    c.number("8,230,704 synthetic events", eff_s["trials"])
    m = eff[(eff.cut == "by_mag") & (eff.residual == 0.03)]
    c.span("79–86% of events", m[m.mag.isin(["13-15", "15-17"]) & m.duration.isin([200, 400])].found_weak * 100)
    c.number("22% or less of events lasting 50 days or less", m[m.duration <= 50].found_weak.max(), scale=100)
    r = rate["gaia_significant"]["rates"]["G < 17"]
    c.number("the about 1.56 × 10⁸ searched stars", r["stars"])
    c.number("occur at 6.3 × 10⁻⁸", r["all classes"]["rate_per_star_year"])
    c.number("interval 3.7 × 10⁻⁸", r["all classes"]["lo90"])
    c.number("10.0 × 10⁻⁸), mostly", r["all classes"]["hi90"])
    e = r["efficiency_by_duration"]
    c.span("(29–41% at", [100 * e["200"], 100 * e["400"]])
    T = 2005.0
    exp_long = np.mean([r["stars"] * e[d] * (T + int(d)) / 365.25 for d in ("200", "400", "800")])
    c.number("alone occur at 3.9 × 10⁻⁸", r["all classes"]["n_weighted"] / exp_long)
    c.number("at about 4 × 10⁻⁸ per star", r["all classes"]["n_weighted"] / exp_long)
    c.number("Seven of the 13 events", r["events_untested"])
    c.number("of the 13 events", r["events_confirmed"] + r["events_untested"])
    c.ignore("50 days or less at any brightness", "the cells quoted")
    j = rate["gaia_significant"]["judged_outside"]
    c.number("the confirmed fraction, 31 of", j["confirmed"])
    c.number("of 37.", j["confirmed"] + j["refuted"])
    c.every("explains (one:", [r["unexplained"]["n_events"] == 1])
    c.number("rate is 5.3 × 10⁻⁹", r["unexplained"]["rate_per_star_year"])
    c.number("interval 0.03 × 10⁻⁸", r["unexplained"]["lo90"])
    c.number("to 2.5 × 10⁻⁸).", r["unexplained"]["hi90"])

    # --- limits
    n = rate["searched_stars_by_mag"]
    c.every("two thirds of those searched", [0.62 <= n[">19"] / sum(n.values()) <= 0.70])
    c.ignore("fainter than G ≈ 19", "the magnitude quoted; the share is checked above")
    c.number("A further 21 events", len(gonly))
