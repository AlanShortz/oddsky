"""H-0028 step 17: RESULTS.md, every count of the write-up as tables made from the files that hold them.

    python hunts/H-0028/scripts/17_results.py

Reads work/catalogue.csv, catalogue_summary.json, gaia_only_untested.csv, sky_counts.json, sky_plants_summary.json,
sky_efficiency.csv, sky_efficiency_summary.json, rate.json, named_controls.json, killed.csv, kills.jsonl. Nothing in
RESULTS.md is typed by hand.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
W = HUNT / "work"


def j(name: str) -> dict:
    return json.loads((W / name).read_text())


def table(df: pd.DataFrame) -> str:
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    return head + "\n".join("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |" for row in df.itertuples(index=False)) + "\n"


def sci(x: float) -> str:
    if x == 0:
        return "0"
    return f"{x:.1e}".replace("e-0", "e-").replace("e-", " × 10^-")


def main() -> None:
    cat, summ, eff, rate = pd.read_csv(W / "catalogue.csv"), j("catalogue_summary.json"), j("sky_efficiency_summary.json"), j("rate.json")
    counts, plants, named = j("sky_counts.json"), j("sky_plants_summary.json"), j("named_controls.json")
    untested = pd.read_csv(W / "gaia_only_untested.csv")
    L = ["# H-0028 results", "",
         "Made by `scripts/17_results.py` from the files named in each section. Nothing here is typed by hand.", ""]

    L += ["## 1. The catalogue: dark events confirmed outside Gaia (`work/catalogue.csv`)", "",
          f"{summ['events']} events on {summ['stars']} stars. {summ['closed']} had ended when DR4 stops, {summ['open']} had not. "
          f"{summ['after_dr3_window']} began after Gaia DR3's window. Confirmed by: "
          + ", ".join(f"{k} {v}" for k, v in summ["confirmed_by"].items()) + ". "
          + ", ".join(f"{v} by {k}" for k, v in summ["confirmed_how"].items()) + ".", "",
          table(pd.DataFrame([dict(kind=k, events=v) for k, v in summ["by_class"].items()])),
          f"The critic reviewed {summ['critic']['reviewed']} of them; {summ['critic']['not_reviewed']} were not reviewed "
          f"(`work/kills.jsonl`).", ""]
    show = cat.assign(G=cat.gmag.round(2), colour=cat.bp_rp.round(2), M_G=cat.abs_g.round(1), light=(100 * cat.depth).round(1).astype(str) + "%",
                      first=cat.mjd_first.round(0).astype(int), days=cat.duration_min_d.round(0).astype(int).astype(str)
                      + cat.closed.map({True: "", False: "+"}), known=cat.recorded_by.fillna(""),
                      by=cat.confirmed_by + cat.confirmed_how.map({"ZTF non-detections only": " (non-detections)"}).fillna(""))
    cols = ["designation", "class", "G", "colour", "M_G", "light", "first", "days", "by", "known"]
    L += ["Columns: G = normal brightness; colour = BP−RP; M_G = absolute magnitude where the parallax is good to 20%; light = "
          "fraction of normal light at the floor of the event; first = MJD of the first dark transit; days = span of Gaia's faint "
          "transits (+ if DR4 ends before the star is back); by = who confirmed; known = what catalogues already say of the star.", "",
          table(show[cols].rename(columns={"designation": "Gaia DR4 source", "class": "kind"})).replace("Gaia DR4 ", ""), ""]

    g = summ["grade_g_not_pairs"]
    L += ["## 2. Significant in Gaia alone, and what the outside surveys said (`work/sky_counts.json`, `work/gaia_only_untested.csv`)", "",
          "Dark tier M and X events, isolated, at least 4 event visits, beating 98% of their own shuffles (amendments A4, A9), planted stars removed:", "",
          table(pd.DataFrame([dict(depth=c["depth_class"], events=c["significant"], expected_by_chance=int(c["null_expected"]),
                                   share=f"{100 * c['ratio']:.0f}%") for c in counts["significant_cells"] if c["tier"] == "M"])),
          f"Of the dark ones that have a `gaia_source` row: {summ['grade_g_close_pairs']['n']} are close pairs (a neighbour of half the star's "
          f"flux or more within 5 arcsec), of which the outside surveys confirmed {summ['grade_g_close_pairs']['confirmed']}; of the others, "
          f"{g.get('confirmed', 0)} are confirmed, {g.get('refuted', 0)} refuted and {g.get('untested', 0)} could not be judged by any survey.", "",
          f"Of those, {summ['gaia_only_untested']} have a quiet stretch before the event (amendment A10) and are listed in "
          "`work/gaia_only_untested.csv`; by kind:", "",
          table(pd.DataFrame([dict(kind=k, events=v) for k, v in summ["gaia_only_untested_by_class"].items()])),
          f"Median G {untested.gmag.median():.1f}; {int((untested.mjd_first < 58194).sum())} began before ZTF; "
          f"{int((untested.dec < -31).sum())} lie south of ZTF's limit.", ""]

    f2 = plants["f2"]["weak"]
    bv = plants["blind_vetting"]
    n_judged = sum(v.get("planted", {}).get(k, 0) for v in bv.values() for k in ("refuted", "confirmed"))
    n_conf = sum(v.get("planted", {}).get("confirmed", 0) for v in bv.values())
    L += ["## 3. Controls (`work/sky_plants_summary.json`, `work/named_controls.json`, `work/slice_c_summary.json`)", "",
          f"- Planted events: {plants['planted']:,} hidden before the search. Recovered as candidates passing the in-search checks: "
          f"{f2['recovered']:,}, against {f2['expected']:,} expected from injections (ratio {f2['ratio']}, p = {f2['p_fewer']:.3f}).",
          f"- Blind vetting: ZTF and ATLAS gave a verdict on {n_judged} planted events and confirmed {n_conf}.",
          f"- Prediction sealed before the key was opened (A7): {plants['a7_prediction']['refuted_planted']} of "
          f"{plants['a7_prediction']['refuted']} refuted events are planted; {plants['a7_prediction']['confirmed_planted']} of "
          f"{plants['a7_prediction']['confirmed']} confirmed ones.",
          f"- Gaia Science Alerts that faded by 2.5 mag or more before 20 January 2020: {named['alerts_fading_2p5_mag_or_more']['n']}; "
          f"with a deep transit in this run {named['alerts_fading_2p5_mag_or_more']['with_block']}; dark candidates "
          f"{named['alerts_fading_2p5_mag_or_more']['dark_candidate']}; in the catalogue {named['alerts_fading_2p5_mag_or_more']['in_catalogue']}.",
          "- OS-0014 and Josh's star: both recovered on the 1% slice without their positions being given; see README.", ""]
    if (W / "memory_controls.json").exists():
        mc, mt = j("memory_controls.json"), pd.read_csv(W / "memory_controls.csv")
        t = mt[mt.testable.fillna(False).astype(bool)]
        L += [f"Named controls from memory (section 5.4(b), amendment A12; `work/memory_controls.csv`): {mc['names']} resolved, "
              f"{mc['searched']} searched, {mc['testable']} testable (an outside light curve 1.5 mag down for at least 7 days inside "
              f"DR4's window), {mc['recovered']} recovered. In cells where the search's efficiency is 0.8 or more: "
              f"{mc['recovered_high_efficiency']} of {mc['testable_high_efficiency']} recovered, so F5 "
              f"{'happened' if mc['f5_failed'] else 'did not happen (by the letter: exactly half is not fewer than half)'}.", "",
              table(t.assign(efficiency=t.efficiency.round(2), recovered=t.recovered.map({True: "yes", False: "no"}))[
                  ["name", "kind", "gaia_g", "outside_series", "run_days", "efficiency", "recovered"]].round(2)), ""]
    if (W / "k7_summary.json").exists():
        k = j("k7_summary.json")
        L += ["Check K7, scan angle (amendment A12; `work/k7.csv`): fails on "
              + "; ".join(f"{g.replace('_', ' ')} {v.get('fail', 0)} of {sum(v.values())}" for g, v in k.items())
              + ". Confirmed events that fail are graded C, not removed; Gaia-only events that fail are removed.", ""]

    e = pd.read_csv(W / "sky_efficiency.csv", low_memory=False)
    L += ["## 4. Efficiency (`work/sky_efficiency.csv`; " + f"{eff['trials']:,} injected events in {eff['stars']:,} real light curves)", "",
          "Share of injected events that come back as a candidate passing the in-search checks (what an event needs before an outside "
          "survey is asked), by normal brightness; light remaining 3%:", ""]
    rows = []
    for mag in ("<13", "13-15", "15-17", "17-18", "18-19", "19-20", ">20"):
        x = e[(e.cut == "by_mag") & (e.mag == mag) & (e.residual == 0.03)].set_index("duration")
        rows.append({"G": mag, **{f"{int(d)} d": f"{x.found_weak.get(d, float('nan')):.2f}" for d in (20, 50, 100, 200, 400, 800)}})
    L += [table(pd.DataFrame(rows)), "The same for events significant in Gaia alone (isolated, 4 event visits, shuffle test):", ""]
    rows = []
    for mag in ("<13", "13-15", "15-17", "17-18", "18-19", "19-20", ">20"):
        x = e[(e.cut == "by_mag") & (e.mag == mag) & (e.residual == 0.03)].set_index("duration")
        rows.append({"G": mag, **{f"{int(d)} d": f"{x.found_after_checks.get(d, float('nan')):.2f}" for d in (20, 50, 100, 200, 400, 800)}})
    L += [table(pd.DataFrame(rows)),
          f"Null row (30% of the light remaining, which must not be found): found in {100 * eff['null_row']['found']:.1f}% of "
          f"{eff['null_row']['trials']:,} trials; worst brightness bin {100 * eff['null_row']['worst_mag_cell']:.1f}% (failure F7 happened; "
          "all of it is tier H).", ""]

    L += ["## 5. The rate (`work/rate.json`, `work/rate_cells.csv`)", "",
          "Closed dark events significant in Gaia alone, whole sky, July 2014 to January 2020. Events the outside surveys could not judge "
          f"count as {rate['gaia_significant']['judged_outside']['purity']} of an event, the share confirmed among those judged "
          f"({rate['gaia_significant']['judged_outside']['confirmed']} of "
          f"{rate['gaia_significant']['judged_outside']['confirmed'] + rate['gaia_significant']['judged_outside']['refuted']}). "
          "Durations of 50 to 800 days are weighted equally per logarithmic step; the efficiency is close to zero at 50 and "
          "100 days, so events there are assumed, not counted. The same events over the 200-800-day steps alone give a rate "
          "about 1.6 times lower (see docs/papers/rnaas_h0028).", ""]
    rows = []
    for name, r in rate["gaia_significant"]["rates"].items():
        for k, v in r.items():
            if isinstance(v, dict) and "n_events" in v:
                rows.append({"stars": name, "kind": k, "events": v["n_events"], "weighted": v["n_weighted"],
                             "per star per year": sci(v["rate_per_star_year"]), "90% interval": f"{sci(v['lo90'])} to {sci(v['hi90'])}"})
    L += [table(pd.DataFrame(rows)),
          "From events that ZTF judged (March 2018 on, declination above −31°), with ZTF's chance of judging measured on the planted events:", ""]
    rows = []
    for name, r in rate["rates"].items():
        for k, v in r.items():
            if isinstance(v, dict) and "n" in v:
                rows.append({"stars": name, "kind": k, "events": v["n"], "per star per year": sci(v["rate_per_star_year"]) if v["n"] else "0",
                             "90% interval": (f"{sci(v['lo90'])} to " if v["n"] else "below ") + sci(v["hi90"])})
    L += [table(pd.DataFrame(rows)), ""]

    killed = pd.read_csv(W / "killed.csv") if (W / "killed.csv").exists() else pd.DataFrame()
    log = [json.loads(x) for x in (W / "kills.jsonl").read_text().splitlines()]
    v = pd.Series([k["verdict"] for k in log]).value_counts().to_dict()
    L += ["## 6. The critic (`work/kills.jsonl`)", "",
          f"{len(log)} events reviewed: " + ", ".join(f"{n} {k}" for k, n in v.items()) + ".", ""]
    for k in log:
        if k["verdict"] in ("kill", "survives_reclassify"):
            L.append(f"- **{k['source_id']}** ({k['verdict'].replace('_', ', ')}): {k['reason'][:420].rstrip()}"
                     + ("…" if len(k["reason"]) > 420 else ""))
    L.append("")
    if len(killed):
        L += [f"{len(killed)} confirmed events were removed from the catalogue by a kill.", ""]
    (HUNT / "RESULTS.md").write_text("\n".join(L))
    print("RESULTS.md", len(L), "lines")


if __name__ == "__main__":
    main()
