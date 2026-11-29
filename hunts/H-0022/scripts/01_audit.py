"""H-0022: do the graded forecasts beat "nothing new happens"? The whole audit, offline.

    uv run python hunts/H-0022/scripts/01_audit.py

Reads trials/*/{runs,results,revealed,packets} and cases/*/{case.yaml,data}; writes
work/trial_forecasts.csv, work/case_predictions.csv and work/summary.json. No network. The method
is in ../README.md and was fixed before any null was computed; the null itself is
oddsky.analysis.nullforecast.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from oddsky.analysis import nullforecast as nf
from oddsky.case.model import Check
from oddsky.case.store import CaseStore
from oddsky.tools import Toolbox, evaluate

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
WORK = HERE / "work"
SEED, N_BOOT, N_SHUFFLE, LOW_BITS = 22, 10_000, 10_000, 0.1
MJD0 = dt.datetime(1858, 11, 17, tzinfo=dt.UTC)
TB = Toolbox()


def frame(store: CaseStore, series: str) -> pd.DataFrame:
    """The points the grader would use (its variability-outlier rule included)."""
    return TB._frame(store, series, grading=True)


def check_cols(c: Check) -> dict:
    return {"series": c.series, "start": c.start, "end": c.end, "statistic": c.statistic,
            "baseline_start": c.baseline[0] if c.baseline else None,
            "baseline_end": c.baseline[1] if c.baseline else None, "op": c.op, "value": c.value}


def null_cols(n: nf.Null) -> dict:
    return {"p0": n.p0, "null_n": n.n, "null_k_true": n.k_true, "null_unresolvable": n.n_unresolvable,
            "null_step_days": n.step, "null_reason": n.reason}


# -- trials ---------------------------------------------------------------------------------------
def trial_rows(trial: Path) -> list[dict]:
    answers = yaml.safe_load((trial / "revealed" / "answers.yaml").read_text())
    rows = []
    for card_path in sorted((trial / "results").glob("*.json")):
        agent = card_path.stem
        card = json.loads(card_path.read_text())
        stored = {(p["case"], p["id"]): p for p in card["predictions"]}
        for pid, ans in answers["packets"].items():
            run = trial / "runs" / agent / pid
            if not ans.get("cutoff_mjd") or not (run / "case.yaml").exists():
                continue
            t0, cut_rel = ans["t0_mjd"], ans["cutoff_mjd"] - ans["t0_mjd"]
            packet, full = CaseStore(trial / "packets" / pid), CaseStore(ROOT / "cases" / ans["case"])
            for p in CaseStore(run).load().predictions:
                if not p.check:
                    continue
                chk = p.check
                # The scorer's rule: a window opening within a day before the cutoff is graded from the cutoff.
                if cut_rel - 1.0 <= chk.start < cut_rel:
                    chk = chk.model_copy(update={"start": float(cut_rel)})
                s = stored.get((pid, p.id), {})
                row = {"trial": trial.name, "agent": agent, "packet": pid, "real_case": ans["case"], "id": p.id,
                       "probability": p.probability, **check_cols(chk), "cutoff_day": cut_rel,
                       "stored_outcome": s.get("outcome"), "stored_observed": s.get("observed")}
                # Re-grade against the full case on the real calendar, as the scorer does.
                if chk.start < cut_rel:
                    row |= {"regrade_outcome": "invalid", "regrade_observed": None}
                else:
                    try:
                        r = evaluate(nf.shift_check(chk, t0), lambda ser, _s=full: frame(_s, ser))
                        row |= {"regrade_outcome": r.outcome, "regrade_observed": r.observed}
                    except (ValueError, FileNotFoundError) as e:
                        row |= {"regrade_outcome": f"error: {e}", "regrade_observed": None}
                # The null: the same check slid back through what the forecaster could see (the packet).
                try:
                    null = nf.persistence_null(chk, frame(packet, chk.series), cutoff=cut_rel)
                except (ValueError, FileNotFoundError) as e:
                    null = nf.Null(p0=None, reason=f"series not in the packet: {e}")
                row |= null_cols(null)
                if null.p0 is not None:
                    row["expected_bits"] = nf.expected_bits(p.probability, null.p0)
                o = {"true": 1.0, "false": 0.0}.get(row["stored_outcome"])
                row["scored"] = o is not None and null.p0 is not None
                if row["scored"]:
                    row |= {"outcome": o, "brier_agent": (p.probability - o) ** 2, "brier_null": (null.p0 - o) ** 2,
                            "bits": nf.realised_bits([p.probability], [null.p0], [o])}
                row["statement"] = " ".join(p.statement.split())[:200]
                rows.append(row)
    return rows


def score_group(g: pd.DataFrame) -> dict:
    """Step 2 for one set of scored forecasts. Intervals resample packets (stars)."""
    p, p0, o = g.probability.to_numpy(float), g.p0.to_numpy(float), g.outcome.to_numpy(float)
    stars = (g.trial + "/" + g.packet).tolist()
    out = {"n_scored": len(g), "n_packets": len(set(stars)), "n_true": int(o.sum())}
    if not len(g):
        return out
    s_lo, s_hi, s_bad = nf.clustered_bootstrap(stars, lambda i: nf.skill(p[i], p0[i], o[i]),
                                               n_resamples=N_BOOT, seed=SEED)
    b_lo, b_hi, b_bad = nf.clustered_bootstrap(stars, lambda i: nf.realised_bits(p[i], p0[i], o[i]),
                                               n_resamples=N_BOOT, seed=SEED)
    if out["n_packets"] < 2:  # one star resampled is the same star: that is not an interval
        s_lo = s_hi = b_lo = b_hi = float("nan")
    half = nf.brier(np.full(len(o), 0.5), o)
    return out | {
        "skill_vs_half": 1.0 - nf.brier(p, o) / half,
        "brier_agent": nf.brier(p, o), "brier_persistence": nf.brier(p0, o), "brier_half": half,
        "skill": nf.skill(p, p0, o), "skill_lo": s_lo, "skill_hi": s_hi, "skill_resamples_undefined": s_bad,
        "bits": nf.realised_bits(p, p0, o), "bits_lo": b_lo, "bits_hi": b_hi, "bits_resamples_undefined": b_bad,
    }


def shuffle_control(g: pd.DataFrame) -> dict:
    """Control (c): give every forecast the p0 of a random other forecast."""
    p0, o = g.p0.to_numpy(float), g.outcome.to_numpy(float)
    n = len(g)
    rng = np.random.default_rng(SEED)
    idx = np.arange(n)
    vals = np.empty(N_SHUFFLE)
    for k in range(N_SHUFFLE):
        other = (idx + rng.integers(1, n, n)) % n  # uniform over the other n - 1 forecasts
        vals[k] = nf.brier(p0[other], o)
    actual = nf.brier(p0, o)
    return {"n": n, "brier_persistence": actual, "brier_shuffled_mean": float(vals.mean()),
            "brier_shuffled_p05": float(np.quantile(vals, 0.05)), "brier_shuffled_p95": float(np.quantile(vals, 0.95)),
            "fraction_of_shuffles_worse": float((vals > actual).mean()), "n_shuffles": N_SHUFFLE}


# -- open cases -----------------------------------------------------------------------------------
def case_rows() -> list[dict]:
    rows = []
    for f in sorted((ROOT / "cases").glob("*/case.yaml")):
        store = CaseStore(f.parent)
        case = store.load()
        for p in case.predictions:
            if not p.check:
                continue
            sealed = (dt.datetime.fromisoformat(p.registered_at) - MJD0).total_seconds() / 86400.0
            row = {"case": case.id, "id": p.id, "probability": p.probability, **check_cols(p.check),
                   "registered_at": p.registered_at, "sealed_mjd": sealed, "resolve_by": p.resolve_by,
                   "resolution": p.resolution.outcome if p.resolution else "open"}
            try:
                null = nf.persistence_null(p.check, frame(store, p.check.series), cutoff=sealed)
                status = "null computed" if null.p0 is not None else "no null available: too few placements"
            except FileNotFoundError:
                null, status = nf.Null(p0=None, reason="the case holds no data for this series"), \
                    "no null available: series not yet released"
            except ValueError as e:
                null, status = nf.Null(p0=None, reason=str(e)), "no null available: series has no usable points"
            row |= {"null_status": status, **null_cols(null)}
            if null.p0 is not None:
                bits = nf.expected_bits(p.probability, null.p0)
                row |= {"expected_bits": bits, "cannot_discriminate": bits < LOW_BITS}
            row["statement"] = " ".join(p.statement.split())[:200]
            rows.append(row)
    return rows


# -- synthetic controls ---------------------------------------------------------------------------
def synthetic_controls() -> dict:
    sigma = 0.02
    rng = np.random.default_rng(1)
    t = np.repeat(np.arange(2000.0), 4) + np.tile(np.linspace(0.0, 0.2, 4), 2000)
    flat = pd.DataFrame({"t_mjd": t, "mag": 12.0 + rng.normal(0, sigma, len(t)), "err": sigma})
    fade = Check(series="X", start=2010, end=2040, statistic="median", baseline=(1940, 2000), op=">", value=3 * sigma)
    quiet = Check(series="X", start=2010, end=2040, statistic="amplitude", op="<", value=5 * sigma)
    a1, a2 = nf.persistence_null(fade, flat, cutoff=2000), nf.persistence_null(quiet, flat, cutoff=2000)

    rng = np.random.default_rng(2)
    t = np.arange(3000.0) + 0.3
    phase = (t + 50) % 100 - 50
    ecl = pd.DataFrame({"t_mjd": t, "mag": 12.0 + rng.normal(0, 0.01, len(t)) + 0.5 * (np.abs(phase) < 2), "err": 0.01})
    out_b = {}
    for length in (10, 20, 50, 100):
        c = Check(series="X", start=3000 - length / 2, end=3000 + length / 2, statistic="faintest", op=">", value=12.25)
        n = nf.persistence_null(c, ecl, cutoff=2990)
        out_b[f"window_{length}d"] = {"p0": n.p0, "n": n.n, "k_true": n.k_true,
                                      "bits_if_forecast_0.9_comes_true": nf.realised_bits([0.9], [n.p0], [1]),
                                      "expected_bits_at_0.9": nf.expected_bits(0.9, n.p0)}
    return {
        "a_flat_star": {
            "setup": "constant star, white noise sigma 0.02 mag, 4 points a night, 2000 nights; 30-day windows",
            "median_fainter_than_baseline_by_3_sigma": {"p0": a1.p0, "n": a1.n, "k_true": a1.k_true},
            "amplitude_below_5_sigma": {"p0": a2.p0, "n": a2.n, "k_true": a2.k_true}},
        "b_periodic_eclipse": {
            "setup": "one point a night for 3000 days; 0.5 mag box eclipse 4 days wide every 100 days; check: faintest "
                     "nightly median fainter than 12.25 in a window centred on the next eclipse",
            **out_b},
    }


def clean(x):
    """JSON without NaN: undefined numbers become null."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return None if not np.isfinite(x) else round(float(x), 4)
    if isinstance(x, (np.integer, np.bool_)):
        return x.item()
    return x


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    tf = pd.DataFrame([r for t in sorted((ROOT / "trials").glob("strange-stars-*")) for r in trial_rows(t)])
    tf.to_csv(WORK / "trial_forecasts.csv", index=False, float_format="%.6g")
    cp = pd.DataFrame(case_rows())
    cp.to_csv(WORK / "case_predictions.csv", index=False, float_format="%.6g")

    scored = tf[tf.scored].copy()
    graded = tf[tf.stored_outcome.isin(["true", "false"])]
    groups = []
    for (trial, agent), g in scored.groupby(["trial", "agent"]):
        groups.append({"trial": trial, "agent": agent, "preregistered": True} | score_group(g))
    # Not in the preregistration: the same scores on pooled sets. A trial has 2 or 4 hindsight stars.
    for agent, g in scored.groupby("agent"):
        groups.append({"trial": "both", "agent": agent, "preregistered": False} | score_group(g))
    for trial, g in scored.groupby("trial"):
        groups.append({"trial": trial, "agent": "all", "preregistered": False} | score_group(g))
    groups.append({"trial": "both", "agent": "all", "preregistered": False} | score_group(scored))
    by_star = [{"trial": trial, "packet": packet, "real_case": g.real_case.iloc[0], "n_scored": len(g),
                "n_true": int(g.outcome.sum()), "brier_agent": g.brier_agent.mean(), "brier_persistence": g.brier_null.mean(),
                "brier_half": nf.brier(np.full(len(g), 0.5), g.outcome), "bits": g.bits.sum(), "median_p0": g.p0.median()}
               for (trial, packet), g in scored.groupby(["trial", "packet"])]
    coverage = [{"trial": trial, "packet": packet, "n_with_check": len(g),
                 "n_graded_true_false": int(g.stored_outcome.isin(["true", "false"]).sum()),
                 "n_null_available": int(g.p0.notna().sum()), "n_scored": int(g.scored.sum())}
                for (trial, packet), g in tf.groupby(["trial", "packet"])]
    # Where each scored star stood when its packet was cut, against its own history (not preregistered).
    state = []
    for (trial, packet, series), g in scored.groupby(["trial", "packet", "series"]):
        d = frame(CaseStore(ROOT / "trials" / trial / "packets" / packet), series)
        last = d[d.t_mjd > d.t_mjd.max() - 30.0]
        state.append({"trial": trial, "packet": packet, "series": series, "n_scored": len(g), "n_points": len(d),
                      "span_days": float(d.t_mjd.max() - d.t_mjd.min()), "median_all": float(d.mag.median()),
                      "median_last_30_days": float(last.mag.median()), "n_points_last_30_days": len(last)})
    for row in groups:
        sel = graded
        if row["trial"] != "both":
            sel = sel[sel.trial == row["trial"]]
        if row["agent"] != "all":
            sel = sel[sel.agent == row["agent"]]
        o = (sel.stored_outcome == "true").to_numpy(float)
        row |= {"n_graded_true_false": len(sel), "brier_agent_all_graded": nf.brier(sel.probability, o)}

    disagree = tf[(tf.stored_outcome != tf.regrade_outcome) & ~(tf.stored_outcome == "pending")]
    obs = tf[tf.stored_outcome.isin(["true", "false"]) & (tf.stored_outcome == tf.regrade_outcome)]
    obs_shift = obs[(obs.stored_observed - obs.regrade_observed).abs() > 1e-6]
    pending = tf[tf.stored_outcome == "pending"]
    keys = ["trial", "agent", "packet", "id", "stored_outcome", "regrade_outcome", "stored_observed", "regrade_observed"]

    with_null = cp[cp.null_status == "null computed"] if len(cp) else cp
    summary = {
        "method_fixed": "2026-11-28, before any null was computed",
        "seed": SEED, "n_bootstrap": N_BOOT,
        "trial_forecasts": {
            "n_with_check": len(tf),
            "stored_outcomes": tf.stored_outcome.fillna("missing").value_counts().to_dict(),
            "n_graded_true_false": len(graded),
            "n_null_available_any_outcome": int(tf.p0.notna().sum()),
            "n_scored": len(scored),
            "n_graded_without_null": int((graded.p0.isna()).sum()),
            "null_unavailable_reasons": tf[tf.p0.isna()].null_reason.str.replace(r"only \d+", "only N", regex=True)
            .str.slice(0, 60).value_counts().to_dict(),
            "p0_of_scored": {"min": scored.p0.min(), "median": scored.p0.median(), "max": scored.p0.max(),
                             "n_p0_below_0.1": int((scored.p0 < 0.1).sum()), "n_p0_above_0.9": int((scored.p0 > 0.9).sum())},
            "n_scored_expected_bits_below_0.1_not_preregistered": int((scored.expected_bits < LOW_BITS).sum()),
            "n_scored_true_with_p0_above_0.5": int(((scored.outcome == 1) & (scored.p0 > 0.5)).sum()),
            "n_scored_true": int(scored.outcome.sum()),
        },
        "scores": groups,
        "scores_by_star_not_preregistered": by_star,
        "coverage_by_star": coverage,
        "state_at_cutoff_not_preregistered": state,
        "regrade": {
            "n_stored_grade_differs": len(disagree), "differs": disagree[keys].to_dict("records"),
            "n_same_outcome_different_observed": len(obs_shift), "observed_differs": obs_shift[keys].to_dict("records"),
            "n_stored_non_pending_compared": int((tf.stored_outcome != "pending").sum()),
            "n_stored_pending": len(pending),
            "pending_window_still_open_grade_on_data_so_far": pending.regrade_outcome.value_counts().to_dict(),
        },
        "case_predictions": {
            "n_with_check": len(cp),
            "n_without_check": sum(p.check is None for f in sorted((ROOT / "cases").glob("*/case.yaml"))
                                   for p in CaseStore(f.parent).load().predictions),
            "n_cases_with_a_check": int(cp.case.nunique()) if len(cp) else 0,
            "by_series": cp.series.value_counts().to_dict() if len(cp) else {},
            "by_null_status": cp.null_status.value_counts().to_dict() if len(cp) else {},
            "resolution": cp.resolution.value_counts().to_dict() if len(cp) else {},
            "n_null_computed": len(with_null),
            "n_cannot_discriminate": int(with_null.cannot_discriminate.sum()) if len(with_null) else 0,
            "with_null": with_null[["case", "id", "series", "probability", "p0", "null_n", "null_k_true",
                                    "expected_bits", "cannot_discriminate"]].to_dict("records") if len(with_null) else [],
        },
        "controls": synthetic_controls() | {"c_shuffle": shuffle_control(scored) if len(scored) > 1 else None},
    }
    (WORK / "summary.json").write_text(json.dumps(clean(summary), indent=2) + "\n")
    print(json.dumps(clean(summary), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
