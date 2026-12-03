from __future__ import annotations

import json
from collections.abc import Callable

import numpy as np
import pandas as pd

from .. import __version__
from ..analysis.excursions import excursions
from ..analysis.periodogram import periodogram
from ..case.model import now
from ..case.store import CaseStore, _jsonable

# Effective blending radii (arcsec): roughly the PSF FWHM or photometric aperture.
RADII = {"NEOWISE": 6.1, "ASAS-SN": 16.0, "TESS": 42.0, "ZTF": 2.0, "AAVSO": 5.0, "ATLAS": 8.0}

Check = dict


def _check(cid: str, title: str, status: str, finding: str, **numbers) -> Check:
    return {"id": cid, "title": title, "status": status, "finding": finding, "numbers": numbers}


def blending(store: CaseStore) -> list[Check]:
    ctx = store.context()
    nbs = ctx.get("neighbors")
    if nbs is None:
        return [_check("blend", "Neighbours inside the beam", "skip", "no Gaia neighbour table")]
    target_bprp = (ctx.get("gaia") or {}).get("bp_rp") or 1.0
    out = []
    have = {s.upper() for s in store.surveys()}
    for survey, r in RADII.items():
        if survey.replace("-", "").upper() not in {h.replace("-", "") for h in have}:
            continue
        inside = [n for n in nbs if n["sep_arcsec"] <= r]
        worst = max(inside, key=lambda n: n["flux_ratio_G"], default=None)
        # Red neighbours are brighter in the infrared than G suggests.
        red = [n for n in inside if (n.get("bp_rp") or 0) > target_bprp + 1.0 and n["dG"] < 4] if survey == "NEOWISE" else []
        if worst is None:
            out.append(_check(f"blend_{survey.lower()}", f"Neighbours inside the {survey} beam ({r}\")", "pass",
                              f"no Gaia source within {r}\"", radius_arcsec=r))
            continue
        frac = sum(n["flux_ratio_G"] for n in inside)
        status = "fail" if worst["flux_ratio_G"] >= 0.5 else "warn" if (worst["flux_ratio_G"] >= 0.1 or red) else "pass"
        msg = (f"{len(inside)} Gaia source(s) within {r}\"; brightest contributes {worst['flux_ratio_G']:.1%} of the "
               f"target's G flux at {worst['sep_arcsec']:.1f}\"")
        if red:
            msg += f"; {len(red)} is much redder than the target and may matter more in the infrared"
        if status == "fail":
            msg += ". A variable neighbour could produce this signal."
        out.append(_check(f"blend_{survey.lower()}", f"Neighbours inside the {survey} beam ({r}\")", status, msg,
                          radius_arcsec=r, n_inside=len(inside), total_flux_ratio_G=round(frac, 4),
                          brightest_flux_ratio=round(worst["flux_ratio_G"], 4), brightest_sep=worst["sep_arcsec"]))
    tess = ctx.get("tess", {}).get("sectors", {})
    crowd = [v.get("crowdsap") for v in tess.values() if v.get("crowdsap")]
    if crowd:
        c = min(crowd)
        status = "fail" if c < 0.7 else "warn" if c < 0.9 else "pass"
        out.append(_check("tess_crowdsap", "TESS aperture contamination (CROWDSAP)", status,
                          f"worst sector: {c:.2f} of aperture flux is from the target", min_crowdsap=c))
    return out


def neowise_quality(store: CaseStore) -> list[Check]:
    if "neowise" not in store.surveys():
        return []
    df = store.series("neowise")
    prov = store.provenance().get("neowise", {})
    sat = df["flag"].str.contains("saturat").sum()
    few = df["flag"].str.contains("few_exposures").sum()
    out = []
    status = "fail" if sat > len(df) / 2 else "warn" if sat else "pass"
    out.append(_check("wise_saturation", "WISE saturation", status,
                      f"{sat} of {len(df)} visits are at or brighter than saturation (W1<8, W2<7)"
                      if sat else "all visits fainter than the W1/W2 saturation limits",
                      saturated_visits=int(sat)))
    raw = prov.get("rows_raw") or 0
    removed = {}
    for c in prov.get("cuts", []):
        band, rest = c.split(":", 1)
        removed[band] = removed.get(band, 0) + int(rest.rsplit(" ", 1)[-1])
    worst = max(removed.values(), default=0)
    status = "warn" if raw and worst / raw > 0.5 else "pass"
    out.append(_check("wise_cuts", "NEOWISE single-exposure quality cuts", status,
                      f"{raw} exposures; cuts removed up to {worst} ({worst / raw:.0%}) per band; "
                      f"{few} visits kept with fewer than 3 exposures" if raw else "no exposures",
                      exposures=raw, removed_per_band=removed, thin_visits=int(few)))
    return out


def independent_confirmation(store: CaseStore) -> list[Check]:
    """Has anyone else seen it? The most important question in astronomy."""
    out = []
    optical = [s for s in store.surveys() if s in ("aavso", "asassn", "ztf", "atlas", "tess")]
    if not [o for o in optical if o != "tess"]:
        return [_check("confirmation", "Independent optical confirmation", "warn",
                       "the only optical data are TESS: one spacecraft, normalised per sector. Nothing here has "
                       "been seen by a second instrument.")]
    sources = {}
    for s in optical:
        df = store.series(s)
        df = df[df.flag == ""]
        if s == "aavso" and "observer" in df:
            for obs, n in df.observer.value_counts().items():
                sources[f"AAVSO observer {obs}"] = int(n)
        elif "camera" in df and s != "tess":
            sources[s.upper()] = int(len(df))
        else:
            sources[s.upper()] = int(len(df))
    # TESS is normalised per sector, so it can confirm shape and timing but not absolute brightness.
    big = {k: v for k, v in sources.items() if v >= 20 and k != "TESS"}
    status = "pass" if len(big) >= 2 else "warn"
    top = sorted(big.items(), key=lambda kv: -kv[1])
    finding = (f"optical data from {len(big)} independent source(s): " + ", ".join(f"{k} ({v})" for k, v in top[:5])
               + (f", and {len(top) - 5} more" if len(top) > 5 else ""))
    if status == "warn":
        finding += ". One instrument or observer is a single point of failure; seek a second."
    if "TESS" in sources:
        finding += (" TESS is not counted: it is normalised per sector, so it confirms an event only if a sector "
                    "overlaps it, and never its absolute depth.")
    top20 = dict(sorted(sources.items(), key=lambda kv: -kv[1])[:20])
    out.append(_check("confirmation", "Independent optical confirmation", status, finding,
                      n_sources=len(sources), top_sources=top20))
    return out


def chromaticity(store: CaseStore) -> list[Check]:
    """Do the bands agree on what happened? Dust dims every band in a physical ratio; artifacts rarely do."""
    from ..analysis.color import EXTINCTION_RATIO, cross_band

    if "aavso" not in store.surveys():
        return []
    df = store.series("aavso")
    df = df[df.flag == ""]
    bands = [b for b in ("B", "R", "I") if (df.band == b).sum() > 50]
    v = df[df.band == "V"]
    if len(v) < 50 or not bands or np.ptp(np.percentile(v.mag, [2, 98])) < 0.2:
        return [_check("chromatic", "Colour of the variability", "skip",
                       "needs CCD V plus another band, and > 0.2 mag of V variability")]
    slopes, rs = {}, {}
    for b in bands:
        cb = cross_band(df[df.band == b], v, b, "V", tol_days=0.5)
        if "slope_dA_dB" in cb:
            slopes[b], rs[b] = round(cb["slope_dA_dB"], 3), round(cb["pearson_r"], 3)
    if not slopes:
        return []
    ism = {b: round(EXTINCTION_RATIO[b] / EXTINCTION_RATIO["V"], 2) for b in slopes}
    coherent = all(r > 0.7 for r in rs.values())
    status = "pass" if coherent else "warn"
    text = ", ".join(f"d{b}/dV = {slopes[b]:.2f} (ISM dust {ism[b]}, r = {rs[b]:.2f})" for b in slopes)
    note = (" All bands move together, as real dimming or brightening must." if coherent else
            " At least one band does not track V: suspect calibration, a blend, or a band-specific artifact.")
    return [_check("chromatic", "Colour of the variability (all simultaneous AAVSO data)", status, text + "." + note,
                   slopes=slopes, pearson_r=rs, ism=ism)]


def aliases(store: CaseStore) -> list[Check]:
    out = []
    for s in store.surveys():
        df = store.series(s)
        df = df[df.flag == ""]
        if df.empty:
            continue
        band = df.band.value_counts().index[0]
        g = df[df.band == band]
        if len(g) >= 30:
            span = g.t_mjd.max() - g.t_mjd.min()
            pg = periodogram(g, min_period=0.5 if s != "neowise" else 200, max_period=span / 2, n_peaks=3, samples=8000)
            if "peaks" not in pg:
                continue
            top = pg["peaks"][0]
            if s in ("aavso", "asassn", "ztf", "atlas") and any("day" in f for f in top["alias_flags"]):
                # Nightly sampling: the day alias dominates. Report the best period longer than 2 d too.
                longer = periodogram(g, min_period=2.0, max_period=span / 2, n_peaks=3, samples=8000)["peaks"][0]
                top = {**top, "alias_flags": top["alias_flags"] + [
                    f"best period above 2 d: {longer['period_days']:.1f} d"
                    + (f" ({'; '.join(longer['alias_flags'])})" if longer["alias_flags"] else "")]}
            status = "warn" if top["alias_flags"] else "pass"
            out.append(_check(f"alias_{s}_{band}", f"Periodicity vs survey rhythms ({s.upper()} {band})", status,
                              f"strongest period {top['period_days']:.2f} d"
                              + (f" coincides with: {'; '.join(top['alias_flags'])}" if top["alias_flags"] else
                                 " is not a known survey/Earth rhythm (not yet evidence it is real)"),
                              top_period_days=top["period_days"], power=top["power"]))
    return out[:6]


def onset_coverage(store: CaseStore) -> list[Check]:
    out = []
    for s in ("aavso", "asassn", "ztf", "atlas"):
        if s not in store.surveys():
            continue
        df = store.series(s)
        df = df[df.flag == ""]
        for band, g in df.groupby("band"):
            if len(g) < 30:
                continue
            # Coarse on purpose: only dips deeper than 0.1 mag against a 600-day baseline, the three deepest.
            ex = excursions(g, baseline_days=600, min_depth=0.1)
            evs = [e for e in ex.get("events", []) if e["direction"] == "fainter"][:3]
            for e in evs:
                if e["starts_after_gap"]:
                    out.append(_check(f"onset_{s}_{band}", f"Was the start seen? ({s.upper()} {band})", "warn",
                                      f"the {e['depth_mag']:.2f}-mag dip peaking at MJD {e['peak_mjd']:.0f} begins at the "
                                      "edge of the data or right after a gap; its true start and shape are unobserved",
                                      event=e))
                    break
            else:
                if evs:
                    out.append(_check(f"onset_{s}_{band}", f"Was the start seen? ({s.upper()} {band})", "pass",
                                      f"the {len(evs)} deepest dip(s) (> 0.1 mag vs a 600-day baseline) all have an observed ingress",
                                      n_events=len(evs)))
    return out[:4]


def tess_systematics(store: CaseStore) -> list[Check]:
    if "tess" not in store.surveys():
        return []
    ctx = store.context().get("tess", {}).get("sectors", {})
    df = store.series("tess")
    out = []
    for sector, g in df[df.flag == ""].groupby("camera"):
        meta = ctx.get(str(sector).lstrip("S"), {}) if ctx else {}
        ex = excursions(g, baseline_days=3.0, k_sigma=5, min_depth=0.003, bin_days=0.02, max_gap_days=0.3)
        evs = [e for e in ex.get("events", []) if e["direction"] == "fainter"]
        if not evs:
            continue
        desat = np.array(meta.get("desat_mjd", []))
        t0, t1 = g.t_mjd.min(), g.t_mjd.max()
        bad = []
        for e in evs:
            near_dump = desat.size and np.any(np.abs(desat - e["peak_mjd"]) < 0.3)
            near_edge = min(e["peak_mjd"] - t0, t1 - e["peak_mjd"]) < 1.0
            gaps = np.diff(g.t_mjd.to_numpy())
            mid_gap = g.t_mjd.to_numpy()[:-1][gaps > 0.5]
            near_orbit_gap = mid_gap.size and np.any(np.abs(mid_gap - e["peak_mjd"]) < 1.0)
            if near_dump or near_edge or near_orbit_gap:
                bad.append(e)
        status = "fail" if bad and len(bad) == len(evs) else "warn" if bad else "pass"
        out.append(_check(f"tess_sys_{sector}", f"TESS dips vs spacecraft events ({sector})", status,
                          f"{len(evs)} dip(s); {len(bad)} sit within 0.3 d of a momentum dump or 1 d of a sector/orbit edge",
                          n_dips=len(evs), n_suspect=len(bad)))
    return out[:6]


def gaia_baseline(store: CaseStore) -> list[Check]:
    """Gaia's 2014-2017 mean brightness is a free pre-event baseline. Did the series start mid-event?"""
    g = store.context().get("gaia") or {}
    if g.get("G") is None or g.get("bp_rp") is None:
        return []
    c = g["bp_rp"]
    # Gaia DR3 photometric transformation (Riello et al. 2021), valid for -0.5 < BP-RP < 2.75.
    v_pred = g["G"] - (-0.02704 + 0.01424 * c - 0.2156 * c**2 + 0.01426 * c**3)
    out = []
    for s in ("aavso", "asassn"):
        if s not in store.surveys():
            continue
        df = store.series(s)
        v = df[(df.flag == "") & (df.band == "V")]
        if len(v) < 10:
            continue
        first = v[v.t_mjd < v.t_mjd.min() + 60].mag.median()
        delta = float(first - v_pred)
        status = "warn" if abs(delta) > 0.2 else "pass"
        out.append(_check(f"baseline_{s}", f"Does {s.upper()} start at the star's normal brightness?", status,
                          f"first 60 days of V: median {first:.2f}; Gaia DR3 (2014-17 mean) implies V = {v_pred:.2f}; "
                          f"difference {delta:+.2f} mag"
                          + (". The series begins mid-event: its own median is not the star's normal state."
                             if status == "warn" else ""),
                          v_first=round(float(first), 3), v_gaia=round(float(v_pred), 3), delta=round(delta, 3)))
    return out


def astrometry(store: CaseStore) -> list[Check]:
    g = store.context().get("gaia")
    if not g:
        return []
    ruwe = g.get("ruwe")
    if ruwe is None:
        return []
    status = "warn" if ruwe > 1.4 else "pass"
    return [_check("ruwe", "Gaia astrometric wobble (RUWE)", status,
                   f"RUWE = {ruwe:.2f}" + (" > 1.4: likely an unresolved companion, or a photocentre shifted by variability"
                                            if status == "warn" else " (single-star-like astrometry)"), ruwe=ruwe)]


def allwise_photometry(store: CaseStore) -> list[Check]:
    """H-0016: the AllWISE profile-fit magnitude of a clean star can be wrong by 0.4-1.7 mag with no flag set. The failures
    show a low profile-fit SNR for the magnitude, an aperture-minus-profile difference > 0.3 mag, and a position off Gaia."""
    from ..data.allwise import diagnose

    ctx = store.context()
    aw = ctx.get("allwise")
    if not aw:
        return [_check("allwise_fit", "AllWISE profile-fit photometry", "skip", "no AllWISE catalogue row in the context")]
    d = diagnose(aw, ctx.get("gaia"))
    if d["verdict"] == "saturated":
        return [_check("allwise_fit", "AllWISE profile-fit photometry", "skip",
                       f"W1 = {d['w1mpro']:.1f}: saturated in AllWISE, the profile-fit test does not apply", **d)]
    parts = []
    if "aperture_minus_profile_w1" in d:
        parts.append(f"aperture - profile W1 = {d['aperture_minus_profile_w1']:+.2f}")
    if "w1snr" in d:
        parts.append(f"w1snr = {d['w1snr']:.0f} (expected ~{d['w1snr_expected']:.0f} at W1 = {aw.get('w1mpro'):.1f})")
    if "frame_detection_fraction" in d:
        parts.append(f"detected in {100 * d['frame_detection_fraction']:.0f}% of frames")
    if "offset_from_gaia_arcsec" in d:
        parts.append(f"AllWISE - Gaia offset = {d['offset_from_gaia_arcsec']:.2f}\"")
    status = {"ok": "pass", "suspect": "warn", "bad": "fail"}[d["verdict"]]
    tail = {"pass": "(the 2010-11 catalogue magnitudes look trustworthy)",
            "warn": ": one sign of the H-0016 profile-fit failure; use w1mag/w2mag or the images, not w1mpro, for 2010",
            "fail": ": the H-0016 profile-fit failure; the AllWISE w1mpro/w2mpro are not measurements of this star"}[status]
    return [_check("allwise_fit", "AllWISE profile-fit photometry", status,
                   "; ".join(parts) + " " + tail + _reject_sentence(ctx.get("allwise_reject"), aw),
                   **{k: v for k, v in d.items() if k != "verdict"})]


def _reject_sentence(rej: dict | None, aw: dict) -> str:
    """What the AllWISE Reject Table lookup (fetch, for a suspect entry) found, as one sentence to append; '' if not looked up.
    A lookup that failed says so: it is not evidence that there is no duplicate."""
    if not rej:
        return ""
    dup = rej.get("duplicate")
    if dup:
        mags = f"W1 = {dup['w1mpro']:.3f}" + (f", W2 = {dup['w2mpro']:.3f}" if dup.get("w2mpro") is not None else "")
        s = (f". The AllWISE Reject Table holds a second extraction of this star, {dup.get('designation')}, "
             f"{dup['sep_arcsec']:.2f}\" away with w1snr = {dup['w1snr']:.1f}: {mags}")
        if dup.get("w1_correction") is not None and aw.get("w1mpro") is not None:
            s += (f"; use that W1 in place of the catalogue w1mpro = {aw['w1mpro']:.3f} "
                  f"(a correction of {dup['w1_correction']:+.3f} mag)")
        return s + "."
    if rej.get("status") == "unavailable":
        return (". The AllWISE Reject Table could not be queried, so it is not known whether it holds a correct second "
                "extraction of this star.")
    return ". No clean second extraction of this star was found in the AllWISE Reject Table within 3\"."


def prior_art(store: CaseStore) -> list[Check]:
    """The Librarian's answer (oddsky.librarian, stored by fetch): is it new? H-0017 called a galaxy its best candidate when
    it was object 12 of Wang et al. 2018. "studied" is a warning: there is something to read first. "mentioned" (topical
    titles only in papers that list hundreds of objects), "catalogued" and "unlisted" pass; none of them is evidence that
    nothing is published. A source that could not be queried is named, and the verdict is then not final."""
    from ..librarian import ABOUT_MAX_OBJECTS, incomplete_reasons, unavailable_names

    title = "Prior art (the Librarian)"
    pa = store.context().get("prior_art")
    if not pa:
        t = store.load().target
        if t is None or t.ra is None:
            return []  # a blind packet: no position, and the literature is out of bounds
        return [_check("prior_art", title, "skip",
                       "the literature has not been checked for this position: run `oddsky fetch <case> --surveys librarian` "
                       "before anything here is called new")]
    n, top, shelves = pa.get("n_papers", 0), pa.get("topical_papers") or [], pa.get("shelf_hits") or []
    n_top = pa.get("n_topical", len(top))
    about = [p for p in top if not p.get("big_list")]
    n_about = pa.get("n_about", n_top)
    otypes, cat_hits = pa.get("otype_hits") or [], pa.get("catalogue_hits") or []
    variables, agn = [h for h in cat_hits if h.get("kind") == "variable"], [h for h in cat_hits if h.get("kind") == "agn"]
    topics = ", ".join(pa.get("topics") or [])
    name = (pa.get("simbad") or {}).get("main_id") or (pa.get("ned") or {}).get("prefname")
    down = unavailable_names(pa)
    why = incomplete_reasons(pa)
    verdict = pa.get("verdict")
    papers = "paper" if n == 1 else "papers"

    def newest(rows):
        return "; ".join(f"{p['bibcode']} \"{str(p.get('title') or '').rstrip('.')}\"" for p in rows[:3])

    if verdict == "studied":
        status = "warn"
        parts = []
        if about:
            lists = n_top - n_about
            parts.append(f"{n_about} of {n} {papers} on {name or 'this position'} {'matches' if n_about == 1 else 'match'} the "
                         f"topics ({topics})"
                         + (f", not counting {lists} {'list' if lists == 1 else 'lists'} of more than {ABOUT_MAX_OBJECTS} objects"
                            if lists > 0 else "") + f"; newest: {newest(about)}")
        if shelves:
            parts.append("on the shelves of published samples: "
                         + "; ".join(f"{h['bibcode']} \"{str(h.get('title') or '').rstrip('.')}\" (as {h['name']})"
                                     for h in shelves[:3]))
        if otypes:
            parts.append("SIMBAD has a transient-type object here: "
                         + "; ".join(f"{o['main_id']} ({o['otype']}, {o['label']})" for o in otypes[:3]))
        if variables:
            parts.append("catalogued as a variable: "
                         + "; ".join(f"{h['name']} has {h['object']}" + (f" (type {h['class']})" if h.get("class") else "")
                                     + f", {h['bibcode']}" for h in variables))
        finding = ". ".join(parts) + ". These must be read before anything here is called new."
    elif verdict == "mentioned":
        # not a warning: the topical titles belong to surveys that list this object among hundreds, not to papers about it
        status = "pass"
        finding = (f"{n_top} of {n} {papers} on {name or 'this position'} {'matches' if n_top == 1 else 'match'} the topics "
                   f"({topics}), but only in lists of more than {ABOUT_MAX_OBJECTS} objects: it is in their tables, and "
                   f"no paper is about it; newest: {newest(top)}")
    elif verdict == "catalogued":
        status = "pass"
        finding = (f"{n} {papers} {'lists' if n == 1 else 'list'} {name or 'the object at this position'}; no title matches "
                   f"the topics ({topics}) and no shelf holds it")
        if ((pa.get("sources") or {}).get("ads") or {}).get("status") == "unresolved":
            finding += "; ADS did not recognise the name, so only the text of its abstracts was searched"
    else:
        status = "pass"
        finding = (("no object and no shelf entry" if down else "no SIMBAD object, no NED object and no shelf entry")
                   + f" within {pa.get('radius_arcsec', 5.0):g}\"")
        if near := pa.get("nearby"):
            finding += f"; the nearest is {near['name']} ({near['source']}), {near['sep_arcsec']:.1f}\" away"
    if agn:
        finding += ("." if verdict == "studied" else ";") + " listed as an AGN or AGN candidate in " + " and ".join(
            h["name"] for h in agn)
    if why or not pa.get("complete", True):
        who = " and ".join(down) or "a source"
        reason = "; ".join(why) or f"{who} could not be queried"
        if verdict == "studied":
            finding += (" " if finding.endswith(".") else ". ") + f"The list is incomplete: {reason}."
        else:
            # not a pass: what was read holds nothing on the topics, and something was not read
            status = "warn"
            finding = (f"not final: {reason}. From the sources that answered: {finding}. Re-run "
                       "`oddsky fetch <case> --surveys librarian` before anything here is called new.")
    return [_check("prior_art", title, status, finding, verdict=verdict, complete=bool(pa.get("complete", True)) and not why,
                   n_papers=n, n_topical=n_top, n_about=n_about, unavailable=down, newest=[p["bibcode"] for p in (about or top)[:3]],
                   shelves=[h["shelf"] for h in shelves], otypes=[o["otype"] for o in otypes],
                   catalogues=[h["catalogue"] for h in cat_hits], checked_at=pa.get("checked_at"))]


ORBIT_TOL = 0.02


def _tess_period(store: CaseStore) -> float | None:
    """The strongest 0.2-13 d Lomb-Scargle period in the visible TESS series (the period an investigator would find)."""
    if "tess" not in store.surveys():
        return None
    df = store.series("tess")
    df = df[(df.flag == "") & np.isfinite(df.mag)]
    if len(df) < 300:
        return None
    from astropy.timeseries import LombScargle
    f, pw = LombScargle(df.t_mjd.to_numpy(), df.mag.to_numpy()).autopower(minimum_frequency=1 / 13.0, maximum_frequency=5.0,
                                                                           samples_per_peak=10)
    return float(1 / f[int(np.argmax(pw))])


def binary_orbits(store: CaseStore) -> list[Check]:
    """Gaia DR4 binary orbits inside the TESS beam against the TESS period. A period equal to an orbit (or half of it: two
    eclipses or two ellipsoidal maxima per orbit) on the target means a binary drives the signal; on a neighbour, the
    signal is probably the neighbour's. In Project Frontier's census, DR4 orbits matched the TESS period for 7 verified
    stars and for none of 26 failed or unconfirmed candidates (E27)."""
    orb = store.context().get("gaia_dr4_orbits")
    if orb is None:
        return [_check("binary_orbits", "Gaia DR4 binary orbits vs the TESS period", "skip",
                       "no DR4 orbit lookup in this case (opened before it existed; refetch to add it)")]
    if orb.get("status") != "ok":
        return [_check("binary_orbits", "Gaia DR4 binary orbits vs the TESS period", "skip",
                       "the Gaia archive did not answer the DR4 orbit query; this is not evidence of no binary")]
    orbits = orb.get("orbits", [])
    tid = orb.get("target_source_id")
    P = _tess_period(store)
    if not orbits:
        return [_check("binary_orbits", "Gaia DR4 binary orbits vs the TESS period", "pass",
                       f"no Gaia DR4 two-body orbit within {orb.get('radius_arcsec')}\"", tess_period_days=P)]
    def rel(o):
        if P is None:
            return None
        for k, name in ((1.0, "P_orb"), (0.5, "P_orb/2")):
            if abs(P / (o["period_days"] * k) - 1) < ORBIT_TOL:
                return name
        return None
    # the target: its source id, or any orbit within 1" (a few per cent of DR3 ids changed in DR4)
    on_t = [o for o in orbits if o["source_id"] == tid or o["sep_arcsec"] < 1.0]
    nbrs = [o for o in orbits if o not in on_t]
    hit_t = [(o, rel(o)) for o in on_t if rel(o)]
    hit_n = [(o, rel(o)) for o in nbrs if rel(o)]
    nums = dict(tess_period_days=None if P is None else round(P, 5),
                orbits=[{k: o[k] for k in ("source_id", "solution_type", "period_days", "sep_arcsec")} for o in orbits])
    if hit_n:
        o, r = hit_n[0]
        return [_check("binary_orbits", "Gaia DR4 binary orbits vs the TESS period", "fail",
                       f"the TESS period {P:.4f} d equals {r} of a Gaia DR4 {o['solution_type']} orbit ({o['period_days']:.4f} d) of a "
                       f"neighbour {o['sep_arcsec']:.1f}\" away (G {o['phot_g_mean_mag']}): the signal is probably the neighbour's", **nums)]
    if hit_t:
        o, r = hit_t[0]
        return [_check("binary_orbits", "Gaia DR4 binary orbits vs the TESS period", "warn",
                       f"the target is a Gaia DR4 {o['solution_type']} binary (P_orb {o['period_days']:.4f} d) and the TESS period "
                       f"{P:.4f} d equals {r}: the signal is the binary's (eclipses, ellipsoidal variation or synchronised spots), "
                       "on this system, not a single spotted star", **nums)]
    desc = "; ".join(f"{o['solution_type']} {o['period_days']:.3f} d at {o['sep_arcsec']:.1f}\"" for o in orbits[:4])
    return [_check("binary_orbits", "Gaia DR4 binary orbits vs the TESS period", "pass",
                   f"DR4 orbits in the TESS beam ({desc}) do not match the TESS period"
                   + ("" if P is not None else " (no TESS period to compare)"), **nums)]


BATTERY: list[Callable[[CaseStore], list[Check]]] = [
    blending, neowise_quality, independent_confirmation, gaia_baseline, chromaticity, onset_coverage, aliases, tess_systematics,
    astrometry, allwise_photometry, prior_art, binary_orbits,
]


def run(store: CaseStore, write: bool = True) -> dict:
    checks: list[Check] = []
    for fn in BATTERY:
        try:
            checks.extend(fn(store))
        except Exception as e:  # noqa: BLE001 - a broken check must say so, not hide
            checks.append(_check(fn.__name__, fn.__name__, "skip", f"check crashed: {type(e).__name__}: {e}"))
    counts = {k: sum(c["status"] == k for c in checks) for k in ("fail", "warn", "pass", "skip")}
    report = {
        "generated_at": now(),
        "oddsky_version": __version__,
        "summary": f"{counts['fail']} fail, {counts['warn']} warn, {counts['pass']} pass, {counts['skip']} skipped",
        "counts": counts,
        "checks": checks,
    }
    report = json.loads(json.dumps(report, default=_jsonable))
    if write:
        (store.path / "skeptic.json").write_text(json.dumps(report, indent=2))
    return report


def as_frame(report: dict) -> pd.DataFrame:
    return pd.DataFrame(report["checks"])[["status", "title", "finding"]]
