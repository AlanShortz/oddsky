"""H-0028 step 14: how often? The rate of dark events per star per year, from the events ZTF could judge.

    python hunts/H-0028/scripts/14_rate.py RUN_DIR VET_DIR

Why ZTF only. After the planted stars were removed, chance explains about half of the events that are "significant in
Gaia alone" (amendment A9), so only events confirmed outside Gaia are counted. ZTF was asked about every dark event;
ATLAS only about some. A rate needs a sample with a known chance of being judged, so the rate sample is:

  a dark (depth <= 0.10), closed, tier M or X event that passes the in-search checks, on a star without a variable
  baseline, whose first deep transit is after MJD 58194 (ZTF's start), at declination above -31 degrees, and that ZTF
  confirmed.

Exposure, per bin of bright level and per injected duration D:
  N x e(D) x c x (T + D), with
  N  searched stars in the bin (400 x the sample stars);
  e  the share of injected dark events (residual 0.003, 0.03, 0.08, equal weight) of that duration, in that bin, that
     came back as such an event AND began after MJD 58194 (injected start, midpoint - D/2) AND lie above -31 degrees;
     midpoints were injected uniformly over T + D days, T = 2005;
  c  the chance that ZTF gives a verdict on such an event, measured on the planted events (which are false, so a
     verdict on one is always "refuted"): refuted / all planted events of the same selection, per bin.
Durations are weighted equally per injected step from 50 to 800 days (20 days and less are not found: e = 0).
Rate = n / exposure with 90% Poisson limits (central interval, or the 90% upper limit when n = 0).

What this leaves out, stated: the duration bounds of section 8 are not applied to the injections (their measured
bounds were not stored), so every confirmed event of the sample counts whatever its duration; tier H is not in the
rate; nothing before March 2018 or south of -31 degrees is in the rate.

Writes work/rate.json and work/rate_cells.csv.
"""

from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2

HUNT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUNT.parents[1] / "src"))
from oddsky.sky import gaia_dark as gd  # noqa: E402

ZTF_T0 = 58194.0 - 55197.0          # Gaia days
T_DAYS = gd.T_LAST - gd.T_FIRST
DARK_RES = (0.003, 0.03, 0.08)
DURATIONS = (50.0, 100.0, 200.0, 400.0, 800.0)
MAG_EDGES = [0, 15, 17, 18, 19, 30]
MAG_NAMES = ["<15", "15-17", "17-18", "18-19", ">19"]
DEC_MIN = -31.0


def poisson(n: int, cl: float = 0.90) -> tuple[float, float]:
    lo = 0.0 if n == 0 else 0.5 * chi2.ppf((1 - cl) / 2, 2 * n)
    hi = 0.5 * chi2.ppf(cl if n == 0 else 1 - (1 - cl) / 2, 2 * n + 2)
    return float(lo), float(hi)


def main(run: str, vet: str) -> None:
    cols = ["source_id", "t_mid", "duration", "residual", "gmag", "recovered", "tier", "closed", "depth_class", "k_fail",
            "variable_baseline"]
    tr = pd.concat([pd.read_parquet(p, columns=cols) for p in sorted(glob.glob(f"{run}/trials/*.parquet"))
                    if os.path.getsize(p) > 1500], ignore_index=True)
    n_sample_stars = tr.source_id.nunique()
    tr = tr[tr.residual.isin(DARK_RES) & tr.duration.isin(DURATIONS)].copy()
    for c in ("closed", "k_fail", "variable_baseline"):
        tr[c] = tr[c].fillna(False).astype(bool)
    _, dec = gd.cell_radec(tr.source_id.to_numpy())
    tr["hit"] = (tr.recovered & ~tr.k_fail & tr.closed & (tr.depth_class == "dark") & tr.tier.isin(["M", "X"])
                 & ~tr.variable_baseline & (tr.t_mid - tr.duration / 2 >= ZTF_T0) & (dec > DEC_MIN))
    tr["mag"] = pd.cut(tr.gmag, MAG_EDGES, labels=MAG_NAMES)
    stars = pd.concat([pd.read_parquet(p, columns=["source_id", "gmag", "searched"]) for p in sorted(glob.glob(f"{run}/sample_stars/*.parquet"))
                       if os.path.getsize(p) > 1500], ignore_index=True)
    stars = stars[stars.searched]
    n_by_mag = (pd.cut(stars.gmag, MAG_EDGES, labels=MAG_NAMES).value_counts() * 400).to_dict()

    # c: ZTF's chance of judging, from the planted events of the same selection
    planted = {int(x) for x in (HUNT / "work" / "sky_planted_ids.txt").read_text().split()}
    blind = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob(f"{vet}/sky_blind_events_*.csv"))], ignore_index=True)
    ztf = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{vet}/b*_ztf.csv"))], ignore_index=True).drop_duplicates(["source_id", "t_first_deep"])
    blind["t_first_deep"], ztf["t_first_deep"] = blind.t_first_deep.round(6), ztf.t_first_deep.round(6)
    pl = blind[blind.source_id.isin(planted)].merge(ztf[["source_id", "t_first_deep", "verdict"]], on=["source_id", "t_first_deep"], how="left")
    _, pdec = gd.cell_radec(pl.source_id.to_numpy())
    pl = pl[pl.closed & (pl.depth_class == "dark") & pl.tier.isin(["M", "X"]) & ~pl.variable_baseline
            & (pl.t_first_deep >= ZTF_T0) & (pdec > DEC_MIN)]
    pl["mag"] = pd.cut(pl.gmag, MAG_EDGES, labels=MAG_NAMES)
    cover = pl.groupby("mag", observed=False).verdict.agg(judged=lambda v: int((v == "refuted").sum()), n="size",
                                                         confirmed=lambda v: int((v == "confirmed").sum()))

    cat = pd.read_csv(HUNT / "work" / "catalogue.csv")
    sample = cat[(cat.depth <= 0.10) & cat.closed & cat.tier.isin(["M", "X"]) & ~cat.variable_baseline
                 & (cat.mjd_first >= 58194) & (cat.dec > DEC_MIN) & cat.confirmed_by.str.contains("ZTF")].copy()
    sample["mag"] = pd.cut(sample.gmag, MAG_EDGES, labels=MAG_NAMES)

    cells = []
    for mag in MAG_NAMES:
        t = tr[tr.mag == mag]
        c = cover.judged.get(mag, 0) / cover.n.get(mag, 0) if cover.n.get(mag, 0) >= 20 else np.nan
        for d in DURATIONS:
            x = t[t.duration == d]
            e = float(x.hit.mean()) if len(x) >= 200 else np.nan
            cells.append(dict(mag=mag, duration=d, trials=int(len(x)), efficiency=e, ztf_coverage=c, stars=int(n_by_mag.get(mag, 0)),
                              exposure_star_years=float(n_by_mag.get(mag, 0) * e * c * (T_DAYS + d) / 365.25) if np.isfinite(e * c) else np.nan))
    cells = pd.DataFrame(cells)
    cells.to_csv(HUNT / "work" / "rate_cells.csv", index=False, float_format="%.6g")

    def rate(n: int, exposure: float) -> dict:
        lo, hi = poisson(n)
        return dict(n=int(n), exposure_star_years=float(exposure), rate_per_star_year=float(n / exposure) if exposure else None,
                    lo90=float(lo / exposure) if exposure else None, hi90=float(hi / exposure) if exposure else None)

    out = dict(selection=__doc__.split("  a dark")[1].split("\n\n")[0].strip().replace("\n  ", " "),
               sample_stars_with_trials=int(n_sample_stars), searched_stars_by_mag={k: int(v) for k, v in n_by_mag.items()},
               ztf_coverage={str(k): dict(planted=int(r.n), judged=int(r.judged), wrongly_confirmed=int(r.confirmed)) for k, r in cover.iterrows()},
               events_in_sample=[dict(source_id=str(r.source_id), gmag=round(r.gmag, 2), cls=r["class"], mjd_first=round(r.mjd_first, 1),
                                      duration_min_d=round(r.duration_min_d, 1)) for _, r in sample.iterrows()], rates={})
    for name, mags in (("G < 17", ["<15", "15-17"]), ("G 17 to 18", ["17-18"]), ("G < 18", ["<15", "15-17", "17-18"])):
        use = cells[cells.mag.isin(mags)]
        if use.exposure_star_years.isna().any():      # a bin without a measured ZTF coverage is not silently dropped
            continue
        exp = use.groupby("duration").exposure_star_years.sum().mean()   # equal weight per duration step
        ev = sample[sample.mag.isin(mags)]
        by = {"all classes": len(ev), "unexplained": int(ev["class"].str.contains("unexplained").sum())}
        for cls, n in ev["class"].value_counts().items():
            by[cls] = int(n)
        out["rates"][name] = dict(stars=int(sum(n_by_mag.get(m, 0) for m in mags)), mean_exposure_star_years=float(exp),
                                  **{k: rate(n, exp) for k, n in by.items()})
    # ---- second estimate: events significant in Gaia alone (grade G), whole sky, whole 5.5 years
    ss = pd.concat([pd.read_parquet(p, columns=["source_id", "n_expected", "n_absent"]) for p in sorted(glob.glob(f"{run}/sample_stars/*.parquet"))
                    if os.path.getsize(p) > 1500], ignore_index=True).drop_duplicates("source_id").set_index("source_id")
    lossy = (ss.n_absent / ss.n_expected.clip(lower=1)) > 0.08
    tr2 = pd.concat([pd.read_parquet(p, columns=cols + ["significant", "n_absent"]) for p in sorted(glob.glob(f"{run}/trials/*.parquet"))
                     if os.path.getsize(p) > 1500], ignore_index=True)
    tr2 = tr2[tr2.residual.isin(DARK_RES) & tr2.duration.isin(DURATIONS)].copy()
    for c in ("closed", "variable_baseline", "significant"):
        tr2[c] = tr2[c].fillna(False).astype(bool)
    tr2["hit"] = (tr2.significant & ~(tr2.source_id.map(lossy).fillna(False).astype(bool) & (tr2.n_absent.fillna(0) > 0)) & tr2.closed
                  & (tr2.depth_class == "dark") & tr2.tier.isin(["M", "X"]) & ~tr2.variable_baseline)
    tr2["mag"] = pd.cut(tr2.gmag, MAG_EDGES, labels=MAG_NAMES)
    ev = pd.read_csv(Path(vet) / "events_outside.csv", low_memory=False)
    g = ev[(ev.grade == "G") & (ev.flux_within_5.fillna(0) < 0.5)]
    n_conf, n_ref = int((g.outside == "confirmed").sum()), int((g.outside == "refuted").sum())
    purity = n_conf / (n_conf + n_ref)
    untested = pd.read_csv(HUNT / "work" / "gaia_only_untested.csv")
    pool = pd.concat([cat[cat.grade == "G"].assign(weight=1.0), untested.assign(weight=purity)], ignore_index=True)
    pool = pool[pool.closed & ~pool.variable_baseline & (pool.depth <= 0.10)]
    pool["mag"] = pd.cut(pool.gmag, MAG_EDGES, labels=MAG_NAMES)
    out["gaia_significant"] = dict(
        what="Closed dark events significant in Gaia alone (amendments A4, A9, A10), whole sky, July 2014 to January 2020. "
             "Confirmed events count 1; events no outside survey could judge count as the share confirmed among those judged.",
        judged_outside=dict(confirmed=n_conf, refuted=n_ref, purity=round(purity, 3)), rates={})
    for name, mags in (("G < 17", ["<15", "15-17"]), ("G 17 to 19", ["17-18", "18-19"])):
        e = tr2[tr2.mag.isin(mags)].groupby("duration").hit.mean()
        n_stars = sum(n_by_mag.get(m, 0) for m in mags)
        exp = float(np.mean([n_stars * e[d] * (T_DAYS + d) / 365.25 for d in DURATIONS]))
        evs = pool[pool.mag.isin(mags)]
        res = dict(stars=int(n_stars), efficiency_by_duration={str(int(d)): round(float(e[d]), 4) for d in DURATIONS},
                   mean_exposure_star_years=exp, events_confirmed=int((evs.weight == 1).sum()), events_untested=int((evs.weight < 1).sum()))
        groups = {"all classes": evs, "unexplained": evs[evs["class"].str.contains("unexplained")]}
        for cls in sorted(evs["class"].unique()):
            groups.setdefault(cls, evs[evs["class"] == cls])
        for k, x in groups.items():
            n_raw, n_eff = len(x), float(x.weight.sum())
            lo, hi = poisson(n_raw)
            scale = n_eff / n_raw if n_raw else purity
            res[k] = dict(n_events=n_raw, n_weighted=round(n_eff, 2), rate_per_star_year=n_eff / exp,
                          lo90=lo * scale / exp, hi90=hi * scale / exp)
        out["gaia_significant"]["rates"][name] = res
    (HUNT / "work" / "rate.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    print(cells.round(5).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
