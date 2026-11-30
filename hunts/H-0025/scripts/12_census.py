"""The census: every candidate with its NEOWISE position test, optical verdicts, Gaia identity and final status;
then the occurrence rates.

    uv run python hunts/H-0025/scripts/12_census.py   ->  work/candidates_vetted.csv, work/census_summary.json,
                                                          work/rate_cells.csv, work/rates.json

Final status of a candidate, in this order:
  artifact    the position test shows the star was there (amendments A4, A5)
  confirmed   the 5-day rule confirms it, or the bracket test sees it (A3)
  refuted     ZTF or ATLAS shows the star normal within 5 days of the epoch
  untested    everything else (ASAS-SN-only refutations are untested: A1)
Classes of confirmed events come from work/event_classes.csv, written by hand from the Librarian, VSX and Gaia.
"""
import json
import os

import numpy as np
import pandas as pd

from oddsky.analysis import ratelimit as rl

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
OS0014 = 2779036401351050434


def status(r):
    if (r.channel == "dark" and r.n_seen >= 3) or (r.channel == "down" and r.n_seen_other >= 3):
        return "artifact"
    if str(r.verdict).startswith("confirmed") or r.bracket == "seen":
        return "confirmed"
    if r.verdict == "conflict":
        return "conflict"
    return "refuted" if r.verdict == "refuted" else "untested"


def main():
    v = pd.read_csv(os.path.join(WORK, "vetting.csv"))
    g = pd.read_csv(os.path.join(WORK, "gaia.csv"), dtype={"gaia_id": str}).drop(columns=["role"])
    p = pd.read_csv(os.path.join(WORK, "position_test.csv"))[["cntr", "n_window", "n_seen", "n_seen_other"]]
    cls = pd.read_csv(os.path.join(WORK, "event_classes.csv"))
    c = v[v.role == "candidate"].merge(p, on="cntr", how="left").merge(g, on="cntr", how="left")
    c["status"] = [status(r) for r in c.itertuples()]
    c = c.merge(cls, on="cntr", how="left")
    c.to_csv(os.path.join(WORK, "candidates_vetted.csv"), index=False)
    k = v[v.role == "control"].copy()
    k["status"] = np.where(k.verdict.astype(str).str.startswith("confirmed") | (k.bracket == "seen"), "confirmed",
                           np.where(k.verdict == "refuted", "refuted", "untested"))
    # a control is "testable" if some survey had the points to decide either way, by either test
    k["testable"] = (k.verdict != "untested") | (k.bracket != "untested")
    # the same without ASAS-SN, which cannot refute (A1): ZTF or ATLAS had the points to decide
    k["testable_hard"] = (k.verdict.isin(["refuted", "confirmed_long", "confirmed_brief"]) & (k.asassn_verdict != k.verdict)) | (
        k.bracket.isin(["not_seen", "seen"]) & ((k.ztf_bracket != "untested") | (k.atlas_bracket != "untested")))
    run = json.load(open(os.path.join(WORK, "run_summary.json")))
    n_star, years = run["parent_stars"], run["years"]
    conf = c[c.status == "confirmed"]
    summ = {
        "candidates": int(len(c)), "by_channel": c.channel.value_counts().to_dict(),
        "status": c.status.value_counts().to_dict(),
        "status_by_channel": {ch: d.status.value_counts().to_dict() for ch, d in c.groupby("channel")},
        "confirmed_by_5day_rule": int(c[c.status == "confirmed"].verdict.astype(str).str.startswith("confirmed").sum()),
        "confirmed_by_bracket_only": int(((c.status == "confirmed") & ~c.verdict.astype(str).str.startswith("confirmed")).sum()),
        "untested_refuted_by_asassn_only": int(((c.status == "untested") & (c.verdict == "refuted_asassn_only")).sum()),
        "untested_not_seen_in_bracket": int(((c.status == "untested") & (c.bracket == "not_seen")).sum()),
        "confirmed_classes": conf["class"].value_counts().to_dict(),
        "controls": int(len(k)), "controls_status": k.status.value_counts().to_dict(),
        "controls_verdict": k.verdict.value_counts().to_dict(), "controls_bracket": k.bracket.value_counts().to_dict(),
        "controls_testable_fraction": round(float(k.testable.mean()), 3),
        "controls_testable_without_asassn": round(float(k.testable_hard.mean()), 3),
        "candidates_blend_flag": int((c.blend == True).sum()),  # noqa: E712
        "open_candidates_blend_flag": int((c[c.status.isin(["confirmed", "untested"])].blend == True).sum()),  # noqa: E712
        "untested_by_channel": c[c.status == "untested"].channel.value_counts().to_dict(),
    }
    with open(os.path.join(WORK, "census_summary.json"), "w") as fh:
        json.dump(summ, fh, indent=1)
    print(json.dumps(summ, indent=1))

    # ---- rates
    e = pd.read_csv(os.path.join(WORK, "efficiency.csv"))
    e = e[e.depth >= 1.0]                               # the search is blind below 1 mag (efficiency.csv)
    cells = e.groupby("duration").agg(k=("k", "sum"), n=("n", "sum")).reset_index()
    rng = np.random.default_rng(25)
    f_test = summ["controls_testable_without_asassn"]
    untested = int((c.status == "untested").sum())
    rows = []
    for r in cells.itertuples():
        draws = rl.beta_efficiency(r.k, r.n, 20000, rng) * n_star * years
        lim0 = rl.rate_limit(0, draws)
        rows.append({"duration_days": r.duration, "trials": int(r.n), "recovered": int(r.k), "efficiency": r.k / r.n,
                     "exposure_star_years": float(np.median(draws)),
                     "limit90_zero_events": lim0.marginal,
                     "limit90_zero_events_vetting_corrected": lim0.marginal / f_test,
                     "limit90_if_every_untested_is_real": rl.rate_limit(untested, draws).marginal})
    pd.DataFrame(rows).to_csv(os.path.join(WORK, "rate_cells.csv"), index=False)
    print(pd.DataFrame(rows).to_string())

    def rate(n, durations):
        s = cells[cells.duration.isin(durations)]
        draws = rl.beta_efficiency(int(s.k.sum()), int(s.n.sum()), 20000, rng) * n_star * years
        med = float(np.median(draws))
        return {"n": n, "durations_days": durations, "efficiency": round(float(s.k.sum() / s.n.sum()), 4),
                "exposure_star_years": med, "rate": n / med, "rate_lo90": rl.poisson_lower_limit(n, 0.95) / med,
                "rate_hi90": rl.poisson_upper_limit(n, 0.95) / med, "upper90_one_sided": rl.rate_limit(n, draws).marginal,
                "rate_vetting_corrected": n / med / f_test}

    star = conf[conf["class"] == "occultation of a main-sequence star"]
    new_star = star[star.cntr != OS0014]
    by_class = {}
    for name, d in conf.groupby("class"):
        by_class[name] = rate(int(len(d)), [50, 100, 200, 400, 700, 1000])
    rates = {
        "stars": n_star, "years": years, "star_years": n_star * years, "vetting_testable_fraction": f_test,
        "untested_candidates": untested,
        "main_sequence_occultations_including_os0014": rate(int(len(star)), [50, 100, 200]),
        "main_sequence_occultations_new": rate(int(len(new_star)), [50, 100, 200]),
        "main_sequence_occultations_new_long": rate(int(len(new_star)), [200, 400, 700, 1000]),
        "all_confirmed_events_any_class": rate(int(len(conf)), [50, 100, 200, 400, 700, 1000]),
        "by_class": by_class,
        "note": "depth >= 1 mag in W1, both colour laws pooled; durations pooled with equal weight per grid value",
    }
    with open(os.path.join(WORK, "rates.json"), "w") as fh:
        json.dump(rates, fh, indent=1)
    print(json.dumps(rates, indent=1))


if __name__ == "__main__":
    main()
