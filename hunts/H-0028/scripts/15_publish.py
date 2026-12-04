"""H-0028 step 15: the public copy of the catalogue, for the observatory's `dark_events` tool and for oddsky.ai.

    python hunts/H-0028/scripts/15_publish.py

Reads work/catalogue.csv, work/catalogue_summary.json, work/sky_efficiency_summary.json, work/rate.json and
work/sky_plants_summary.json. Writes src/oddsky/catalogues/h0028_dark_events.csv (one row per event) and
h0028_dark_events.json (counts, limits and the caveats every user of the list should read).
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
OUT = HUNT.parents[1] / "src" / "oddsky" / "catalogues"
COLS = ["designation", "source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "abs_g", "class", "closed", "depth", "mjd_first",
        "mjd_last", "duration_min_d", "duration_max_d", "n_deep", "n_event_visits", "tier", "confirmed_by", "recorded_by",
        "phot_variable_flag", "vari_class", "alert", "simbad_id", "simbad_otype", "vsx_name", "vsx_type", "critic", "credit"]
CREDIT = {420785642573832576: "Found by Josh (x.com/joshuawolk), 2 December 2026, before this search; recovered here without being told where it was."}


def main() -> None:
    cat = pd.read_csv(HUNT / "work" / "catalogue.csv")
    if "critic" not in cat:
        cat["critic"] = ""
    cat["credit"] = cat.source_id.map(CREDIT).fillna("")
    for c in ("ra", "dec", "l", "b"):
        cat[c] = cat[c].round(6)
    for c in ("gmag", "bp_rp", "abs_g", "mjd_first", "mjd_last", "duration_min_d", "duration_max_d"):
        cat[c] = cat[c].round(3)
    cat["depth"] = cat.depth.round(4)
    OUT.mkdir(exist_ok=True)
    cat[[c for c in COLS if c in cat]].to_csv(OUT / "h0028_dark_events.csv", index=False)
    summ = json.loads((HUNT / "work" / "catalogue_summary.json").read_text())
    eff = json.loads((HUNT / "work" / "sky_efficiency_summary.json").read_text())
    rate = json.loads((HUNT / "work" / "rate.json").read_text())
    plants = json.loads((HUNT / "work" / "sky_plants_summary.json").read_text())
    bright = rate["rates"]["G < 17"]
    meta = {
        "what": "Stars that fell to 10% of their normal light or less in Gaia DR4 epoch photometry (25 July 2014 to 20 January "
                "2020) and that ZTF or ATLAS also recorded as dark. Hunt H-0028 of Oddsky; Alan Shortz is responsible; the "
                "analysis was done by an AI agent (Claude) under his direction. Not reviewed by a professional astronomer.",
        "searched": "All 33,470 bulk files: 121,844,977,911 transits of 2,751,275,248 sources; 1,646,115,190 searched stars.",
        "by_class": summ["by_class"],
        "open_events": summ["open"], "closed_events": summ["closed"],
        "caveats": [
            "This is not a complete list. An event is here only if ZTF (from March 2018, declination above -31 degrees) or "
            "ATLAS (from mid-2015; asked about a subset) could confirm it. Most events before 2018 and most southern events "
            "could not be tested and are not listed.",
            "Gaia alone is not enough: after the blind planted events were removed, chance alignments explain about half of "
            "the events that look significant in Gaia's data alone, so no event is listed on Gaia's evidence only.",
            f"The search rarely finds an event shorter than about 100 days, and almost never one on a star fainter than "
            f"G = 19. For an event at 3% of normal light lasting 100 days, the share that comes back as a candidate (before "
            f"any outside survey is asked) is {eff['reference_event']['weak_by_mag']['15-17']:.2f} at G 15-17, "
            f"{eff['reference_event']['weak_by_mag']['17-18']:.2f} at G 17-18 and {eff['reference_event']['weak_by_mag']['18-19']:.2f} "
            "at G 18-19 (hunts/H-0028/RESULTS.md, section 4).",
            "Durations are spans of Gaia's faint transits and understate long low states; some stars repeat and are listed once.",
            "Classes come from Gaia DR4's own tables, SIMBAD and VSX, by fixed rules; 'unexplained' means no catalogue has a "
            "class for the star, not that the event is exotic.",
            "The strongest wording these data allow for any star is 'apparently unreported', with the catalogues searched named.",
        ],
        "blind_controls": f"{plants['planted']:,} synthetic events were hidden in the data before the search; "
                          f"{plants['recovered']['weak']:,} were recovered as candidates. By the registered verdicts ZTF and ATLAS "
                          "confirmed none of the 270 they judged; a looser ATLAS test passed one and was tightened.",
        "critics": "Two critic agents reviewed every event in the list (57 reviews, 9 kills, 6 reclassifications); the `critic` "
                   "column says what happened to each.",
        "rate": {"sample": rate["selection"], "bright_stars_G_under_17": {k: v for k, v in bright.items() if isinstance(v, dict)},
                 "stars": bright["stars"]},
        "method": "https://github.com/AlanShortz/oddsky/tree/main/hunts/H-0028",
    }
    (OUT / "h0028_dark_events.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(len(cat), "events published;", summ["by_class"])


if __name__ == "__main__":
    main()
