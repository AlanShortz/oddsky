"""H-0026 step 2: the absence instrument run on Gaia DR3, where the answer for ordinary stars is known to be "nothing".

    uv run python hunts/H-0026/scripts/02_rehearsal.py fields    # work/fields_transits.csv.gz, fields_stars.csv, rehearsal_fields.json
    uv run python hunts/H-0026/scripts/02_rehearsal.py deep      # work/deep_transits.csv.gz, deep_stars.csv, rehearsal_deep.json

fields  For every target of step 1: the GOST forecast, the field clock from its N_COMP nearest comparison stars
        (median G 10-16.5, at least 15 transits, 3 arcsec to MAX_COMP_DEG away), and the class of every expected
        transit (`oddsky.analysis.absence.classify`; DR3 has no on-board table, so a missing transit is
        `no_detection` when the comparison stars were seen and `no_coverage` when they were not).
        The per-transit mundane loss rate is the share of transits vouched for by BOTH witnesses that are missing from
        the star's own table. Also: how the losses cluster, how they depend on magnitude and on the across-scan field
        angle, what share of GOST's forecasts were observed at all, and whether the time, field of view and CCD row
        packed in a transit id agree with the epoch time and with GOST.
deep    The same for stars whose DR3 light curve spans more than 3 mag. Each expected transit gets an estimate of how
        faint the star was then, interpolated between its neighbours in time (leave-one-out for the transits that are
        present, so present and missing are measured alike). If a faint star drops out of the cross-match, the loss
        rate rises with depth while the star is still far above the detection limit.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from oddsky.analysis import absence as A

WORK = Path(__file__).resolve().parents[1] / "work"
N_COMP, MAX_COMP_DEG, MIN_COMP = 12, 0.25, 6
DR3_SPAN = (56863.44, 57901.36)
IDS = {"Source": "int64", "TransitID": "int64"}


def wilson(k: int, n: int) -> list:
    if n == 0:
        return [None, None]
    z, p = 1.96, k / n
    c, h = (p + z * z / (2 * n)) / (1 + z * z / n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - h, 5), round(c + h, 5)]


def rate(k, n) -> dict:
    k, n = int(k), int(n)
    return {"k": k, "n": n, "rate": round(k / n, 5) if n else None, "ci95": wilson(k, n)}


def star_table(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby("Source")
    s = pd.DataFrame({"ra": g.RA_ICRS.first(), "dec": g.DE_ICRS.first(), "mag": g.Gmag.median(), "n": g.size()})
    return s.reset_index().rename(columns={"Source": "source_id"})


def one_star(sid: int, ra: float, dec: float, d: pd.DataFrame, stars: pd.DataFrame, gost: pd.DataFrame,
             baseline_q: float | None = None) -> tuple[pd.DataFrame, dict] | None:
    """The absence light curve of one star from the cone's transits `d` and its forecast rows `gost`."""
    tgt = A.normalise_epoch(d[d.Source == sid], "vizier")
    s = stars[stars.source_id != sid].copy()
    s["sep_arcsec"] = A.sep_arcsec(s.ra, s.dec, ra, dec)
    comp = s[s.mag.between(10, 16.5) & (s.n >= 15) & (s.sep_arcsec >= 3) & (s.sep_arcsec <= 3600 * MAX_COMP_DEG)]
    comp = comp.sort_values("sep_arcsec").head(N_COMP)
    if len(comp) < MIN_COMP:
        return None
    times = d[d.Source.isin(set(comp.source_id))][["Source", "TimeG", "TransitID"]].rename(columns={"Source": "source_id"})
    t = times.TimeG + A.GAIA_T0_MJD
    # a row without a G time still says the scan happened: take the time packed in its transit id
    times = times.assign(t_mjd=np.where(np.isfinite(t), t, A.decode_transit_id(times.TransitID).t_gaia_mjd.to_numpy()))
    clock = A.field_clock(times[["source_id", "t_mjd"]], n_stars=len(comp))
    exp = A.expected_transits(gost, clock, DR3_SPAN)
    base = float(np.nanquantile(tgt.mag, baseline_q)) if baseline_q is not None and np.isfinite(tgt.mag).any() else None
    lc = A.classify(exp, tgt, stars=comp[["source_id", "mag"]], baseline=base)
    rec = A.reconcile(exp)
    meta = {"source_id": sid, "ra": ra, "dec": dec, "g_med": float(np.nanmedian(tgt.mag)) if len(tgt) else np.nan,
            "n_rows": len(tgt), "n_comp": len(comp), "comp_sep_med_arcsec": float(comp.sep_arcsec.median()),
            "comp_sep_max_arcsec": float(comp.sep_arcsec.max()), "baseline": lc.attrs["baseline"],
            "n_rows_unexpected": lc.attrs["n_target_rows_unexpected"], **{f"rec_{k}": v for k, v in rec.items() if k != "statement"}}
    lc.insert(0, "source_id", sid)
    return lc, meta


def transit_id_check(d: pd.DataFrame, lc: pd.DataFrame) -> dict:
    """Do the time, field of view and CCD row packed in DR3 transit ids agree with the epoch times and with GOST?"""
    ok = d[np.isfinite(d.TimeG)]
    dec = A.decode_transit_id(ok.TransitID)
    dt = 86400.0 * (dec.t_gaia_mjd.to_numpy() - (ok.TimeG.to_numpy() + A.GAIA_T0_MJD))
    m = lc[(lc.transit_id != 0) & lc.in_gost].copy()
    mdec = A.decode_transit_id(m.transit_id.astype("int64"))
    return {"n_transits": int(len(ok)), "dt_s_min": float(dt.min()), "dt_s_max": float(dt.max()),
            "dt_s_median": float(np.median(dt)), "note": "dt = time from the id (TCB at Gaia) minus barycentric epoch time; "
            "light travel allows +-500 s",
            "fov_values": sorted(int(x) for x in dec.fov.unique()), "ccd_rows": sorted(int(x) for x in dec.ccd_row.unique()),
            "n_matched_to_gost": int(len(m)), "fov_agrees_with_gost": rate((mdec.fov.to_numpy() == m.fov.to_numpy()).sum(), len(m)),
            "ccd_row_agrees_with_gost": rate((mdec.ccd_row.to_numpy() == m.ccd_row.to_numpy()).sum(), len(m))}


def clustering(lc: pd.DataFrame) -> dict:
    """Among transits both witnesses vouch for, per star in time order: is a loss followed by a loss?"""
    pairs_ll = pairs_l = 0
    same_visit_ll = same_visit_l = 0
    runs: dict[int, int] = {}
    for _, g in lc[lc.source == "both"].groupby("source_id"):
        g = g.sort_values("t_mjd")
        lost = (g.cls == "no_detection").to_numpy()
        t = g.t_mjd.to_numpy()
        for i in range(len(g) - 1):
            if lost[i]:
                pairs_l += 1
                pairs_ll += bool(lost[i + 1])
                if t[i + 1] - t[i] < 1.0:
                    same_visit_l += 1
                    same_visit_ll += bool(lost[i + 1])
        k = 0
        for x in list(lost) + [False]:
            if x:
                k += 1
            elif k:
                runs[k] = runs.get(k, 0) + 1
                k = 0
    return {"p_repeat": rate(pairs_ll, pairs_l), "p_repeat_next_within_a_day": rate(same_visit_ll, same_visit_l),
            "run_lengths": {str(k): v for k, v in sorted(runs.items())}}


def load_gost(name: str) -> pd.DataFrame:
    return A.parse_gost((WORK / "gost" / f"{name}.csv").read_text())


def fields() -> None:
    log = pd.read_csv(WORK / "fields.csv")
    lcs, metas, skipped, idcheck_d = [], [], 0, []
    for f in sorted((WORK / "fields").glob("F*_targets.csv")):
        name = f.name.replace("_targets.csv", "")
        if not (WORK / "gost" / f"{name}.csv").exists():
            raise SystemExit(f"unavailable: no GOST forecast for field {name}; run 01_fetch.py gost")
        d = pd.read_csv(WORK / "fields" / f"{name}.csv.gz", dtype=IDS)
        stars = star_table(d)
        gost = load_gost(name)
        for r in pd.read_csv(f, dtype={"source_id": "int64"}).itertuples():
            got = one_star(int(r.source_id), r.ra, r.dec, d, stars, gost[gost.target == str(r.source_id)])
            if got is None:
                skipped += 1
                continue
            got[0].insert(1, "field", name)
            got[1]["field"] = name
            lcs.append(got[0])
            metas.append(got[1])
        idcheck_d.append(d)
    lc = pd.concat(lcs, ignore_index=True)
    st = pd.DataFrame(metas)
    lc.drop(columns=["note"]).to_csv(WORK / "fields_transits.csv.gz", index=False)
    both = lc[lc.source == "both"]
    lost = both.cls == "no_detection"
    per = both.assign(lost=lost).groupby("source_id").lost.agg(["sum", "size"])
    st = st.merge(per.rename(columns={"sum": "n_lost", "size": "n_both"}), left_on="source_id", right_index=True, how="left")
    st.to_csv(WORK / "fields_stars.csv", index=False)
    g = lc[lc.in_gost]
    mag = both.source_id.map(st.set_index("source_id").g_med)
    zeta = np.degrees(both.zeta_rad.abs())
    worst = per.sort_values("sum", ascending=False)
    quiet_ids = set(per.index[per["sum"] <= 0.25 * per["size"]])
    out = {
        "directions_drawn": int(len(log)), "fields": log.status.value_counts().to_dict(),
        "stars": int(len(st)), "stars_skipped_fewer_than_6_comparison_stars": skipped,
        "comparison_separation_arcsec_median": float(st.comp_sep_med_arcsec.median()),
        "expected_transits": int(len(lc)), "by_source": lc.source.value_counts().to_dict(),
        "classes": lc.cls.value_counts().to_dict(),
        "gost_forecasts": int(len(g)),
        "gost_forecast_observed_for_the_star": rate(g.cls.isin(A.MATCHED).sum(), len(g)),
        "gost_forecast_with_comparison_stars_seen": rate((g.source == "both").sum(), len(g)),
        "gost_only_yet_star_matched": int((g[g.source == "gost_only"].cls.isin(A.MATCHED)).sum()),
        "clock_only": {"n": int((lc.source == "clock_only").sum()),
                       "star_matched": int((lc[lc.source == "clock_only"].cls.isin(A.MATCHED)).sum())},
        "loss_given_both_witnesses": rate(lost.sum(), len(both)),
        "matched_no_flux_given_both": rate((both.cls == "matched_no_flux").sum(), len(both)),
        "matched_faint_given_both": rate((both.cls == "matched_faint").sum(), len(both)),
        "loss_by_magnitude": {f"{lo}-{hi}": rate(lost[(mag >= lo) & (mag < hi)].sum(), ((mag >= lo) & (mag < hi)).sum())
                              for lo, hi in ((11, 12), (12, 13), (13, 14), (14, 15), (15, 15.5))},
        "loss_by_abs_zeta_deg": {f"{lo}-{hi}": rate(lost[(zeta >= lo) & (zeta < hi)].sum(), ((zeta >= lo) & (zeta < hi)).sum())
                                 for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.33), (0.33, 0.4))},
        "loss_by_field": {k: rate(v.sum(), len(v)) for k, v in lost.groupby(both.field)},
        "clustering": clustering(lc),
        "stars_by_losses": per["sum"].value_counts().sort_index().astype(int).to_dict(),
        "stars_losing_more_than_a_quarter": int((per["sum"] > 0.25 * per["size"]).sum()),
        "loss_without_those_stars": rate(lost[both.source_id.isin(quiet_ids)].sum(), both.source_id.isin(quiet_ids).sum()),
        "clustering_without_those_stars": clustering(lc[lc.source_id.isin(quiet_ids)]),
        "worst_stars": [{"source_id": str(i), "lost": int(r["sum"]), "of": int(r["size"])} for i, r in worst.head(8).iterrows()],
        "target_rows_not_expected": {"n": int(st.n_rows_unexpected.sum()), "of_rows": int(st.n_rows.sum())},
        "median_abs_dt_clock_minus_gost_s": float(st.rec_median_abs_dt_clock_s.median()),
        "forecast_and_clock_agree_for_stars": rate((st.rec_agree == True).sum(), len(st)),  # noqa: E712
    }
    (WORK / "rehearsal_fields.json").write_text(json.dumps(out, indent=1))
    tid = transit_id_check(pd.concat(idcheck_d, ignore_index=True), lc)
    (WORK / "transit_id_check.json").write_text(json.dumps(tid, indent=1))
    print(json.dumps(out, indent=1))
    print(json.dumps(tid, indent=1))


def interpolated(t: np.ndarray, m: np.ndarray, at: float, skip: int | None = None, max_gap: float = 60.0) -> tuple[float, float]:
    """Magnitude at `at` by linear interpolation between the nearest measured transits on each side (not `skip`), if both
    are within `max_gap` days. Returns (estimate, the brighter of the two brackets): the second is the conservative one."""
    idx = np.arange(len(t))
    ok = np.isfinite(m) & (idx != (skip if skip is not None else -1)) & (np.abs(t - at) > 0.3)
    lo, hi = ok & (t < at), ok & (t > at)
    if not lo.any() or not hi.any():
        return np.nan, np.nan
    i, j = idx[lo][-1], idx[hi][0]
    if at - t[i] > max_gap or t[j] - at > max_gap:
        return np.nan, np.nan
    w = (at - t[i]) / (t[j] - t[i])
    return float(m[i] + w * (m[j] - m[i])), float(min(m[i], m[j]))


def deep() -> None:
    tg = pd.read_csv(WORK / "deep_targets.csv", dtype=IDS)
    gost = pd.concat([A.parse_gost(f.read_text()) for f in sorted((WORK / "gost").glob("deep*.csv"))], ignore_index=True)
    if gost.target.nunique() < len(tg):
        print(f"WARNING: forecasts for {gost.target.nunique()} of {len(tg)} deep targets", flush=True)
    lcs, metas, status = [], [], {"ok": 0, "not fetched": 0, "no forecast": 0, "fewer than 6 comparison stars": 0}
    for r in tg.itertuples():
        f = WORK / "deep" / f"{r.Source}.csv.gz"
        gs = gost[gost.target == str(r.Source)]
        if not f.exists():
            status["not fetched"] += 1
            continue
        if not len(gs):
            status["no forecast"] += 1
            continue
        d = pd.read_csv(f, dtype=IDS)
        got = one_star(int(r.Source), r.RA_ICRS, r.DE_ICRS, d, star_table(d), gs, baseline_q=0.1)
        if got is None:
            status["fewer than 6 comparison stars"] += 1
            continue
        lc, meta = got
        tgt = A.normalise_epoch(d[d.Source == r.Source], "vizier")
        t, m = tgt.t_mjd.to_numpy(), tgt.mag.to_numpy()
        est, bright = [], []
        for row in lc.itertuples():
            skip = int(np.argmin(np.abs(t - row.t_mjd))) if row.cls in A.MATCHED else None
            e, b = interpolated(t, m, row.t_mjd, skip)
            est.append(e)
            bright.append(b)
        lc["est_mag"], lc["est_mag_bright_bracket"] = est, bright
        lc["est_depth"] = lc.est_mag - meta["baseline"]
        lc["est_depth_cons"] = lc.est_mag_bright_bracket - meta["baseline"]
        ev = A.events(lc)
        meta.update(catalogue_trimmed_range=r.tdGmag, catalogue_faintest=r.Gmagmax, n_events=len(ev),
                    deepest_measured=float(ev.depth_max.max()) if len(ev) else np.nan,
                    n_absent_in_events=int(ev.n_absent.sum()) if len(ev) else 0)
        lcs.append(lc)
        metas.append(meta)
        status["ok"] += 1
    lc = pd.concat(lcs, ignore_index=True)
    st = pd.DataFrame(metas)
    lc.drop(columns=["note"]).to_csv(WORK / "deep_transits.csv.gz", index=False)
    st.to_csv(WORK / "deep_stars.csv", index=False)
    both = lc[(lc.source == "both") & lc.cls.isin(["matched_normal", "matched_faint", "no_detection"])]
    lost = both.cls == "no_detection"
    have = np.isfinite(both.est_depth)
    bins = ((-9, 1), (1, 2), (2, 3), (3, 4), (4, 9))

    def by_depth(col: str, cut_mag: float) -> dict:
        sel = have & (both.est_mag < cut_mag)
        return {f"{lo} to {hi} mag": rate(lost[sel & (both[col] >= lo) & (both[col] < hi)].sum(),
                                           (sel & (both[col] >= lo) & (both[col] < hi)).sum()) for lo, hi in bins}

    deep3 = have & (both.est_depth_cons >= 3) & (both.est_mag < 18.5)
    out = {
        "targets": int(len(tg)), "status": status, "expected_transits": int(len(lc)),
        "classes": lc.cls.value_counts().to_dict(), "by_source": lc.source.value_counts().to_dict(),
        "loss_given_both_witnesses": rate(lost.sum(), len(both)),
        "transits_with_an_interpolated_magnitude": int(have.sum()),
        "lost_transits_with_an_interpolated_magnitude": int((have & lost).sum()),
        "loss_by_interpolated_depth_below_bright_state_est_mag_lt_19": by_depth("est_depth", 19.0),
        "loss_by_conservative_depth_brighter_bracket_est_mag_lt_19": by_depth("est_depth_cons", 19.0),
        "loss_when_both_brackets_3_mag_down_and_est_mag_lt_18.5": rate(lost[deep3].sum(), deep3.sum()),
        "stars_contributing_to_that": int(both[deep3].source_id.nunique()),
        "loss_when_est_mag_fainter_than_19.5": rate(lost[have & (both.est_mag >= 19.5)].sum(), (have & (both.est_mag >= 19.5)).sum()),
        "recovery": {
            "stars": int(len(st)),
            "with_an_event_measured_3_mag_deep": int((st.deepest_measured >= 3).sum()),
            "with_an_event_measured_2_mag_deep": int((st.deepest_measured >= 2).sum()),
            "median_deepest_measured": float(st.deepest_measured.median()),
            "median_catalogue_trimmed_range": float(st.catalogue_trimmed_range.median()),
            "stars_with_absences_inside_events": int((st.n_absent_in_events > 0).sum()),
            "absent_transits_inside_events": int(st.n_absent_in_events.sum())},
        "clustering": clustering(lc),
    }
    (WORK / "rehearsal_deep.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"fields": fields, "deep": deep}[sys.argv[1]]()
