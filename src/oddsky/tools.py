"""The Oddsky toolbox: one set of functions behind both the MCP server and `oddsky call`.

Every tool takes a `case` (an id like OS-0001, or a path to a case/trial directory) and returns
plain JSON (`prior_art` also works on a bare sky position, with no case). Analysis and recording calls are written to the case's ledger.jsonl with a digest of
their result, so any claim can cite the exact computation it rests on, and `oddsky replay` can
re-run it.

Modes: "open" (real stars, archives, literature) and "blind" (a scrubbed trial packet; no
archive, no names, no future data). Set by the server, not by the agent.
"""

from __future__ import annotations

import datetime as dt
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any, get_args

import numpy as np
import pandas as pd

from . import skeptic as _skeptic
from .analysis import color, excursions, lensing, periodogram, stats
from .case.model import CLASSES, Check, Claim, Hypothesis, HypStatus, Prediction
from .case.store import HIDDEN_SERIES, CaseStore
from .paths import cases_dir

MJD_EPOCH = dt.date(1858, 11, 17)
SURVEY_FILES = {"neowise_exp": "neowise_exp", "gaia": "gaia_epoch", "asas-sn": "asassn", "asassn": "asassn", "aavso": "aavso", "neowise": "neowise",
                "tess": "tess", "ztf": "ztf", "atlas": "atlas"}


class Toolbox:
    def __init__(self, mode: str = "open", blind_root: Path | None = None, author: str | None = None):
        self.mode = mode
        self.blind_root = Path(blind_root).resolve() if blind_root else None
        self.author = author or os.environ.get("ODDSKY_AUTHOR", "unknown-agent")

    # -- plumbing -------------------------------------------------------------------------------
    def store(self, case: str) -> CaseStore:
        if self.mode == "blind":
            root = self.blind_root
            p = (root / case).resolve() if root else Path(case).resolve()
            if root and (root / "case.yaml").exists() and case in (root.name, ".", ""):
                p = root
            if root and root not in (p, *p.parents):
                raise PermissionError("blind mode: cases outside the trial packet are not visible")
            return CaseStore(p)
        return CaseStore.find(case)

    def _frame(self, store: CaseStore, series: str, grading: bool = False) -> pd.DataFrame:
        """A series' usable points. For grading predictions, points Gaia rejected only as variability outliers are kept:
        during a real event (a lens peak, an eclipse) those outliers are the event itself."""
        survey, _, band = series.partition(":")
        key = SURVEY_FILES.get(survey.strip().lower(), survey.strip().lower())
        if key in HIDDEN_SERIES:
            raise PermissionError(f"{key} is held-out confirmation data: no tool shows it. Test a period against it "
                                  "with replication_check(case, period).")
        df = store.series(key)
        df = df[(df.flag == "") | (grading & (df.flag == "rejected_by_variability"))]
        if band:
            df = df[df.band.str.lower() == band.strip().lower()]
            if df.empty:
                raw = store.series(key)
                have = sorted(raw.band.unique())
                flags = raw[raw.band.str.lower() == band.strip().lower()].flag.value_counts().to_dict()
                if flags:
                    raise ValueError(f"{series} exists but every point is flagged {flags} (e.g. saturated); "
                                     "there is no usable data in it")
                raise ValueError(f"no series {series}; bands available: {have}")
        elif df.band.nunique() > 1:
            raise ValueError(f"{survey} has several bands {sorted(df.band.unique())}; ask for e.g. '{survey}:{df.band.iloc[0]}'")
        return df

    def _t(self, x: float | str | None, end: bool = False) -> float | None:
        """Accept MJD numbers or ISO dates (open mode only; blind packets use relative days).
        An ISO date used as the end of a window means the end of that (UT) day."""
        if x is None or x == "":
            return None
        if isinstance(x, (int, float)):
            return float(x)
        try:
            return float(x)
        except ValueError:
            if self.mode == "blind":
                raise ValueError("blind mode uses relative days (numbers), not calendar dates") from None
            d = dt.date.fromisoformat(str(x)[:10])
            return float((d - MJD_EPOCH).days) + (0.99999 if end else 0.0)

    def _window(self, df: pd.DataFrame, start, end) -> pd.DataFrame:
        a, b = self._t(start), self._t(end, end=True)
        if a is not None:
            df = df[df.t_mjd >= a]
        if b is not None:
            df = df[df.t_mjd <= b]
        return df

    def _log(self, store: CaseStore, tool: str, args: dict, result: Any) -> Any:
        cid = store.log_call(tool, {k: v for k, v in args.items() if k != "case"}, result, self.author)
        if isinstance(result, dict):
            result = {"call_id": cid, **result}
        return result

    # -- discovery ------------------------------------------------------------------------------
    def list_cases(self) -> dict:
        """List the cases you can investigate, with their status (observation, anomaly = candidate, reproduced = seen in independent data, interpreted, validated; or artifact, closed = explained)."""
        dirs = [self.blind_root] if self.mode == "blind" else sorted(cases_dir().glob("OS-*"))
        out = []
        for d in dirs:
            if d and (d / "case.yaml").exists():
                c = CaseStore(d).load()
                out.append({"case": c.id, "title": c.title, "status": c.status, "hook": c.hook,
                            "claims": len(c.claims), "hypotheses": len(c.hypotheses)})
        return {"mode": self.mode, "cases": out}

    def list_classes(self, case: str | None = None) -> dict:
        """The Strange Stars explanation classes. Hypotheses must use one of these names."""
        return {"classes": CLASSES}

    def case_overview(self, case: str) -> dict:
        """Start here. What the case is, what data exist (per series: span, points, brightness range),
        the stellar context from Gaia, and the claims and hypotheses recorded so far."""
        s = self.store(case)
        c = s.load()
        series = {}
        for survey in s.surveys():
            df = s.series(survey)
            for band, g in df.groupby("band"):
                good = g[g.flag == ""]
                if good.empty:
                    continue
                d = stats.describe(good)
                d = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items() if k != "note"}
                d["n_flagged"] = int((g.flag != "").sum())
                series[f"{good.survey.iloc[0] if len(good) else survey.upper()}:{band}"] = d
        ctx = s.context()
        prov = {k: {"archive": v.get("archive"), "status": v.get("status"), "notes": v.get("notes", [])[:3]}
                for k, v in s.provenance().items()}
        out = {
            "case": c.id, "mode": self.mode, "title": c.title, "status": c.status, "summary": c.summary,
            "target": c.target.model_dump(exclude_none=True) if c.target and self.mode == "open" else "hidden (blind trial)",
            "time_convention": "MJD" if self.mode == "open" else "relative days (day 0 = first observation)",
            "magnitudes": "larger = fainter; TESS series are relative to each sector's median",
            "series": series,
            "gaia_context": ctx.get("gaia"),
            "gaia_variability": ctx.get("gaia_variability"),
            "n_neighbors_within_30_arcsec": len(ctx.get("neighbors", [])),
            "provenance": prov,
            "claims": [cl.model_dump(include={"id", "tag", "text", "calls", "retracted"}, exclude_none=True)
                       for cl in c.claims],
            "hypotheses": [h.model_dump(include={"id", "klass", "status", "confidence", "statement", "supports",
                                                 "conflicts", "would_falsify"}) for h in c.hypotheses],
            "predictions": [p.model_dump(include={"id", "statement", "probability"}) for p in c.predictions],
            "held_out": _held_out_note(s),
            "advice": "Run skeptic_report early. Tag claims honestly: observed (straight from data), computed "
                      "(a tool's output), inferred (reasoning from evidence), speculated (a guess).",
        }
        return self._log(s, "case_overview", {"case": case}, out)

    # -- looking at data ------------------------------------------------------------------------
    def get_lightcurve(self, case: str, series: str, start: float | str | None = None,
                       end: float | str | None = None, bin_days: float = 0.0, max_points: int = 300) -> dict:
        """Points of one series, e.g. series='NEOWISE:W1' or 'AAVSO:V'. Optional time window and
        binning (median per bin_days). Long series are binned automatically to max_points."""
        s = self.store(case)
        df = self._frame(s, series)
        a, b = self._t(start), self._t(end, end=True)
        if a is not None:
            df = df[df.t_mjd >= a]
        if b is not None:
            df = df[df.t_mjd <= b]
        width = bin_days
        b_df = stats.daily_bins(df, width) if width else df
        while len(b_df) > max_points:
            width = max(width * 2, 1.0)
            b_df = stats.daily_bins(df, width)
        cols = [c for c in ("t_mjd", "mag", "err", "n", "n_exp", "observers") if c in b_df]
        pts = b_df[cols].round(4).to_dict(orient="records")
        out = {"series": series, "n_points_raw": int(len(df)), "binned_days": width or None,
               "columns": cols, "points": [[p[c] for c in cols] for p in pts]}
        return self._log(s, "get_lightcurve", dict(case=case, series=series, start=start, end=end,
                                                    bin_days=bin_days, max_points=max_points), out)

    def describe_series(self, case: str, series: str) -> dict:
        """Summary statistics, long-term slope, and the single most significant change in level
        (a changepoint: when, how big, which direction) for one series."""
        s = self.store(case)
        df = self._frame(s, series)
        out = {"series": series, "stats": stats.describe(df), "changepoint": stats.changepoint(df)}
        return self._log(s, "describe_series", dict(case=case, series=series), out)

    def compare_windows(self, case: str, series: str, a_start: float | str, a_end: float | str,
                        b_start: float | str, b_end: float | str) -> dict:
        """Median brightness of a series in window A vs window B, with the significance of the difference."""
        s = self.store(case)
        df = self._frame(s, series)
        wa = stats.window_stat(df, self._t(a_start), self._t(a_end, end=True))
        wb = stats.window_stat(df, self._t(b_start), self._t(b_end, end=True))
        out: dict = {"series": series, "a": wa, "b": wb}
        if wa.get("n") and wb.get("n"):
            d = wb["median"] - wa["median"]
            e = float(np.hypot(wa["err_of_median"], wb["err_of_median"]))
            out["b_minus_a_mag"] = d
            out["significance_sigma"] = abs(d) / e if e > 0 else None
            out["reading"] = "positive = fainter in B"
        return self._log(s, "compare_windows", dict(case=case, series=series, a_start=a_start, a_end=a_end,
                                                     b_start=b_start, b_end=b_end), out)

    def observer_agreement(self, case: str, series: str, baseline_start: float | str, baseline_end: float | str,
                           start: float | str, end: float | str, min_points: int = 3) -> dict:
        """Does every independent observer see the same thing? For each AAVSO observer (or camera) with
        data in both windows: their own baseline median, their faintest and median point in the event
        window, and the depth relative to their own baseline. Observer zero points cancel."""
        s = self.store(case)
        df = self._frame(s, series)
        who = "observer" if "observer" in df else "camera" if "camera" in df else None
        if who is None:
            raise ValueError(f"{series} has no observer or camera column")
        base = self._window(df, baseline_start, baseline_end)
        ev = self._window(df, start, end)
        rows = []
        for obs, g in ev.groupby(who):
            b = base[base[who] == obs]
            if len(g) >= min_points and len(b) >= 5:
                bm = float(np.median(b.mag))
                rows.append({who: str(obs), "n_event": int(len(g)), "n_baseline": int(len(b)), "baseline": round(bm, 3),
                             "depth_faintest": round(float(g.mag.max()) - bm, 3),
                             "depth_median": round(float(np.median(g.mag)) - bm, 3)})
        rows.sort(key=lambda r: -r["n_event"])
        d = np.array([r["depth_faintest"] for r in rows])
        out = {"series": series, "group_by": who, "n_independent": len(rows), "per_source": rows[:25]}
        if len(d):
            out.update(depth_median_over_sources=float(np.median(d)), depth_spread_robust=float(stats.robust_std(d))
                       if len(d) > 2 else None)
        return self._log(s, "observer_agreement", dict(case=case, series=series, baseline_start=baseline_start,
                                                        baseline_end=baseline_end, start=start, end=end,
                                                        min_points=min_points), out)

    def eclipse_period(self, case: str, series: list[str], depth: float = 0.3, p_min: float = 0.2,
                       p_max: float = 300.0) -> dict:
        """Period of short, deep, rare events (eclipses) that Lomb-Scargle misses: find the period at which
        every point more than `depth` mag below its series median falls at one phase, and no quiet point
        does. Combine instruments (e.g. ["ZTF:ZTF_r", "GAIA:G"]) for a long-baseline ephemeris."""
        s = self.store(case)
        dims, quiets, t_all = [], [], []
        series = [series] if isinstance(series, str) else list(series)  # one name is fine; Trial 002 showed a bare string was read letter by letter
        for ser in series:
            df = self._frame(s, ser)
            if df.empty:
                continue
            med = float(np.median(df.mag))
            dims.append(df.t_mjd[df.mag > med + depth].to_numpy())
            quiets.append(df.t_mjd[df.mag < med + 0.05].to_numpy())
            t_all.append(df.t_mjd.to_numpy())
        td, tq = np.concatenate(dims), np.concatenate(quiets)
        if len(td) < 4:
            return {"error": f"only {len(td)} points deeper than {depth} mag"}
        span = float(np.ptp(np.concatenate(t_all)))
        n = int(min(2_000_000, max(20_000, 20 * span * (1 / p_min - 1 / p_max))))
        freqs = np.linspace(1 / p_max, 1 / p_min, n)
        best = (-1.0, None)
        for chunk in np.array_split(freqs, max(1, n // 2000)):
            ph = (td[None, :] * chunk[:, None]) % 1.0
            ang = 2 * np.pi * ph
            mu = (np.arctan2(np.sin(ang).mean(1), np.cos(ang).mean(1)) / (2 * np.pi)) % 1.0
            dd = np.abs((ph - mu[:, None] + 0.5) % 1.0 - 0.5)
            phq = (tq[None, :] * chunk[:, None]) % 1.0
            dq = np.abs((phq - mu[:, None] + 0.5) % 1.0 - 0.5)
            score = (dd < 0.04).mean(1) - 3 * (dq < 0.02).mean(1)
            k = int(np.argmax(score))
            if score[k] > best[0]:
                best = (float(score[k]), float(chunk[k]), float(mu[k]), float((dd[k] < 0.04).mean()), float((dq[k] < 0.02).mean()))
        sc, f, mu, frac, contam = best
        P = 1 / f
        T0 = (np.floor(td.min() / P) + mu) * P
        # Missing-eclipse test: if the true period is k*P, some cycles (by cycle number mod k) are
        # observed flat at the predicted eclipse time. Folding at P/k hides this; counting cycles does not.
        t_q = np.concatenate([tq, td])
        cyc = np.round((t_q - T0) / P).astype(int)
        near = np.abs(t_q - (T0 + cyc * P)) < 0.01 * P
        deep_c = set(np.round((td - T0) / P).astype(int))
        seen = sorted(set(cyc[near]))
        multiples = {}
        for k in range(2, 7):
            res = {}
            for c in seen:
                r = c % k
                res.setdefault(r, [0, 0])
                res[r][0] += 1
                res[r][1] += int(c in deep_c)
            fr = {int(r): round(d / n, 2) for r, (n, d) in res.items() if n >= 3}
            if len(fr) >= 2 and max(fr.values()) > 0.8 and min(fr.values()) < 0.2:
                multiples[k] = fr
        warn = (f"eclipses missing on some cycles: the true period is probably {min(multiples)} x {P:.5f} d "
                f"(deep fraction by cycle mod k: {multiples[min(multiples)]})") if multiples else None
        phases = np.round(np.sort(np.abs(((td - T0) / P + 0.5) % 1 - 0.5)), 4)
        out = {"series": series, "n_dim": int(len(td)), "n_quiet": int(len(tq)), "baseline_days": span,
               "period_days": P, "t0_mjd": float(T0), "frac_dim_within_0.04_phase": frac,
               "frac_quiet_in_core": contam, "score": sc, "resolution_days": P * P / span,
               "dim_phases": phases.tolist()[:60],
               "cycles_sampled_at_eclipse": len(seen), "period_multiple_warning": warn,
               "reading": "score near 1 = every deep point at one phase and none of the quiet ones. Folding can stack a "
                          "primary and a secondary eclipse at P/k: read period_multiple_warning, and fold at the "
                          "multiples before believing P."}
        return self._log(s, "eclipse_period", dict(case=case, series=series, depth=depth, p_min=p_min, p_max=p_max), out)

    def fold(self, case: str, series: str, period: float, t0: float, window_phase: float = 0.012,
             n_bins: int = 50) -> dict:
        """Fold a series on a period: phase-binned medians, primary depth (phase 0) and secondary depth
        (phase 0.5) within +/- window_phase, the faintest bin away from the primary (a secondary at any
        phase, for eccentric orbits), and primary depth on even vs odd cycles (catches period halving)."""
        s = self.store(case)
        df = self._frame(s, series)
        t, m = df.t_mjd.to_numpy(float), df.mag.to_numpy(float)
        cyc = np.round((t - t0) / period).astype(int)
        ph = (t - t0) / period - cyc
        phu = ph % 1.0
        out_mask = (np.abs(ph) > 0.1)
        base = float(np.median(m[out_mask])) if out_mask.any() else float(np.median(m))
        scatter = float(stats.robust_std(m[out_mask]))

        def depth(sel):
            n = int(sel.sum())
            return {"n": n, "median_delta": round(float(np.median(m[sel]) - base), 4) if n else None,
                    "max_delta": round(float(np.max(m[sel]) - base), 4) if n else None,
                    "err_of_median": round(scatter * 1.2533 / np.sqrt(n), 4) if n else None}

        prim = np.abs(ph) < window_phase
        sec = np.abs(phu - 0.5) < window_phase
        edges = np.linspace(0, 1, n_bins + 1)
        bins = []
        for lo, hi in zip(edges[:-1], edges[1:], strict=True):
            sel = (phu >= lo) & (phu < hi)
            bins.append([round(float((lo + hi) / 2), 4), int(sel.sum()),
                         round(float(np.median(m[sel]) - base), 4) if sel.any() else None])
        away = [b for b in bins if b[2] is not None and b[1] >= 5 and 0.08 < b[0] < 0.92]
        worst = max(away, key=lambda b: b[2]) if away else None
        out = {"series": series, "period_days": period, "t0_mjd": t0, "baseline_mag": base, "out_of_eclipse_scatter": scatter,
               "primary": depth(prim), "secondary_at_phase_0.5": depth(sec),
               "faintest_bin_away_from_primary": {"phase": worst[0], "n": worst[1], "delta": worst[2]} if worst else None,
               "primary_even_cycles": depth(prim & (cyc % 2 == 0)), "primary_odd_cycles": depth(prim & (cyc % 2 == 1)),
               "bins": bins}
        return self._log(s, "fold", dict(case=case, series=series, period=period, t0=t0, window_phase=window_phase,
                                         n_bins=n_bins), out)

    def lens_fit(self, case: str, series: list[str], start: float | str, end: float | str, parallax: bool = True,
                 blend: bool = False, baseline_start: float | str | None = None, baseline_end: float | str | None = None) -> dict:
        """Fit a gravitational microlensing event: a point source magnified by a point lens, without and (by default) with
        annual parallax, to one or more series at once (e.g. ["ATLAS:ATLAS_o", "ATLAS:ATLAS_c", "NEOWISE:W1"]). Each series
        is binned per night and turned into flux / its own baseline (median outside [start, end], or over the baseline window).
        Errors include that series' baseline night-to-night scatter and 1% of flux. Returns t0, tE, u0, A_max (and piE, fs),
        95% ranges for t0 and tE from chi-square profiles (not covariance), how well the peak and wings are sampled, and how
        much the parallax model improves on the static one. A static fit much worse than the parallax fit means the light curve
        is asymmetric; a peak with no points means t0 and A_max rest on the wings. Microlensing is achromatic: fit the bands
        together and compare their residuals."""
        series = [series] if isinstance(series, str) else list(series)
        s = self.store(case)
        c = s.load()
        a, b = self._t(start), self._t(end, end=True)
        ts, fs_, es, gs = [], [], [], []
        per = {}
        for ser in series:
            df = stats.daily_bins(self._frame(s, ser), 1.0)
            if self._t(baseline_start) is not None and self._t(baseline_end, end=True) is not None:
                base_df = df[(df.t_mjd >= self._t(baseline_start)) & (df.t_mjd <= self._t(baseline_end, end=True))]
            else:
                base_df = df[(df.t_mjd < a) | (df.t_mjd > b)]
            if len(base_df) < 5:
                raise ValueError(f"{ser}: fewer than 5 baseline nights; give a baseline window")
            m0 = float(np.median(base_df.mag))
            ratio_base = 10 ** (-0.4 * (base_df.mag.to_numpy(float) - m0))
            floor = max(float(stats.robust_std(ratio_base)), 0.005)
            w = df[(df.t_mjd >= a) & (df.t_mjd <= b)]
            if w.empty:
                raise ValueError(f"{ser}: no data between start and end")
            f = 10 ** (-0.4 * (w.mag.to_numpy(float) - m0))
            e = np.sqrt((0.921 * f * w.err.to_numpy(float)) ** 2 + floor**2 + (0.01 * f) ** 2)
            ts.append(w.t_mjd.to_numpy(float))
            fs_.append(f)
            es.append(e)
            gs += [ser] * len(w)
            per[ser] = {"baseline_mag": round(m0, 4), "baseline_scatter_frac": round(floor, 4), "n_nights": int(len(w)),
                        "peak_ratio_observed": round(float(f.max()), 3)}
        t, f, e = np.concatenate(ts), np.concatenate(fs_), np.concatenate(es)
        ra = c.target.ra if c.target else None
        dec = c.target.dec if c.target else None
        out = {"series": per, "n_points": int(len(t))}
        fits = {}
        for name, par in (("static", False), ("parallax", True)) if parallax else (("static", False),):
            prob = lensing.Problem(t, f, e, gs, ra=ra, dec=dec, parallax=par, blend=blend)
            p, chi2 = prob.fit()
            dof = int(len(t) - len(p))
            r = {"t0_mjd": round(float(p[0]), 2), "tE_days": round(float(p[1]), 2), "u0": round(float(p[2]), 4),
                 "A_max": round(float(lensing.magnification(abs(p[2]))), 3), "chi2": round(chi2, 1), "dof": dof}
            if par:
                r.update({"piE_N": round(float(p[3]), 3), "piE_E": round(float(p[4]), 3),
                          "piE": round(float(np.hypot(p[3], p[4])), 3), "t0par_mjd": prob.t0par})
            if blend:
                r["fs"] = {n: round(float(v), 3) for n, v in zip(prob.names, p[prob.nlens:], strict=True)}
            resid = (f - prob.model(p)) / f
            r["mean_residual_by_series"] = {g: round(float(resid[np.asarray(gs) == g].mean()), 4) for g in prob.names}
            fits[name] = (prob, p, chi2, r)
            out[name] = r
        name = "parallax" if parallax else "static"
        prob, p, chi2, r = fits[name]
        t0lo, t0hi, t0open = lensing.profile_range(prob, p, chi2, 0, max(0.6 * p[1], 5.0))
        telo, tehi, teopen = lensing.profile_range(prob, p, chi2, 1, max(0.7 * p[1], 5.0))
        out["ranges_95"] = {"model": name, "t0_mjd": [round(t0lo, 1), round(t0hi, 1)], "tE_days": [round(telo, 1), round(tehi, 1)],
                            "open_ended": bool(t0open or teopen),
                            "note": "profile ranges, chi-square rescaled to 1 per dof; open_ended means the scan hit its edge"}
        cov = lensing.coverage(t, p[0], p[1], p[2])
        out["coverage"] = cov
        warn = []
        if cov["n_peak"] == 0:
            warn.append("no data in the peak: t0 and A_max rest on the wings")
        if cov["n_rise"] < 3:
            warn.append("the rise is barely sampled")
        if parallax and out["static"]["chi2"] - out["parallax"]["chi2"] > 25:
            warn.append(f"the static model is worse by chi2 {out['static']['chi2'] - out['parallax']['chi2']:.0f}: the light curve is "
                        "asymmetric; parallax is one explanation, a binary source (xallarap) or calibration offsets between series are others")
        if r["chi2"] / max(r["dof"], 1) > 3:
            warn.append("chi2/dof > 3: errors underestimated or the model is incomplete")
        out["warnings"] = warn
        return self._log(s, "lens_fit", dict(case=case, series=series, start=start, end=end, parallax=parallax, blend=blend,
                                             baseline_start=baseline_start, baseline_end=baseline_end), out)

    def periodogram(self, case: str, series: str, min_period: float = 0.5, max_period: float | None = None,
                    start: float | str | None = None, end: float | str | None = None) -> dict:
        """Lomb-Scargle periodogram with the survey's spectral window, flagging peaks that match
        Earth/spacecraft rhythms (day, lunar month, TESS orbit, year) or window aliases."""
        s = self.store(case)
        out = periodogram.periodogram(self._window(self._frame(s, series), start, end), min_period, max_period)
        return self._log(s, "periodogram", dict(case=case, series=series, min_period=min_period,
                                                 max_period=max_period, start=start, end=end), out)

    def sector_replication(self, case: str, series: str = "TESS", min_period: float = 0.2,
                           max_period: float = 13.0, fap: float = 1e-6, tolerance: float = 0.05) -> dict:
        """Does a periodic signal reproduce in independent sectors? Sectors (cameras) are ordered in time;
        odd ones are the discovery half, even ones the confirmation half. A period found in >= 2 discovery
        sectors (Lomb-Scargle peak, false-alarm probability < fap, within tolerance of P, P/2 or 2P) is
        reproduced if >= 2 confirmation sectors show it too. Independent sectors are fresh data: in
        Project Frontier (E7, E10) this separated real rotators from in-sample flukes."""
        from astropy.timeseries import LombScargle
        s = self.store(case)
        df = self._frame(s, series)
        secs = []
        for cam, g in df.groupby("camera") if "camera" in df else []:
            g = g[np.isfinite(g.mag)]
            if len(g) < 300:
                continue
            t, y = g.t_mjd.to_numpy(), g.mag.to_numpy()
            ls = LombScargle(t, y)
            f, pw = ls.autopower(minimum_frequency=1 / max_period, maximum_frequency=1 / min_period, samples_per_peak=10)
            i = int(np.argmax(pw))
            secs.append({"sector": str(cam), "t_mid": float(np.median(t)), "period": float(1 / f[i]),
                         "fap": float(ls.false_alarm_probability(pw[i]))})
        secs.sort(key=lambda x: x["t_mid"])

        def match(p, q):
            return any(abs(p / (q * m) - 1) < tolerance for m in (1.0, 0.5, 2.0))
        disc, conf = secs[0::2], secs[1::2]
        sig = [x for x in disc if x["fap"] < fap]
        best = max(sig, key=lambda x: sum(match(o["period"], x["period"]) for o in sig), default=None)
        n_disc = sum(match(o["period"], best["period"]) for o in sig) if best else 0
        n_conf = sum(x["fap"] < fap and match(x["period"], best["period"]) for x in conf) if best else 0
        verdict = ("too few sectors" if len(secs) < 4 else "no candidate" if n_disc < 2
                   else "reproduced" if n_conf >= 2 else "not reproduced")
        out = {"verdict": verdict, "period": best["period"] if best and n_disc >= 2 else None,
               "discovery_sectors_agreeing": n_disc, "confirmation_sectors_agreeing": n_conf,
               "sectors": [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in x.items()} for x in secs]}
        return self._log(s, "sector_replication", dict(case=case, series=series, min_period=min_period,
                                                       max_period=max_period, fap=fap, tolerance=tolerance), out)

    def replication_check(self, case: str, period: float) -> dict:
        """The replication gate's fixed test. Does a period you found recur in TESS sectors you have never seen?

        Up to 8 later TESS sectors are held out when a case is opened (investigators see the first 8). The check
        computes a Lomb-Scargle periodogram (0.2-13 d) of each held-out sector and passes if the peak matches period,
        period/2 or 2 x period within 5% at false-alarm probability < 1e-6 in at least half of them (and at least 2).
        It answers only passed or failed, and each case allows 3 checks, so the held-out data cannot be searched.
        Cases without held-out sectors fall back to the visible sectors (labelled in-sample: weaker evidence).
        A periodic hypothesis (rotation_spots, pulsation) above confidence 0.2 needs a passed check at its period.
        Why: enough looking turns up chance patterns, so a period found in data you have searched is only a candidate.
        In a controlled test on pure noise, a fixed test on untouched data left 1-3 false findings in 36 datasets."""
        s = self.store(case)
        period = float(period)
        used = sum(e["tool"] == "replication_check" and e.get("result_verdict") in ("passed", "failed") for e in s.ledger())
        out = replication_test(s, period)
        extra = None
        if out["verdict"] in ("passed", "failed"):
            if used >= REPLICATION_BUDGET:
                raise ValueError(f"replication budget used ({REPLICATION_BUDGET} checks per case): the held-out data "
                                 "cannot be queried further. Record unconfirmed periods at confidence <= 0.2.")
            out["budget_left"] = REPLICATION_BUDGET - used - 1
            extra = {"result_verdict": out["verdict"]}
        cid = s.log_call("replication_check", {"period": period}, out, self.author, extra=extra)
        return {"call_id": cid, **out}

    def find_excursions(self, case: str, series: str, baseline_days: float = 300.0, k_sigma: float = 4.0,
                        min_depth: float = 0.05, start: float | str | None = None,
                        end: float | str | None = None) -> dict:
        """Find dips (fainter) and brightenings against a running baseline: start, end, depth,
        ingress/egress durations, asymmetry, and whether the start or end fell in a data gap.
        Restrict to a window (start/end) to get a local noise level, e.g. for quiet years."""
        s = self.store(case)
        df = self._window(self._frame(s, series), start, end)
        bin_days = 0.02 if df.survey.iloc[0] == "TESS" else 1.0
        out = excursions.excursions(df, baseline_days, k_sigma, min_depth, bin_days=bin_days)
        return self._log(s, "find_excursions", dict(case=case, series=series, baseline_days=baseline_days,
                                                     k_sigma=k_sigma, min_depth=min_depth, start=start, end=end), out)

    def cross_band(self, case: str, series_a: str, series_b: str, tolerance_days: float = 5.0,
                   start: float | str | None = None, end: float | str | None = None) -> dict:
        """How series A changes when series B changes (near-simultaneous pairs): correlation and
        slope dA/dB, with the interstellar-dust expectation for comparison."""
        s = self.store(case)
        a = self._window(self._frame(s, series_a), start, end)
        b = self._window(self._frame(s, series_b), start, end)
        out = color.cross_band(a, b, series_a.split(":")[-1], series_b.split(":")[-1], tolerance_days)
        return self._log(s, "cross_band", dict(case=case, series_a=series_a, series_b=series_b,
                                                tolerance_days=tolerance_days, start=start, end=end), out)

    def wise_color(self, case: str) -> dict:
        """NEOWISE W1-W2 colour per visit and whether it tracks W1 brightness (warm dust signature)."""
        s = self.store(case)
        df = s.series("neowise")
        out = color.wise_color(df[df.flag == ""])
        return self._log(s, "wise_color", dict(case=case), out)

    def ir_excess(self, case: str, baseline_start: float | str, baseline_end: float | str,
                  start: float | str, end: float | str) -> dict:
        """Infrared excess in NEOWISE over a baseline (photosphere) epoch: excess flux in each band as a
        fraction of the star, and the blackbody temperature of the excess from its W1/W2 ratio."""
        s = self.store(case)
        df = s.series("neowise")
        out = color.ir_excess(df[df.flag == ""], (self._t(baseline_start), self._t(baseline_end, end=True)),
                              (self._t(start), self._t(end, end=True)))
        return self._log(s, "ir_excess", dict(case=case, baseline_start=baseline_start, baseline_end=baseline_end,
                                               start=start, end=end), out)

    def neighbors(self, case: str, radius_arcsec: float = 30.0) -> dict:
        """Gaia DR3 sources near the target: separation, brightness difference, and fraction of the
        target's flux. In blind mode, identities are removed."""
        s = self.store(case)
        nbs = [n for n in s.context().get("neighbors", []) if n["sep_arcsec"] <= radius_arcsec]
        out = {"radius_arcsec": radius_arcsec, "neighbors": nbs,
               "beams_arcsec": {"WISE W1": 6.1, "ASAS-SN": 16, "TESS pixel": 21, "AAVSO CCD": "~3-5"}}
        return self._log(s, "neighbors", dict(case=case, radius_arcsec=radius_arcsec), out)

    def skeptic_report(self, case: str) -> dict:
        """Run the Skeptic: deterministic checks for blends, saturation, quality cuts, single-observer
        data, survey-rhythm aliases, unobserved onsets, TESS spacecraft systematics and more."""
        s = self.store(case)
        out = _skeptic.run(s)
        return self._log(s, "skeptic_report", dict(case=case), out)

    # -- recording the argument ------------------------------------------------------------------
    def add_claim(self, case: str, text: str, tag: str, calls: list[str] | None = None) -> dict:
        """Record a claim. tag must be observed | computed | inferred | speculated. Cite the call_id(s)
        of the tool results it rests on (computed and observed claims without calls are weak)."""
        s = self.store(case)
        c = s.load()
        known = {e["id"] for e in s.ledger()}
        missing = [k for k in calls or [] if k not in known]
        if missing:
            raise ValueError(f"unknown call ids {missing}; cite call_id values returned by tools")
        claim = Claim(id=c.next_id("C", c.claims), text=text, tag=tag, calls=calls or [], author=self.author)
        c.claims.append(claim)
        s.save(c)
        warn = "computed/observed claim cites no tool call" if tag in ("computed", "observed") and not calls else None
        return self._log(s, "add_claim", dict(case=case, id=claim.id, tag=tag),
                         {"claim": claim.id, **({"warning": warn} if warn else {})})

    def retract_claim(self, case: str, claim: str, reason: str) -> dict:
        """Retract a claim you no longer stand behind (a mistake, a probe, a superseded number). It stays in
        the record, struck through, with your reason. Nothing in Oddsky is silently deleted."""
        s = self.store(case)
        c = s.load()
        cl = next((x for x in c.claims if x.id == claim), None)
        if cl is None:
            raise ValueError(f"no claim {claim}")
        cl.retracted = reason or "retracted"
        s.save(c)
        return self._log(s, "retract_claim", dict(case=case, claim=claim, reason=reason), {"ok": True})

    def add_hypothesis(self, case: str, klass: str, statement: str, supports: list[str] | None = None,
                       conflicts: list[str] | None = None, would_falsify: str = "",
                       confidence: float | None = None, skeptic_override: str = "", period: float | None = None) -> dict:
        """Propose an explanation. klass from list_classes(). List claim ids that support it and that are
        in tension with it, and say what observation would falsify it.

        Skeptic gate: while the Skeptic reports a hard failure (status "fail"), an astrophysical class
        with confidence above 0.2 is refused unless skeptic_override explains why the failure does not
        apply. In blind trials (Project Frontier E7), investigators overrode Skeptic failures on planted
        spacecraft-systematics dips in 4 of 8 runs; the gate would have stopped all 8.

        Replication gate: a periodic class (rotation_spots, pulsation) above confidence 0.2 needs period (days) and a
        passed replication_check at that period (or half/double it). There is no override: the check is the decision.
        The gate applies only where it can test: cases with TESS data, periods within TESS's 0.2-13 d reach."""
        if klass not in CLASSES:
            raise ValueError(f"klass must be one of {list(CLASSES)}")
        s = self.store(case)
        if klass not in NON_ASTRO and (confidence is None or confidence > GATE_CONFIDENCE):
            fails = [f"{ch.get('id')}: {ch.get('title')}" for ch in _skeptic.run(s).get("checks", []) if ch.get("status") == "fail"]
            if fails and not skeptic_override.strip():
                raise ValueError("the Skeptic reports hard failures " + "; ".join(fails) + f". An astrophysical "
                                 f"hypothesis above confidence {GATE_CONFIDENCE} needs skeptic_override='<why these do not "
                                 "explain the signal>', or record the artifact class instead.")
        gate = None
        if klass in PERIODIC_CLASSES and (confidence is None or confidence > GATE_CONFIDENCE):
            gate = _replication_gate(s, period)
        c = s.load()
        ids = {cl.id for cl in c.claims}
        bad = [x for x in (supports or []) + (conflicts or []) if x not in ids]
        if bad:
            raise ValueError(f"unknown claim ids {bad}")
        both = set(supports or []) & set(conflicts or [])
        if both:
            raise ValueError(f"claims {sorted(both)} listed as both support and conflict; pick one")
        h = Hypothesis(id=c.next_id("H", c.hypotheses), klass=klass, statement=statement, supports=supports or [],
                       conflicts=conflicts or [], would_falsify=would_falsify, confidence=confidence,
                       period=float(period) if period is not None else None, author=self.author)
        c.hypotheses.append(h)
        s.save(c)
        params = dict(case=case, id=h.id, klass=klass)
        if skeptic_override.strip():
            params["skeptic_override"] = skeptic_override.strip()
        if period is not None:
            params["period"] = float(period)
        if gate:
            params["replication"] = gate
        return self._log(s, "add_hypothesis", params, {"hypothesis": h.id})

    def update_hypothesis(self, case: str, hypothesis: str, status: str, confidence: float | None = None,
                          reason: str = "") -> dict:
        """Change a hypothesis's status (live | favored | disfavored | rejected) and confidence, with a reason."""
        s = self.store(case)
        c = s.load()
        h = next((h for h in c.hypotheses if h.id == hypothesis), None)
        if h is None:
            raise ValueError(f"no hypothesis {hypothesis}")
        if status not in get_args(HypStatus):
            raise ValueError(f"status must be one of {get_args(HypStatus)}, not {status!r}")
        h.status = status
        if confidence is not None:
            h.confidence = confidence
        s.save(c)
        return self._log(s, "update_hypothesis", dict(case=case, hypothesis=hypothesis, status=status,
                                                       confidence=confidence, reason=reason), {"ok": True})

    def register_prediction(self, case: str, statement: str, probability: float, series: str,
                            start: float | str, end: float | str, op: str, value: float,
                            statistic: str = "median", baseline_start: float | str | None = None,
                            baseline_end: float | str | None = None, hypothesis: str | None = None,
                            resolve_by: str | None = None) -> dict:
        """Register a falsifiable, machine-checkable prediction. Example: 'the median of AAVSO:V between
        start and end will be more than 0.3 mag fainter (op '>', value 0.3) than its median over the
        baseline window'. Without a baseline, value is an absolute magnitude. probability = your stated
        chance the check comes out true. The time it was made is fixed by the ledger and git."""
        s = self.store(case)
        c = s.load()
        base = None
        if baseline_start is not None and baseline_end is not None:
            base = (self._t(baseline_start), self._t(baseline_end, end=True))
        chk = Check(series=series, start=self._t(start), end=self._t(end, end=True), statistic=statistic, baseline=base,
                    op=op, value=value)
        try:
            self._frame(s, series)  # validate the series exists
        except FileNotFoundError:
            # A prediction about data the archive has not released yet (e.g. Gaia DR4 epoch photometry) is allowed
            # for archives the grader can fetch; it stays pending until the data exist.
            if series.partition(":")[0].strip().lower() not in SURVEY_FILES:
                raise
        p = Prediction(id=c.next_id("P", c.predictions), hypothesis=hypothesis, statement=statement, check=chk,
                       probability=probability, resolve_by=resolve_by, author=self.author)
        c.predictions.append(p)
        s.save(c)
        return self._log(s, "register_prediction", dict(case=case, id=p.id, check=chk.model_dump()),
                         {"prediction": p.id, "check": chk.model_dump()})

    def check_prediction(self, case: str, prediction: str, dry_run: bool = False) -> dict:
        """Grade a registered prediction against the data now in the case. Predictions whose window has
        not closed yet are reported as pending and not graded. dry_run=True never writes. (Not
        available in blind trials, where the future is held back.)"""
        if self.mode == "blind":
            raise PermissionError("blind mode: predictions are graded after the trial, against held-back data")
        s = self.store(case)
        c = s.load()
        p = next((p for p in c.predictions if p.id == prediction), None)
        if p is None or p.check is None:
            raise ValueError(f"no machine-checkable prediction {prediction}")
        frame = self._frame(s, p.check.series, grading=True)
        if frame.empty or (frame.t_mjd.max() < p.check.end and not self._release_covers(s, p.check)):
            last = float(frame.t_mjd.max()) if len(frame) else None
            return {"prediction": prediction, "outcome": "pending",
                    "note": f"window closes at MJD {p.check.end:.1f}; latest data MJD {last}"}
        res = evaluate(p.check, lambda ser: self._frame(s, ser, grading=True))
        if dry_run:
            return {"prediction": prediction, "dry_run": True, **res.model_dump()}
        p.resolution = res
        s.save(c)
        return self._log(s, "check_prediction", dict(case=case, prediction=prediction),
                         p.resolution.model_dump())

    @staticmethod
    def _release_covers(store: CaseStore, check: Check) -> bool:
        """True when the data are a catalogue release that ends inside the last day of the window, so that no later point
        will ever come from that release. A window given as a date runs to the end of that UT day (MJD xxxxx.99999);
        Gaia DR4 stops at 22:00 UTC on 20 January 2020 (MJD 58868.92), so a prediction "up to 2020-01-20" would otherwise
        wait for a transit that the release cannot contain and stay pending for ever. Windows that end later (the
        2022-23 ones that wait for DR5) are not covered and stay pending."""
        if check.series.partition(":")[0].strip().lower() != "gaia":
            return False
        from .dr4day.config import PRESETS

        used = (store.provenance().get("gaia_epoch") or {}).get("query", {}).get("release_used")
        end = next((r.epoch_end_mjd for r in PRESETS.values() if r.name == used), None)
        return end is not None and check.end <= end + 1.0

    # -- open-mode only ---------------------------------------------------------------------------
    def open_case(self, name: str, title: str | None = None, fetch_data: bool = True) -> dict:
        """Open a new case on any star by name (SIMBAD/AAVSO resolvable) and fetch its data from
        Gaia, NEOWISE, AAVSO, ZTF, ASAS-SN and TESS. Takes a minute or two."""
        self._open_only()
        from .fetch import fetch, open_case

        s = open_case(name, title)
        rep = fetch(s) if fetch_data else {}
        return {"case": s.path.name, "fetched": rep}

    def literature(self, case: str) -> dict:
        """Recent papers mentioning the target (SIMBAD bibliography). Open mode only. Read them after
        forming your own view, not before, if you want your investigation to count as independent."""
        self._open_only()
        from .data import simbad

        s = self.store(case)
        c = s.load()
        refs = simbad.bibliography(c.target.name) if c.target else []
        if not refs and c.target:
            for a in c.target.aliases[:3]:
                refs = simbad.bibliography(a)
                if refs:
                    break
        return self._log(s, "literature", dict(case=case), {"references": refs})

    def prior_art(self, ra: float | None = None, dec: float | None = None, radius_arcsec: float = 5.0,
                  topics: list[str] | None = None, case: str | None = None, max_papers: int = 25,
                  epoch: float | None = None) -> dict:
        """Literature and catalogue check (the Librarian): is it already known? For a sky position (ra, dec in degrees; or give a case to use its target), look up
        the objects in SIMBAD and NED, merge the papers SIMBAD and ADS attach to them, ask the big catalogues (VSX, VarWISE,
        Milliquas, WISE AGN) and check the shelves of published samples. verdict: unlisted (no object anywhere) |
        catalogued (an object, but no paper title matches the topics; not evidence that nothing is published) | mentioned
        (titles match, but only in papers that list more than 500 objects) | studied (a title matches in a paper about the
        object, a shelf holds it, SIMBAD types it as a transient, or a catalogue of variables lists it: read those before
        calling anything new). An AGN-catalogue entry is reported and does not change the verdict. complete = false means a
        source could not be queried, or ADS held more papers than were read, and the verdict is not final. topics:
        transient, dimming, infrared_excess, binary (default all). epoch: the date of the position as a decimal year
        (2010.5 for AllWISE); give it for anything that may be a nearby star, so that SIMBAD's stars are moved to that date
        by their proper motion (default: no motion). Open mode only. Logged to the ledger when a case is given."""
        self._open_only()
        from . import librarian

        s = self.store(case) if case else None
        if ra is None or dec is None:
            if s is None:
                raise ValueError("give ra and dec in degrees, or a case to use its target position")
            t = s.load().target
            if t is None or t.ra is None or t.dec is None:
                raise ValueError("case has no target coordinates")
            ra, dec = t.ra, t.dec
        out = librarian.prior_art(ra, dec, radius_arcsec, topics, epoch=epoch)
        out["topical_papers"] = out["topical_papers"][:max_papers]  # n_topical keeps the full count
        if s is None:
            return out
        return self._log(s, "prior_art", dict(case=case, ra=ra, dec=dec, radius_arcsec=radius_arcsec, topics=topics,
                                              max_papers=max_papers, epoch=epoch), out)

    def dark_events(self, kind: str | None = None, ra: float | None = None, dec: float | None = None,
                    radius_deg: float = 1.0, unexplained_only: bool = False, limit: int = 50) -> dict:
        """The catalogue of hunt H-0028: stars that went almost completely dark (10% of their normal light or less) in
        Gaia DR4's per-transit photometry (2014-07 to 2020-01) and that a survey outside Gaia (ZTF or ATLAS) also saw
        dark. Every row is one event: Gaia DR4 source id, position, G, colour, depth (fraction of normal light), first
        and last dark date (MJD), duration bounds in days, whether it had ended when DR4 stops (closed), its class
        from catalogues (R CrB, cataclysmic variable in a low state, young star, long-period variable, eclipsing
        binary, ... or unexplained), who confirmed it, and which systems had recorded the star. Filter by kind (a
        substring of the class, e.g. "cataclysmic"), by cone (ra, dec, radius_deg), or unexplained_only. The reply
        also carries the search's limits: read `caveats` before using a count. Not a case tool: needs no case.
        Open mode only."""
        self._open_only()
        import json
        from importlib import resources

        base = resources.files("oddsky") / "catalogues"
        df = pd.read_csv(base / "h0028_dark_events.csv")
        meta = json.loads((base / "h0028_dark_events.json").read_text())
        total = len(df)
        if kind:
            df = df[df["class"].str.contains(kind, case=False, regex=False)]
        if unexplained_only:
            df = df[df["class"].str.contains("unexplained|not catalogued")]
        if ra is not None and dec is not None:
            sep = np.degrees(np.arccos(np.clip(
                np.sin(np.radians(dec)) * np.sin(np.radians(df.dec)) + np.cos(np.radians(dec)) * np.cos(np.radians(df.dec))
                * np.cos(np.radians(df.ra - ra)), -1, 1)))
            df = df.assign(sep_deg=sep.round(4))[sep <= radius_deg].sort_values("sep_deg")
        rows = json.loads(df.head(int(limit)).to_json(orient="records", double_precision=6))
        for r in rows:
            r["source_id"] = str(r["source_id"])      # 19 digits: a JSON number would be rounded
        return {"hunt": "H-0028", "events_in_catalogue": total, "matched": int(len(df)), "returned": len(rows), "events": rows, **meta}

    def period_audit(self, name: str | None = None, ra: float | None = None, dec: float | None = None,
                     radius_arcsec: float = 10.0, verdict: str | None = None, family: str | None = None,
                     limit: int = 25) -> dict:
        """Hunt H-0029: Gaia DR4's verdict on the period that AAVSO's Variable Star Index (VSX) gives for a star.
        Every VSX entry with a period (4.8 million) was matched to its Gaia DR4 source and tested against Gaia's
        66 months of space photometry (2014-07 to 2020-01). Verdicts: CONFIRMED (DR4 sees the period; `period_dr4`
        is DR4's value with its error), CONFIRMED_SECONDARY (seen beside a stronger DR4 period), CONTRADICTED (DR4 has
        a strong period of its own, `period_proposed`, and nothing at the catalogued one; `daily_alias` = j when the
        two differ by j cycles per day, the classic ground-based alias), MISIDENTIFIED (the catalogued period is on a
        DR4 neighbour within 5 arcsec, `neigh_source_id`: VSX points at the wrong star), NOT_SEEN (a large catalogued
        amplitude, and no variation at all), ALIAS / INSTRUMENTAL (disagreements explained by Gaia's own sampling),
        INCONCLUSIVE, UNTESTABLE. Look up by VSX name (e.g. "LINEAR 7526955", spacing and case ignored) or by cone
        (ra, dec in degrees, radius_arcsec); or list entries by verdict and family (the survey that named the star:
        ogle, ztf, asassn, catalina, asas, kepler, linear, gaia_dr3, other, ...). Only coherent types (eclipsing
        binaries, RR Lyrae, Cepheids, delta Scuti, ...) are ever reported as contradicted; spotted rotators and
        semi-regulars need not keep a period for 66 months. Read `method` (the measured error rates of the test
        itself) and `caveats` before quoting a verdict. Not a case tool: needs no case. Open mode only."""
        self._open_only()
        import json
        from importlib import resources

        import pyarrow.parquet as pq

        base = resources.files("oddsky") / "catalogues"
        meta = json.loads((base / "h0029_period_audit.json").read_text())
        path, scope = _h0029_table(base)
        total = pq.ParquetFile(path).metadata.num_rows
        filters = []
        if name:
            filters.append(("name_key", "=", "".join(name.split()).upper()))
        if ra is not None and dec is not None:
            r = radius_arcsec / 3600
            filters += [("dec", ">=", dec - r), ("dec", "<=", dec + r)]
        if verdict:
            filters.append(("verdict", "=", verdict.upper()))
        if family:
            filters.append(("family", "=", family.lower()))
        df = _h0029_query(path, filters)
        if ra is not None and dec is not None and len(df):
            sep = np.degrees(np.arccos(np.clip(
                np.sin(np.radians(dec)) * np.sin(np.radians(df.dec)) + np.cos(np.radians(dec)) * np.cos(np.radians(df.dec))
                * np.cos(np.radians(df.ra - ra)), -1, 1))) * 3600
            df = df.assign(sep_arcsec=sep.round(2))[sep <= radius_arcsec].sort_values("sep_arcsec")
        df = df.drop(columns=["name_key"], errors="ignore")
        rows = json.loads(df.head(int(limit)).to_json(orient="records", double_precision=8))
        for row in rows:
            if row.get("source_id") is not None:
                row["source_id"] = str(row["source_id"])      # 19 digits: a JSON number would be rounded
            nb = row.get("neigh_source_id")
            row["neigh_source_id"] = str(nb) if nb not in (None, -1, "-1") else None
        out = {"hunt": "H-0029", "table": scope, "entries_in_table": total, "matched": int(len(df)),
               "returned": len(rows), "entries": rows, **meta}
        if not len(df) and scope == "corrections":
            out["note"] = ("Not in the corrections table (coherent entries that DR4 contradicts, misidentifies or does not "
                           "see). Every other entry is in the full table: " + meta.get("full_table_url", "see the hunt page"))
        return out

    def _open_only(self):
        if self.mode != "open":
            raise PermissionError("not available in blind mode")


def evaluate(check: Check, frame: Callable[[str], pd.DataFrame]):
    """Grade a Check against data. Shared by check_prediction and trial scoring."""
    from .case.model import Resolution

    df = frame(check.series)
    win = df[(df.t_mjd >= check.start) & (df.t_mjd <= check.end)]
    w = win.mag.to_numpy(float)
    if len(w) < 3:
        return Resolution(outcome="unresolvable", n_points=int(len(w)), note="fewer than 3 points in the window")
    # Extremes use nightly medians: robust to a single bad point, but a one-night outburst still counts.
    # (Grader v1 used the 2nd/98th percentile of all points, which let dense quiescent sampling hide short
    # outbursts. Changed after Trial 001; both gradings are published.)
    nightly = stats.daily_bins(win, 1.0).mag.to_numpy(float)
    val = {"median": np.median(w), "faintest": nightly.max(), "brightest": nightly.min(),
           "amplitude": nightly.max() - nightly.min()}[check.statistic]
    note = f"{check.statistic} over window = {val:.3f} ({len(w)} points, {len(nightly)} nights)"
    if check.baseline:
        bw = df[(df.t_mjd >= check.baseline[0]) & (df.t_mjd <= check.baseline[1])].mag.to_numpy(float)
        if len(bw) < 3:
            return Resolution(outcome="unresolvable", n_points=int(len(w)), note="fewer than 3 points in the baseline")
        if check.statistic != "amplitude":
            val = val - np.median(bw)
            note += f"; minus baseline median {np.median(bw):.3f}"
    ok = val > check.value if check.op == ">" else val < check.value
    return Resolution(outcome="true" if ok else "false", observed=float(val), n_points=int(len(w)), note=note)


OPEN_TOOLS = ["list_cases", "list_classes", "case_overview", "get_lightcurve", "describe_series", "compare_windows",
              "observer_agreement", "eclipse_period", "fold", "lens_fit", "periodogram", "sector_replication", "replication_check", "find_excursions", "cross_band", "wise_color", "ir_excess", "neighbors",
              "skeptic_report", "add_claim", "retract_claim", "add_hypothesis", "update_hypothesis", "register_prediction", "check_prediction",
              "open_case", "literature", "prior_art", "dark_events", "period_audit"]
NON_ASTRO = {"normal", "artifact_instrumental", "artifact_blend"}
GATE_CONFIDENCE = 0.2
PERIODIC_CLASSES = {"rotation_spots", "pulsation"}
REPLICATION_BUDGET = 3
TESS_RANGE = (0.2, 13.0)
REP_FAP, REP_TOL = 1e-6, 0.05


H0029_FULL = "catalogues/h0029_period_audit.parquet"   # in ODDSKY_BUCKET when the hosted service has one
_H0029: dict = {}


def _h0029_table(base) -> tuple[str, str]:
    """Path and scope of H-0029's per-entry table: the full one (every judged VSX entry) where the hosted service's
    bucket has it, or a local copy named by ODDSKY_H0029_TABLE; otherwise the packaged corrections table. The file is
    queried with filters, never loaded whole (it is sorted by dec, so a cone reads a few row groups)."""
    if "path" not in _H0029:
        import os

        local = os.environ.get("ODDSKY_H0029_TABLE")
        bucket = os.environ.get("ODDSKY_BUCKET")
        path, scope = str(base / "h0029_corrections.parquet"), "corrections"
        try:
            if not local and bucket:
                from google.cloud import storage

                local = os.path.join(os.environ.get("ODDSKY_CACHE", "/tmp"), "h0029_period_audit.parquet")
                if not os.path.exists(local):
                    os.makedirs(os.path.dirname(local), exist_ok=True)
                    storage.Client().bucket(bucket).blob(H0029_FULL).download_to_filename(local + ".part")
                    os.replace(local + ".part", local)
            if local and os.path.exists(local):
                path, scope = local, "all"
        except Exception:  # noqa: BLE001  (the packaged corrections still answer)
            pass
        _H0029.update(path=path, scope=scope)
    return _H0029["path"], _H0029["scope"]


def _h0029_query(path: str, filters: list[tuple]) -> pd.DataFrame:
    """Rows of a parquet table that pass every (column, op, value) filter, read one row group at a time: first only
    the filtered columns, then the whole row group where something matched. Row groups whose statistics rule a range
    filter out are skipped (the tables are sorted by dec). Memory stays at one row group of a 4.8 M-row table."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    pf = pq.ParquetFile(path)
    names = pf.schema_arrow.names
    cols = sorted({c for c, _, _ in filters})
    ops = {"=": pc.equal, ">=": pc.greater_equal, "<=": pc.less_equal}
    out = []
    for i in range(pf.num_row_groups):
        md = pf.metadata.row_group(i)
        skip = False
        for c, op, v in filters:
            st = md.column(names.index(c)).statistics
            if op in (">=", "<=") and st is not None and st.has_min_max:
                if (op == ">=" and st.max < v) or (op == "<=" and st.min > v):
                    skip = True
        if skip:
            continue
        if cols:
            t = pf.read_row_group(i, columns=cols)
            mask = None
            for c, op, v in filters:
                m = ops[op](t.column(c), v)
                mask = m if mask is None else pc.and_(mask, m)
            if not pc.any(mask).as_py():
                continue
            out.append(pf.read_row_group(i).filter(mask))
        else:
            out.append(pf.read_row_group(i))
    return pa.concat_tables(out).to_pandas() if out else pf.schema_arrow.empty_table().to_pandas()


def _period_matches(p: float, q: float, tol: float = REP_TOL) -> bool:
    return any(abs(p / (q * m) - 1) < tol for m in (1.0, 0.5, 2.0))


def _sector_peaks(df: pd.DataFrame) -> list[tuple[float, float]]:
    """(peak period, false-alarm probability) per TESS sector with >= 300 usable points, 0.2-13 d."""
    from astropy.timeseries import LombScargle
    out = []
    for _cam, g in df.groupby("camera") if "camera" in df else []:
        g = g[(g.flag == "") & np.isfinite(g.mag)]
        if len(g) < 300:
            continue
        ls = LombScargle(g.t_mjd.to_numpy(), g.mag.to_numpy())
        f, pw = ls.autopower(minimum_frequency=1 / TESS_RANGE[1], maximum_frequency=1 / TESS_RANGE[0], samples_per_peak=10)
        i = int(np.argmax(pw))
        out.append((float(1 / f[i]), float(ls.false_alarm_probability(pw[i]))))
    return out


def replication_test(store: CaseStore, period: float) -> dict:
    """The fixed test behind replication_check (pure: no ledger, no budget). Held-out sectors if there are >= 2,
    otherwise the visible sectors (in-sample)."""
    if not TESS_RANGE[0] <= period <= TESS_RANGE[1]:
        return {"verdict": "untestable", "reason": f"period outside TESS's {TESS_RANGE[0]}-{TESS_RANGE[1]} d reach"}
    held = store.series("tess_holdout") if "tess_holdout" in store.surveys(include_hidden=True) else None
    peaks = _sector_peaks(held) if held is not None else []
    data = "held-out sectors (never shown to investigators)"
    if len(peaks) < 2:
        if "tess" not in store.surveys():
            return {"verdict": "untestable", "reason": "no TESS data"}
        peaks = _sector_peaks(store.series("tess"))
        data = "visible sectors (in-sample: no held-out data in this case; weaker evidence)"
        if len(peaks) < 4:
            return {"verdict": "untestable", "reason": f"only {len(peaks)} usable TESS sectors"}
    k = sum(fap < REP_FAP and _period_matches(p, period) for p, fap in peaks)
    passed = k >= max(2, -(-len(peaks) // 2))
    return {"verdict": "passed" if passed else "failed", "period": period, "data": data, "sectors": len(peaks)}


def _replication_gate(store: CaseStore, period: float | None) -> dict:
    """The gate applies where its fixed test can run: cases with TESS data. Elsewhere (e.g. a Mira with only AAVSO
    data) it is recorded as not applied, so the class can still be chosen on the evidence there is."""
    if not ({"tess", "tess_holdout"} & set(store.surveys(include_hidden=True))):
        return {"gate": "not applied", "reason": "no TESS data to test a period against"}
    if period is None:
        raise ValueError("a periodic hypothesis above confidence 0.2 needs period=<days> and a passed "
                         "replication_check at that period. Unconfirmed periods can be recorded at confidence <= 0.2.")
    period = float(period)
    if not TESS_RANGE[0] <= period <= TESS_RANGE[1]:
        return {"gate": "not applied", "reason": f"period outside TESS's {TESS_RANGE[0]}-{TESS_RANGE[1]} d reach"}
    for e in reversed(store.ledger()):
        if e["tool"] == "replication_check" and e.get("result_verdict") == "passed" \
                and _period_matches(float(e["args"]["period"]), period):
            return {"gate": "passed", "check": e["id"]}
    raise ValueError(f"no passed replication_check at period {period} d (or half/double it). Run "
                     "replication_check(case, period): it tests the period on TESS sectors you have not seen. "
                     "Unconfirmed periods can be recorded at confidence <= 0.2.")


def _held_out_note(store: CaseStore) -> dict | None:
    if "tess_holdout" not in store.surveys(include_hidden=True):
        return None
    n = len({c for c in store.series("tess_holdout").camera.unique()})
    return {"TESS": f"{n} later sectors held out as confirmation data; test a period with replication_check "
                    f"(budget {REPLICATION_BUDGET} per case)"}

BLIND_TOOLS = [t for t in OPEN_TOOLS if t not in ("check_prediction", "open_case", "literature", "prior_art", "dark_events",
                                                  "period_audit")]


def available(mode: str) -> list[str]:
    return BLIND_TOOLS if mode == "blind" else OPEN_TOOLS
