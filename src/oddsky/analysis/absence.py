"""Absence photometry: what Gaia recorded each time its scanning law crossed a star, including the times it recorded nothing.

A star that fades by several magnitudes can drop out of Gaia's cross-match: its transits are not matched to it, so the
deepest part of a dimming is missing from its light curve (OS-0014 lost the seven transits of its 2017 occultation in
DR3). The only trace is absence, and absence is measurable when three things are known for each scan:

  1. that the scan happened and covered the star (the scanning-law forecast, GOST; and, independently, the transit times
     of comparison stars beside it: the "field clock");
  2. what was matched to the star (its `epoch_photometry`), to another source id at its position, or detected on board
     and matched to nothing (DR4's `onboard_detection_af_xp`);
  3. how faint a star could be and still be detected in that scan (the comparison stars that were).

Everything here is a pure function of tables: no network, no files. The archive side is `oddsky.dr4day.absence`; the
DR3 dress rehearsal that measured the mundane loss rate is hunt H-0026.

Times are MJD. `t_mjd` is barycentric (TCB), as in Gaia's epoch photometry (BJD - 2455197.5 + 55197) and in GOST's last
column. Times decoded from a `transit_id` are TCB at Gaia and differ from barycentric by up to 0.006 d (light travel);
matching tolerances allow for it. Two fields of view cross a star 0.074 d apart, so 0.02 d never confuses two transits.

Classes of an expected transit:
  matched_normal       a row of the star's epoch photometry within `faint_mag` of its baseline
  matched_faint        a row of the star's epoch photometry fainter than that (with the magnitude)
  matched_no_flux      a row of the star's epoch photometry without a finite G flux (DR4 keeps such rows)
  second_source        a transit of another source id within `r_arcsec` of the star (with its magnitude, if it has one)
  unmatched_detection  an on-board detection within `r_arcsec` that is in no epoch table (with the on-board magnitude)
  no_detection         the scan covered the star (comparison stars were seen) and nothing was recorded at its position
                       (with the limiting magnitude the detected comparison stars imply)
  no_coverage          the comparison stars were not seen either: the scan did not happen, or not there
  unknown_coverage     nothing recorded and no comparison stars to say whether the scan happened: no statement
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

GAIA_T0_MJD = 55197.0               # epoch-photometry times are BJD(TCB) - 2455197.5
OBMT_REV_NS = 21_600_000_000_000    # one revolution of the on-board mission timeline: 6 h
OBMT_UNIT_NS = 204_800              # resolution of the time packed into a transit_id
# Lindegren et al. 2018 (A&A 616, A2), eq. 1: TCB ~ J2015.0 + (OBMT - 1717.6256 rev) / (1461 rev/yr). J2015.0 is
# JD 2457023.75 (MJD 57023.25) and 1461 rev per Julian year is exactly 4 rev per day. H-0026 checks it against the
# transit ids and times of DR3 epoch photometry (work/transit_id_check.json).
OBMT_REF_REV, OBMT_REF_MJD, REV_PER_DAY = 1717.6256, 57023.25, 4.0

MATCHED = ("matched_normal", "matched_faint", "matched_no_flux")
DIM = ("matched_faint", "second_source", "unmatched_detection", "no_detection")   # the star was faint or absent
SILENT = ("no_coverage", "unknown_coverage")                                      # no information either way
CLASSES = MATCHED + ("second_source", "unmatched_detection", "no_detection") + SILENT


# ---- transit ids and on-board quantities ------------------------------------------------------------------------------

def decode_transit_id(transit_id) -> pd.DataFrame:
    """Unpack Gaia transit ids (data model: OBMT[ns] = 204800 * ((id >> 17) & 0x3FFFFFFFFFF); field of view =
    1 + ((id >> 15) & 3), where 3 and 4 are virtual objects; CCD row = (id >> 12) & 7; across-scan pixel = id & 0xFFF).
    `t_gaia_mjd` is TCB at Gaia from the approximate OBMT relation, good to seconds."""
    tid = np.asarray(transit_id, dtype=np.int64)
    obmt_ns = OBMT_UNIT_NS * ((tid >> 17) & 0x3FFFFFFFFFF)
    rev = obmt_ns / OBMT_REV_NS
    return pd.DataFrame({"transit_id": tid, "obmt_rev": rev, "t_gaia_mjd": obmt_rev_to_mjd(rev),
                         "fov": 1 + ((tid >> 15) & 3), "ccd_row": (tid >> 12) & 7, "ac_pixel": tid & 0xFFF})


def encode_transit_id(t_gaia_mjd: float, fov: int, ccd_row: int, ac_pixel: int) -> int:
    """The inverse of `decode_transit_id` (to 204.8 microseconds). Used by the simulator."""
    units = int(round(mjd_to_obmt_rev(t_gaia_mjd) * OBMT_REV_NS / OBMT_UNIT_NS))
    return (units << 17) | ((int(fov) - 1) << 15) | (int(ccd_row) << 12) | (int(ac_pixel) & 0xFFF)


def obmt_rev_to_mjd(rev):
    return OBMT_REF_MJD + (np.asarray(rev, dtype=float) - OBMT_REF_REV) / REV_PER_DAY


def mjd_to_obmt_rev(mjd):
    return OBMT_REF_REV + (np.asarray(mjd, dtype=float) - OBMT_REF_MJD) * REV_PER_DAY


def onboard_g(coded):
    """On-board G from the 10-bit coding of `onboard_detection_af_xp.g_mag`: G = 21 - coded / 64."""
    return 21.0 - np.asarray(coded, dtype=float) / 64.0


def sep_arcsec(ra, dec, ra0: float, dec0: float):
    """Small-angle separation in arcsec (tangent plane; fine below a degree and away from the poles)."""
    dra = (np.asarray(ra, dtype=float) - ra0 + 180.0) % 360.0 - 180.0
    return 3600.0 * np.hypot(dra * np.cos(np.radians(dec0)), np.asarray(dec, dtype=float) - dec0)


# ---- reading tables into one layout -----------------------------------------------------------------------------------

# raw column names per layout: (transit id, time, magnitude, flux, flux error, number of CCD observations)
EPOCH_LAYOUTS = {
    "dr4": ("transit_id", "g_obs_time", "g_mag", "g_flux", "g_flux_error", "g_n_obs"),
    "dr3": ("transit_id", "g_transit_time", "g_transit_mag", "g_transit_flux", "g_transit_flux_error", "g_transit_n_obs"),
    "vizier": ("TransitID", "TimeG", "Gmag", "FG", "e_FG", "NG"),
}
EPOCH_COLS = ["transit_id", "t_mjd", "mag", "mag_err", "flux", "n_obs"]


def normalise_epoch(raw: pd.DataFrame, layout: str | dict | None = None) -> pd.DataFrame:
    """G-band rows of an epoch-photometry table as [transit_id, t_mjd, mag, mag_err, flux, n_obs], one per transit, rows
    without a flux kept (mag NaN). `layout` is a key of EPOCH_LAYOUTS, a dict {transit_id, time, mag, flux, flux_error,
    n_obs} of raw names, or None to recognise it. A row whose time is missing takes the time packed in its transit id."""
    if raw is None or len(raw) == 0:
        return pd.DataFrame({c: pd.Series(dtype="int64" if c == "transit_id" else "float64") for c in EPOCH_COLS})
    if isinstance(layout, dict):
        names = tuple(layout.get(k) for k in ("transit_id", "time", "mag", "flux", "flux_error", "n_obs"))
    elif layout is not None:
        names = EPOCH_LAYOUTS[layout]
    else:
        names = next((v for v in EPOCH_LAYOUTS.values() if v[0] in raw.columns and v[1] in raw.columns), None)
        if names is None:
            raise KeyError(f"unknown epoch-photometry layout; columns are {sorted(raw.columns)}")
    c_id, c_t, c_mag, c_flux, c_err, c_n = names
    missing = [c for c in (c_id, c_t) if c not in raw.columns]
    if missing:
        raise KeyError(f"epoch photometry lacks {missing}; columns are {sorted(raw.columns)}")
    num = lambda c: pd.to_numeric(raw[c], errors="coerce").to_numpy(float) if c in raw.columns else np.full(len(raw), np.nan)  # noqa: E731
    tid = pd.to_numeric(raw[c_id], errors="coerce").fillna(0).astype("int64").to_numpy()
    t = num(c_t) + GAIA_T0_MJD
    no_t = ~np.isfinite(t)
    if no_t.any():
        t = np.where(no_t, decode_transit_id(tid).t_gaia_mjd.to_numpy(), t)
    flux, err, mag = num(c_flux), num(c_err), num(c_mag)
    if c_flux not in raw.columns:           # a table with magnitudes only: a finite magnitude stands for a finite flux
        flux = np.where(np.isfinite(mag), 1.0, np.nan)
    mag = np.where(np.isfinite(flux) & (flux > 0), mag, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        mag_err = np.where(np.isfinite(err) & (flux > 0), 1.0857 * err / flux, np.nan)
    out = pd.DataFrame({"transit_id": tid, "t_mjd": t, "mag": mag, "mag_err": mag_err, "flux": flux, "n_obs": num(c_n)})
    return out.sort_values("t_mjd").reset_index(drop=True)


ONBOARD_NAMES = {"transit_id": "transit_id", "g_mag": "g_mag", "ra": "ra_low_precision", "dec": "dec_low_precision",
                 "virtual": "virtual_object_flag"}
ONBOARD_COLS = ["transit_id", "t_mjd", "g_onboard", "sep_arcsec", "fov", "ccd_row", "virtual"]


def normalise_onboard(raw: pd.DataFrame, ra0: float, dec0: float, names: dict | None = None) -> pd.DataFrame:
    """Rows of `onboard_detection_af_xp` as [transit_id, t_mjd (TCB at Gaia, from the id), g_onboard, sep_arcsec, fov,
    ccd_row, virtual]. Virtual objects (field-of-view code 3 or 4, or the flag set) are artificial windows, not
    detections; they are marked, and `classify` ignores them."""
    if raw is None or len(raw) == 0:
        return pd.DataFrame({c: pd.Series(dtype={"transit_id": "int64", "fov": "int64", "ccd_row": "int64", "virtual": "bool"}.get(c, "float64"))
                             for c in ONBOARD_COLS})
    n = {**ONBOARD_NAMES, **(names or {})}
    d = decode_transit_id(pd.to_numeric(raw[n["transit_id"]]).astype("int64"))
    flag = pd.to_numeric(raw[n["virtual"]], errors="coerce").fillna(0).to_numpy() != 0 if n["virtual"] in raw.columns \
        else np.zeros(len(raw), bool)
    out = pd.DataFrame({"transit_id": d.transit_id, "t_mjd": d.t_gaia_mjd,
                        "g_onboard": onboard_g(pd.to_numeric(raw[n["g_mag"]], errors="coerce")),
                        "sep_arcsec": sep_arcsec(raw[n["ra"]], raw[n["dec"]], ra0, dec0),
                        "fov": d.fov, "ccd_row": d.ccd_row, "virtual": flag | (d.fov.to_numpy() > 2)})
    return out.sort_values("t_mjd").reset_index(drop=True)


GOST_COLS = ["target", "t_mjd", "t_gaia_mjd", "fov", "ccd_row", "zeta_rad", "scan_angle_rad"]


def parse_gost(text: str) -> pd.DataFrame:
    """GOST's CSV export as [target, t_mjd (barycentric TCB), t_gaia_mjd (UTC at Gaia), fov (1 preceding, 2 following),
    ccd_row, zeta_rad (across-scan field angle), scan_angle_rad]. Raises ValueError on anything that is not the export."""
    import io
    raw = pd.read_csv(io.StringIO(text), skipinitialspace=True, dtype={0: str})
    cols = {c.split("[")[0].strip(): c for c in raw.columns}
    need = ["Target", "ObservationTimeAtGaia", "CcdRow", "zetaFieldAngle", "scanAngle", "Fov", "ObservationTimeAtBarycentre"]
    if any(k not in cols for k in need):
        raise ValueError(f"not a GOST export: columns {list(raw.columns)[:6]}")
    utc = pd.to_datetime(raw[cols["ObservationTimeAtGaia"]], utc=True)
    out = pd.DataFrame({
        "target": raw[cols["Target"]].astype(str).str.strip(),
        "t_mjd": raw[cols["ObservationTimeAtBarycentre"]].astype(float) - 2400000.5,
        "t_gaia_mjd": (utc - pd.Timestamp("1858-11-17", tz="UTC")).dt.total_seconds() / 86400.0,
        "fov": np.where(raw[cols["Fov"]].astype(str).str.strip().str.upper().eq("FOVP"), 1, 2),
        "ccd_row": raw[cols["CcdRow"]].astype(int),
        "zeta_rad": raw[cols["zetaFieldAngle"]].astype(float),
        "scan_angle_rad": raw[cols["scanAngle"]].astype(float)})
    return out.sort_values(["target", "t_mjd"]).reset_index(drop=True)


# ---- when should the star have been seen? -----------------------------------------------------------------------------

def nearest_comparison(stars: pd.DataFrame, target_mag: float, n: int = 12, max_dmag: float = 2.0,
                       min_sep_arcsec: float = 3.0) -> pd.DataFrame:
    """The `n` nearest stars within `max_dmag` of the target's magnitude, from [source_id, sep_arcsec, mag]. Stars
    closer than `min_sep_arcsec` are left out: they share the star's window and its fate."""
    s = stars[(stars.sep_arcsec >= min_sep_arcsec) & np.isfinite(stars.mag) & ((stars.mag - target_mag).abs() <= max_dmag)]
    return s.sort_values("sep_arcsec").head(n).reset_index(drop=True)


CLOCK_COLS = ["t_mjd", "n_seen", "n_stars", "frac_seen", "seen"]


def field_clock(times: pd.DataFrame, n_stars: int | None = None, gap_d: float = 0.01) -> pd.DataFrame:
    """Scans of the field, from the transit times of comparison stars: rows [source_id, t_mjd] of their epoch photometry
    (any row counts, flux or not: the scan happened). Times closer than `gap_d` are one scan. Returns, per scan,
    [t_mjd (median), n_seen (distinct stars), n_stars, frac_seen, seen (tuple of ids)]."""
    if times is None or len(times) == 0:
        return pd.DataFrame(columns=CLOCK_COLS)
    d = times[np.isfinite(times.t_mjd)].sort_values("t_mjd")
    n_all = int(n_stars if n_stars is not None else d.source_id.nunique())
    grp = (d.t_mjd.diff() > gap_d).cumsum().to_numpy()
    rows = []
    for _, g in d.groupby(grp):
        ids = tuple(sorted(set(g.source_id)))
        rows.append((float(g.t_mjd.median()), len(ids), n_all, len(ids) / n_all if n_all else np.nan, ids))
    return pd.DataFrame(rows, columns=CLOCK_COLS)


EXPECTED_COLS = ["t_mjd", "in_gost", "in_clock", "source", "n_seen", "n_stars", "clock_frac", "seen", "fov", "ccd_row",
                 "zeta_rad", "dt_clock_s"]


def expected_transits(gost: pd.DataFrame | None, clock: pd.DataFrame | None, interval: tuple[float, float], *,
                      tol_d: float = 0.02, min_frac: float = 0.5) -> pd.DataFrame:
    """Every time the star should have crossed a field of view in `interval` (MJD), from two independent witnesses.

    `gost` is the forecast for this star (`parse_gost` rows); `clock` is `field_clock` of its comparison stars. A clock
    scan counts when at least `min_frac` of the comparison stars were seen in it. `source` says who vouches for the row:
      both        forecast, and the comparison stars were seen
      gost_only   forecast, and the comparison stars were NOT seen (a gap, dead time, or the forecast is wrong there)
      clock_only  not forecast, yet most comparison stars were seen (the star sat at the edge of the forecast field)
      gost_blind  forecast, and there are no comparison stars to ask
    Clock scans seen by fewer than `min_frac` and not forecast are dropped: the field edge crossed the comparison stars,
    not the star. `reconcile` counts all of it."""
    t0, t1 = interval
    g = gost[(gost.t_mjd >= t0) & (gost.t_mjd <= t1)].sort_values("t_mjd").reset_index(drop=True) if gost is not None and len(gost) \
        else pd.DataFrame(columns=GOST_COLS)
    c = clock[(clock.t_mjd >= t0) & (clock.t_mjd <= t1)].sort_values("t_mjd").reset_index(drop=True) if clock is not None and len(clock) \
        else pd.DataFrame(columns=CLOCK_COLS)
    have_clock = clock is not None and len(clock) > 0 and int(clock.n_stars.max()) > 0
    n_stars = int(clock.n_stars.max()) if have_clock else 0
    ct = c.t_mjd.to_numpy(float)
    used = np.zeros(len(c), bool)
    rows = []
    for r in g.itertuples():
        j = int(np.argmin(np.abs(ct - r.t_mjd))) if len(ct) else -1
        hit = j >= 0 and abs(ct[j] - r.t_mjd) <= tol_d and not used[j]
        if hit:
            used[j] = True
            cj = c.iloc[j]
            ok = cj.frac_seen >= min_frac
            rows.append((r.t_mjd, True, bool(ok), "both" if ok else "gost_only", int(cj.n_seen), n_stars, float(cj.frac_seen),
                         cj.seen, r.fov, r.ccd_row, r.zeta_rad, 86400.0 * (cj.t_mjd - r.t_mjd)))
        else:
            rows.append((r.t_mjd, True, False, "gost_only" if have_clock else "gost_blind", 0, n_stars,
                         0.0 if have_clock else np.nan, (), r.fov, r.ccd_row, r.zeta_rad, np.nan))
    for j in np.flatnonzero(~used):
        cj = c.iloc[j]
        if cj.frac_seen >= min_frac:
            rows.append((cj.t_mjd, False, True, "clock_only", int(cj.n_seen), n_stars, float(cj.frac_seen), cj.seen,
                         0, 0, np.nan, np.nan))
    out = pd.DataFrame(rows, columns=EXPECTED_COLS).sort_values("t_mjd").reset_index(drop=True)
    out.attrs["clock_partial"] = int(sum(1 for j in np.flatnonzero(~used) if c.iloc[j].frac_seen < min_frac))
    out.attrs["have_gost"] = gost is not None and len(gost) > 0
    out.attrs["have_clock"] = have_clock
    return out


def reconcile(expected: pd.DataFrame, max_disagree: float = 0.25) -> dict:
    """How well the forecast and the field clock agree, in counts and one sentence. They "disagree" when more than
    `max_disagree` of the rows either witness could vouch for are vouched for by one only."""
    n = expected.source.value_counts().to_dict() if len(expected) else {}
    both, g_only, c_only, blind = (int(n.get(k, 0)) for k in ("both", "gost_only", "clock_only", "gost_blind"))
    out = {"both": both, "gost_only": g_only, "clock_only": c_only, "gost_blind": blind,
           "clock_partial_dropped": int(expected.attrs.get("clock_partial", 0)),
           "median_abs_dt_clock_s": float(expected.dt_clock_s.abs().median()) if both else None}
    if not expected.attrs.get("have_gost", True):
        out.update(agree=None, statement="no forecast: expected transits come from the comparison stars alone")
    elif blind and not (both or g_only or c_only):
        out.update(agree=None, statement="no comparison stars: expected transits come from the forecast alone, and a "
                                         "missing transit cannot be told from a scan that did not happen")
    else:
        tot = both + g_only + c_only
        frac = (g_only + c_only) / tot if tot else 0.0
        out.update(agree=bool(frac <= max_disagree), disagree_fraction=round(frac, 3),
                   statement=(f"forecast and field clock agree on {both} of {tot} transits; {g_only} forecast without "
                              f"the comparison stars being seen, {c_only} seen without a forecast"
                              + ("" if frac <= max_disagree else ": THEY DISAGREE, do not read absences here")))
    return out


# ---- what was recorded at each expected transit? ----------------------------------------------------------------------

def scan_limit(mags, detected, *, bin_mag: float = 0.75, min_n: int = 3, min_frac: float = 0.5) -> tuple[float, int, str]:
    """The limiting magnitude of one scan, from comparison stars of known mean magnitude: the faintest magnitude m at which
    at least `min_frac` of the stars within `bin_mag` brighter than m were detected, with at least `min_n` such stars
    ("binned"). With too few stars for that, the faintest star detected ("faintest"). No star detected: (nan, 0, "none").
    A star absent from this scan was fainter than this, to the extent that it behaves like its neighbours."""
    m = np.asarray(mags, dtype=float)
    d = np.asarray(detected, dtype=bool) & np.isfinite(m)
    if not d.any():
        return float("nan"), 0, "none"
    best = float("nan")
    for x in np.sort(m[d])[::-1]:
        sel = np.isfinite(m) & (m <= x) & (m > x - bin_mag)
        if sel.sum() >= min_n and d[sel].mean() >= min_frac:
            best = float(x)
            break
    if np.isfinite(best):
        return best, int(d.sum()), "binned"
    return float(m[d].max()), int(d.sum()), "faintest"


def calibrate_onboard(onboard_mag, catalogue_mag, edges=(5, 13, 16, 18, 19, 20, 21.5)) -> pd.DataFrame:
    """Offset and robust scatter of the on-board magnitude against a calibrated one, in magnitude bins, from detections
    that ARE matched (same transit id in an epoch table). Rows [lo, hi, n, offset, sigma]; bins with fewer than 5 pairs
    are left out. `classify` uses it to give an unmatched detection a calibrated magnitude and an uncertainty."""
    a, b = np.asarray(onboard_mag, float), np.asarray(catalogue_mag, float)
    ok = np.isfinite(a) & np.isfinite(b)
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        s = ok & (a >= lo) & (a < hi)
        if s.sum() >= 5:
            diff = a[s] - b[s]
            off = float(np.median(diff))
            rows.append((lo, hi, int(s.sum()), off, float(1.4826 * np.median(np.abs(diff - off)))))
    return pd.DataFrame(rows, columns=["lo", "hi", "n", "offset", "sigma"])


@dataclass(frozen=True)
class Params:
    tol_d: float = 0.02               # an epoch row within this of an expected time is that transit (barycentric both)
    tol_onboard_d: float = 0.03       # on-board times are at Gaia: allow 0.006 d of light travel on top of tol_d
    r_arcsec: float = 1.5             # how close a detection or another source must be to be "at the star's position"
    nearby_arcsec: float = 60.0       # on-board detections of anything this close show that the scan covered the star
    faint_mag: float = 0.3            # fainter than baseline by more than this is "faint"
    faint_sigma: float = 5.0          # ... and by more than this many of its own errors
    min_frac: float = 0.5             # comparison stars seen for a scan to count as covering the star
    onboard_sigma: float = 0.3        # ASSUMED uncertainty of an on-board magnitude when no calibration is passed
    baseline_before: float | None = None   # baseline = median of the star's transits before this MJD (None: all)


LC_COLS = ["t_mjd", "cls", "mag", "mag_err", "delta_mag", "limit_mag", "limit_method", "onboard_mag", "onboard_mag_err",
           "onboard_sep", "other_source_id", "transit_id", "source", "in_gost", "in_clock", "clock_frac", "n_seen",
           "n_stars", "n_onboard_nearby", "fov", "ccd_row", "zeta_rad", "note"]


def baseline_mag(target: pd.DataFrame, before: float | None = None) -> float:
    m = target[np.isfinite(target.mag) & ((target.t_mjd < before) if before is not None else True)].mag
    return float(m.median()) if len(m) else float("nan")


class _Row:
    """One row of a frame with each value in its column's own type. `frame.iloc[i]` would turn a 17-digit transit id or a
    19-digit source id into a float when the frame also holds floats."""

    def __init__(self, frame: pd.DataFrame, i: int):
        for c in frame.columns:
            setattr(self, c, frame[c].iloc[i])


def _row(frame: pd.DataFrame, i: int) -> _Row:
    return _Row(frame, i)


def _near(t_sorted: np.ndarray, t: float, tol: float) -> int:
    """Index of the entry of a sorted array nearest `t` if within `tol`, else -1."""
    if len(t_sorted) == 0:
        return -1
    j = int(np.searchsorted(t_sorted, t))
    best = min((k for k in (j - 1, j) if 0 <= k < len(t_sorted)), key=lambda k: abs(t_sorted[k] - t))
    return best if abs(t_sorted[best] - t) <= tol else -1


def classify(expected: pd.DataFrame, target: pd.DataFrame, *, onboard: pd.DataFrame | None = None,
             others: pd.DataFrame | None = None, stars: pd.DataFrame | None = None, baseline: float | None = None,
             onboard_cal: pd.DataFrame | None = None, params: Params = Params()) -> pd.DataFrame:
    """The absence light curve: one row per expected transit, with what was recorded and its class (module docstring).

    expected  `expected_transits` output.
    target    the star's epoch photometry (`normalise_epoch`).
    onboard   `normalise_onboard` rows around the star, or None if the table is not available (then no transit can be
              `unmatched_detection`, and the output's attrs say so).
    others    transits of OTHER source ids near the star: [source_id, t_mjd, mag, sep_arcsec, transit_id]; only those
              within `r_arcsec` can make a `second_source`.
    stars     comparison stars [source_id, mag]: the ids in `expected.seen`, for the limiting magnitude.
    baseline  the star's normal magnitude; default the median of its transits (before `params.baseline_before`).
    Precedence: a row of the star's own table; else another source at its position; else an unmatched on-board
    detection; else the coverage decides between no_detection, no_coverage and unknown_coverage."""
    p = params
    base = baseline if baseline is not None else baseline_mag(target, p.baseline_before)
    tgt = target.sort_values("t_mjd").reset_index(drop=True)
    tt = tgt.t_mjd.to_numpy(float)
    known_ids = set(tgt.transit_id.astype("int64")) - {0}
    if others is not None and len(others):
        others = others.assign(transit_id=pd.to_numeric(others.transit_id, errors="coerce").fillna(0).astype("int64"))
        oth = others[(others.sep_arcsec <= p.r_arcsec)].sort_values("t_mjd").reset_index(drop=True)
    else:
        oth = pd.DataFrame(columns=["source_id", "t_mjd", "mag", "sep_arcsec", "transit_id"])
    ot = oth.t_mjd.to_numpy(float)
    other_ids = set(others.transit_id) - {0} if others is not None and len(others) else set()
    have_onb = onboard is not None
    onb = onboard[~onboard.virtual].sort_values("t_mjd").reset_index(drop=True) if have_onb and len(onboard) \
        else pd.DataFrame(columns=ONBOARD_COLS)
    onb_t = onb.t_mjd.to_numpy(float)
    # sources near the star that the on-board table does record at other times: their silence means no scan
    onb_has_neighbours = bool(len(onb) and ((onb.sep_arcsec > p.r_arcsec) & (onb.sep_arcsec <= p.nearby_arcsec)).any())
    star_mag = dict(zip(stars.source_id, stars.mag, strict=False)) if stars is not None and len(stars) else {}
    used_target: set[int] = set()
    rows = []
    for e in expected.itertuples():
        rec = dict.fromkeys(LC_COLS, np.nan)
        rec.update(t_mjd=e.t_mjd, source=e.source, in_gost=e.in_gost, in_clock=e.in_clock, clock_frac=e.clock_frac,
                   n_seen=e.n_seen, n_stars=e.n_stars, fov=e.fov, ccd_row=e.ccd_row, zeta_rad=e.zeta_rad, note="", limit_method="",
                   other_source_id="", transit_id=0, n_onboard_nearby=np.nan)
        near = onb[(np.abs(onb_t - e.t_mjd) <= p.tol_onboard_d)] if len(onb) else onb
        if have_onb:
            rec["n_onboard_nearby"] = int(((near.sep_arcsec > p.r_arcsec) & (near.sep_arcsec <= p.nearby_arcsec)).sum())
        j = _near(tt, e.t_mjd, p.tol_d)
        k = _near(ot, e.t_mjd, p.tol_d)
        at_star = near[near.sep_arcsec <= p.r_arcsec]
        free = at_star[~at_star.transit_id.isin(known_ids | other_ids)]
        if j >= 0 and j not in used_target:
            used_target.add(j)
            row = _row(tgt, j)
            rec.update(transit_id=int(row.transit_id), mag=row.mag, mag_err=row.mag_err)
            if not np.isfinite(row.mag):
                rec.update(cls="matched_no_flux", note="row listed without a G flux")
            else:
                d = row.mag - base
                err = row.mag_err if np.isfinite(row.mag_err) else 0.0
                rec.update(delta_mag=d, cls="matched_faint" if (d > p.faint_mag and d > p.faint_sigma * err) else "matched_normal")
        elif k >= 0:
            row = _row(oth, k)
            rec.update(cls="second_source", other_source_id=str(row.source_id), mag=row.mag,
                       delta_mag=row.mag - base if np.isfinite(row.mag) else np.nan,
                       transit_id=int(row.transit_id),
                       note="" if np.isfinite(row.mag) else "the other source's transit has no G flux")
        elif len(free):
            row = _row(free, int(np.argmin(free.sep_arcsec.to_numpy())))
            m, s, how = _calibrated(row.g_onboard, onboard_cal, p.onboard_sigma)
            rec.update(cls="unmatched_detection", onboard_mag=m, onboard_mag_err=s, onboard_sep=row.sep_arcsec,
                       transit_id=int(row.transit_id), delta_mag=m - base, note=how)
        else:
            covered_clock = bool(e.in_clock)
            covered_onb = have_onb and rec["n_onboard_nearby"] >= 1
            if covered_clock or covered_onb:
                ids = [s for s in star_mag]
                lim, _, how = scan_limit([star_mag[s] for s in ids], [s in set(e.seen) for s in ids]) if ids and covered_clock \
                    else (float("nan"), 0, "none")
                rec.update(cls="no_detection", limit_mag=lim, limit_method=how,
                           note="" if covered_clock else "coverage from on-board detections nearby only")
            elif (e.n_stars and e.n_stars > 0) or onb_has_neighbours:
                rec.update(cls="no_coverage", note=f"{int(e.n_seen)} of {int(e.n_stars)} comparison stars seen" if e.n_stars else
                           "no on-board detection of anything nearby at this time")
            else:
                rec.update(cls="unknown_coverage")
        if len(at_star) and rec["cls"] in MATCHED + ("second_source",):
            row = _row(at_star, int(np.argmin(at_star.sep_arcsec.to_numpy())))
            rec.update(onboard_mag=row.g_onboard, onboard_sep=row.sep_arcsec)   # raw on-board value, for the record
        rows.append(rec)
    out = pd.DataFrame(rows, columns=LC_COLS)
    out.attrs.update(baseline=base, have_onboard=have_onb, n_target_rows=len(tgt),
                     n_target_rows_unexpected=int(len(tgt) - len(used_target)))
    return out


def _calibrated(g: float, cal: pd.DataFrame | None, default_sigma: float) -> tuple[float, float, str]:
    if cal is not None and len(cal):
        hit = cal[(cal.lo <= g) & (g < cal.hi)]
        if len(hit):
            r = hit.iloc[0]
            return float(g - r.offset), float(max(r.sigma, 1 / 64)), f"on-board magnitude calibrated on {int(r.n)} matched detections"
    return float(g), default_sigma, "on-board magnitude uncalibrated; uncertainty assumed"


# ---- runs of faint or absent transits ---------------------------------------------------------------------------------

@dataclass(frozen=True)
class LossModel:
    """Why an ordinary star misses an expected transit, as two numbers measured on DR3 (hunt H-0026): `p_loss`, the chance
    that a transit the comparison stars vouch for is missing from the star's own table; and `p_repeat`, the chance that
    the next expected transit is missing too, given this one was (losses cluster). `DR3_LOSS` below holds the measured
    values; the bare defaults are placeholders."""
    p_loss: float = 0.05
    p_repeat: float = 0.2
    source: str = "placeholder"

    def run_probability(self, n_transits: int) -> float:
        """Chance that a given expected transit starts a run of at least `n_transits` consecutive mundane losses."""
        return float(self.p_loss * self.p_repeat ** max(n_transits - 1, 0)) if n_transits >= 1 else 1.0

    def false_alarms(self, n_transits: int, n_expected: int) -> float:
        """Expected number of such runs in one star's `n_expected` transits."""
        return float(max(n_expected - n_transits + 1, 0) * self.run_probability(n_transits))


# Measured on Gaia DR3 by hunt H-0026 (hunts/H-0026/work/rehearsal_fields.json): 309 stars of G 11-15.5 in 9 fields, 16,146
# expected transits vouched for by both GOST and the comparison stars. 750 were missing from the star's own table
# (4.65%, 95% interval 4.33-4.98%); after a loss the next expected transit was lost 31 times in 739 (4.2%): losses do not
# cluster. No run of three. These are DR3's rates for stars DR3 called variable; DR4's must be re-measured on the day.
DR3_LOSS = LossModel(p_loss=0.0465, p_repeat=0.042, source="H-0026, Gaia DR3, 309 stars, 16,146 transits")

EVENT_COLS = ["t_first", "t_last", "start_after", "start_before", "end_after", "end_before", "n_transits", "n_absent",
              "n_measured", "n_visits", "n_periods", "depth_min", "depth_max", "depth_limit", "classes",
              "p_mundane_run", "expected_false_runs"]


def events(lc: pd.DataFrame, *, model: LossModel | None = None, visit_gap_d: float = 1.0, period_gap_d: float = 4.0) -> pd.DataFrame:
    """Runs of consecutive expected transits in which the star was faint or absent. Rows without information
    (no_coverage, unknown_coverage) neither break a run nor count towards it; a matched_normal or matched_no_flux row
    ends it. Per run:
      t_first, t_last            the first and last faint-or-absent transit
      start_after, start_before  the fade began between the last normal transit before the run (NaN: none) and t_first
      end_after, end_before      it ended between t_last and the first normal transit after (NaN: none, still going)
      n_transits                 faint-or-absent transits; n_absent of them no_detection; n_measured with a magnitude
      n_visits, n_periods        groups of them separated by more than `visit_gap_d` / `period_gap_d` days: transits in
                                 one visit share a scan direction and a day, so visits are the independent count
      depth_min, depth_max       range of measured depths (mag below baseline), from matched or on-board magnitudes
      depth_limit                for the absences: the star was at least this much below baseline (the smallest of the
                                 scans' limits, i.e. what all of them support); NaN if no scan gives a limit
      p_mundane_run, expected_false_runs   for runs made only of absences, from `model` (NaN without one, or when any
                                 transit of the run carries a measurement: a measured faint star is not a lost transit)"""
    base = lc.attrs.get("baseline", np.nan)
    info = lc[~lc.cls.isin(SILENT)].reset_index(drop=True)
    is_dim = info.cls.isin(DIM).to_numpy()
    # a second source as bright as the star is a relabelled ordinary transit, not a dimming
    bright_other = (info.cls == "second_source") & np.isfinite(info.delta_mag) & (info.delta_mag <= 0.3)
    is_dim &= ~bright_other.to_numpy()
    rows, i, n = [], 0, len(info)
    n_expected = int(n)
    while i < n:
        if not is_dim[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and is_dim[j + 1]:
            j += 1
        run = info.iloc[i:j + 1]
        t = run.t_mjd.to_numpy(float)
        depths = run.delta_mag[np.isfinite(run.delta_mag)].to_numpy(float)
        lims = (run.limit_mag[(run.cls == "no_detection") & np.isfinite(run.limit_mag)] - base).to_numpy(float)
        only_absent = bool((run.cls == "no_detection").all())
        k = len(run)
        rows.append(dict(
            t_first=t[0], t_last=t[-1],
            start_after=float(info.t_mjd.iloc[i - 1]) if i > 0 else np.nan, start_before=t[0],
            end_after=t[-1], end_before=float(info.t_mjd.iloc[j + 1]) if j + 1 < n else np.nan,
            n_transits=k, n_absent=int((run.cls == "no_detection").sum()), n_measured=int(len(depths)),
            n_visits=int(1 + (np.diff(t) > visit_gap_d).sum()), n_periods=int(1 + (np.diff(t) > period_gap_d).sum()),
            depth_min=float(depths.min()) if len(depths) else np.nan, depth_max=float(depths.max()) if len(depths) else np.nan,
            depth_limit=float(lims.min()) if len(lims) else np.nan,
            classes=",".join(f"{c}:{v}" for c, v in run.cls.value_counts().items()),
            p_mundane_run=model.run_probability(k) if model and only_absent else np.nan,
            expected_false_runs=model.false_alarms(k, n_expected) if model and only_absent else np.nan))
        i = j + 1
    return pd.DataFrame(rows, columns=EVENT_COLS)


def summarise(lc: pd.DataFrame, ev: pd.DataFrame | None = None) -> dict:
    """Counts per class, the completeness of the light curve, and the deepest event."""
    n = lc.cls.value_counts().to_dict() if len(lc) else {}
    informative = int(sum(v for k, v in n.items() if k not in SILENT))
    out = {"n_expected": int(len(lc)), "n_informative": informative, **{c: int(n.get(c, 0)) for c in CLASSES},
           "baseline": lc.attrs.get("baseline"), "have_onboard": lc.attrs.get("have_onboard"),
           "n_target_rows": lc.attrs.get("n_target_rows"), "n_target_rows_unexpected": lc.attrs.get("n_target_rows_unexpected"),
           "matched_fraction": round(sum(n.get(c, 0) for c in MATCHED) / informative, 4) if informative else None}
    if ev is not None:
        out["n_events"] = int(len(ev))
        if len(ev):
            best = ev.sort_values(["n_visits", "n_transits"], ascending=False).iloc[0]
            out["longest_event"] = {k: (None if isinstance(v, float) and not np.isfinite(v) else (v.item() if hasattr(v, "item") else v))
                                    for k, v in best.items()}
    return out


# ---- a synthetic Gaia DR4 for one star --------------------------------------------------------------------------------

@dataclass
class SimStar:
    source_id: int
    sep_arcsec: float       # from the target (0 for the target itself)
    pa_deg: float
    mag: float


@dataclass
class SimConfig:
    """A star with a dimming event under a real scanning pattern, and what Gaia's processing did with it.

    xm_mode   "ok": faint transits stay matched to the star (its light curve shows the event);
              "unmatched": transits more than `split_mag` below normal are matched to nothing (on-board record only);
              "second_source": they are given a new source id at the star's position; that source is in
                 all_source_astrometry as the loser of a duplication, with epoch astrometry and, if
                 `second_has_photometry`, epoch photometry;
              "no_flux": they stay in the star's table as rows without a flux.
    p_loss    chance that any one transit of any star is lost for mundane reasons (it stays in the on-board record with
              probability `p_onboard_keep`).
    gaps      times (MJD) of scans that did not happen for anybody: no rows anywhere.
    onboard   False: the release has no on-board detection table."""
    dimming: tuple = ()                 # (t_start, t_end, depth_mag) boxes; depths add
    xm_mode: str = "unmatched"
    split_mag: float = 2.0
    second_has_photometry: bool = False
    p_loss: float = 0.0
    p_onboard_keep: float = 1.0
    gaps: tuple = ()
    detect_limit: float = 20.7
    onboard: bool = True
    onboard_sigma: float = 0.15
    onboard_offset: float = 0.0
    phot_sigma: float = 0.003
    seed: int = 0
    comparison: list = field(default_factory=list)   # SimStar rows


def simulate(scans: pd.DataFrame, target: SimStar, ra: float, dec: float, cfg: SimConfig) -> dict:
    """Synthetic DR4-format tables for `target` at (ra, dec) and `cfg.comparison` stars under the scanning pattern `scans`
    (`parse_gost` rows: t_mjd, fov, ccd_row). Returns {"epoch_photometry": {source_id: table}, "epoch_astrometry":
    {source_id: table}, "onboard_detection_af_xp", "all_source_astrometry", "all_source_photometry", "truth"} with the
    draft data model's column names. Times follow Gaia's conventions: `g_obs_time` is barycentric, the time packed in a
    transit id is at Gaia (offset by an annual light-travel term of up to 0.0055 d). Zero point: G 25.6874 = 1 e-/s."""
    rng = np.random.default_rng(cfg.seed)
    second_id = int(target.source_id) + 1024
    stars = [target] + list(cfg.comparison)
    phot: dict[int, list] = {int(s.source_id): [] for s in stars}
    astro: dict[int, list] = {int(s.source_id): [] for s in stars}
    onb, truth = [], []

    def pos(s: SimStar) -> tuple[float, float]:
        pa = np.radians(s.pa_deg)
        return (ra + s.sep_arcsec / 3600.0 * np.sin(pa) / np.cos(np.radians(dec)), dec + s.sep_arcsec / 3600.0 * np.cos(pa))

    def phot_row(sid: int, tid: int, t: float, mag: float, flux_ok: bool = True) -> dict:
        m = mag + rng.normal(0, cfg.phot_sigma + 0.02 * 10 ** (0.4 * (mag - 20)))
        flux = 10 ** (-0.4 * (m - 25.6874))
        err = flux * (cfg.phot_sigma + 0.02 * 10 ** (0.4 * (mag - 20))) / 1.0857
        if not flux_ok:
            return dict(source_id=sid, transit_id=tid, g_n_obs=0, g_obs_time=t - GAIA_T0_MJD, g_flux=np.nan,
                        g_flux_error=np.nan, g_flux_over_error=np.nan, g_mag=np.nan)
        return dict(source_id=sid, transit_id=tid, g_n_obs=9, g_obs_time=t - GAIA_T0_MJD, g_flux=flux, g_flux_error=err,
                    g_flux_over_error=flux / err, g_mag=m)

    for sc in scans.sort_values("t_mjd").itertuples():
        t = float(sc.t_mjd)
        if any(abs(t - g) < 0.02 for g in cfg.gaps):
            truth.append(dict(t_mjd=t, true_mag=np.nan, fate="gap"))
            continue
        t_gaia = t - 0.0055 * np.sin(2 * np.pi * (t - 57000.0) / 365.25)
        for s in stars:
            is_target = s is target
            depth = sum(d for a, b, d in cfg.dimming if a <= t <= b) if is_target else 0.0
            mag = s.mag + depth
            p_det = float(np.clip((cfg.detect_limit + 0.3 - mag) / 0.6, 0, 1))
            detected = rng.random() < p_det
            lost = rng.random() < cfg.p_loss
            tid = encode_transit_id(t_gaia + rng.uniform(-2e-4, 2e-4), sc.fov, max(int(sc.ccd_row), 1), int(rng.integers(20, 1900)))
            fate = "matched"
            if not detected:
                fate = "undetected"
            elif lost:
                fate = "lost"
            elif is_target and depth > cfg.split_mag and cfg.xm_mode != "ok":
                fate = cfg.xm_mode
            if is_target:
                truth.append(dict(t_mjd=t, true_mag=mag, fate=fate))
            if not detected:
                continue
            if cfg.onboard and (not lost or rng.random() < cfg.p_onboard_keep):
                r, d = pos(s)
                onb.append(dict(solution_id=0, transit_id=tid, res_ref_time=0, g_class=3 if mag > 16 else 2 if mag > 13 else 1,
                                xp_offset=0, g_priority=0, sp_variant=24,
                                g_mag=int(np.clip(round(64 * (21 - (mag + cfg.onboard_offset + rng.normal(0, cfg.onboard_sigma)))), 0, 1023)),
                                ra_low_precision=np.float32(r + rng.normal(0, 0.08) / 3600 / np.cos(np.radians(dec))),
                                dec_low_precision=np.float32(d + rng.normal(0, 0.08) / 3600), virtual_object_flag=0))
            if fate == "matched":
                phot[int(s.source_id)].append(phot_row(int(s.source_id), tid, t, mag))
                astro[int(s.source_id)].append(dict(source_id=int(s.source_id), transit_id=tid))
            elif fate == "no_flux":
                phot[int(s.source_id)].append(phot_row(int(s.source_id), tid, t, mag, flux_ok=False))
            elif fate == "second_source":
                astro.setdefault(second_id, []).append(dict(source_id=second_id, transit_id=tid))
                if cfg.second_has_photometry:
                    phot.setdefault(second_id, []).append(phot_row(second_id, tid, t, mag))
    cols = ["source_id", "transit_id", "g_n_obs", "g_obs_time", "g_flux", "g_flux_error", "g_flux_over_error", "g_mag"]
    has_second = second_id in astro
    a_rows, p_rows = [], []
    for s in stars:
        r, d = pos(s)
        dup = has_second and s is target
        a_rows.append(dict(source_id=int(s.source_id), ra=r, dec=d, quality_flag=0, duplicated_source=dup,
                           astrometric_duplicate_source_id=int(s.source_id) if dup else pd.NA,
                           matched_transits=len(astro[int(s.source_id)]), raw_g_mean_mag=s.mag, in_gaia_source=True))
        p_rows.append(dict(source_id=int(s.source_id), phot_g_mean_mag=s.mag, phot_g_n_obs=9 * len(phot[int(s.source_id)])))
    if has_second:
        faint = target.mag + max((d for _, _, d in cfg.dimming), default=0.0)
        a_rows.append(dict(source_id=second_id, ra=ra + 0.05 / 3600, dec=dec, quality_flag=8, duplicated_source=True,
                           astrometric_duplicate_source_id=int(target.source_id), matched_transits=len(astro[second_id]),
                           raw_g_mean_mag=faint, in_gaia_source=False))
        p_rows.append(dict(source_id=second_id, phot_g_mean_mag=faint if cfg.second_has_photometry else np.nan,
                           phot_g_n_obs=9 * len(phot.get(second_id, []))))
    return {"epoch_photometry": {k: pd.DataFrame(v, columns=cols) for k, v in phot.items()},
            "epoch_astrometry": {k: pd.DataFrame(v, columns=["source_id", "transit_id"]) for k, v in astro.items()},
            "onboard_detection_af_xp": pd.DataFrame(onb) if cfg.onboard else None,
            "all_source_astrometry": pd.DataFrame(a_rows), "all_source_photometry": pd.DataFrame(p_rows),
            "truth": pd.DataFrame(truth), "second_source_id": second_id if has_second else None}


def lightcurve_from_tables(tables: dict, target_id: int, ra: float, dec: float, gost: pd.DataFrame | None,
                           interval: tuple[float, float], *, comparison_ids: list[int] | None = None,
                           params: Params = Params()) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """The whole chain on a set of DR4-format tables (the simulator's, or real ones laid out the same way): field clock
    from the comparison stars, expected transits, on-board calibration from matched detections, classification.
    Returns (absence light curve, expected transits, reconcile report)."""
    ep = {int(k): normalise_epoch(v) for k, v in tables["epoch_photometry"].items()}
    asa = tables["all_source_astrometry"]
    aph = tables["all_source_photometry"].set_index("source_id").phot_g_mean_mag
    seps = dict(zip(asa.source_id.astype("int64"), sep_arcsec(asa.ra, asa.dec, ra, dec), strict=True))
    target = ep.get(int(target_id), normalise_epoch(None))
    comp = comparison_ids if comparison_ids is not None else [s for s in ep if s != int(target_id) and seps.get(s, 0) > params.r_arcsec]
    times = pd.concat([ep[s][["t_mjd"]].assign(source_id=s) for s in comp if s in ep and len(ep[s])], ignore_index=True) \
        if any(s in ep and len(ep[s]) for s in comp) else None
    clock = field_clock(times, n_stars=len(comp))
    exp = expected_transits(gost, clock, interval, tol_d=params.tol_d, min_frac=params.min_frac)
    stars = pd.DataFrame({"source_id": comp, "mag": [float(aph.get(s, np.nan)) for s in comp]})
    # other source ids at the star's position: their photometry rows, and astrometry-only transits (time from the id)
    near_ids = [int(s) for s, v in seps.items() if s != int(target_id) and v <= params.r_arcsec]
    parts = []
    for s in near_ids:
        have = set()
        if s in ep and len(ep[s]):
            parts.append(ep[s][["t_mjd", "mag", "transit_id"]].assign(source_id=s, sep_arcsec=seps[s]))
            have = set(ep[s].transit_id)
        ea = tables.get("epoch_astrometry", {}).get(s)
        if ea is not None and len(ea):
            d = decode_transit_id(ea.transit_id.astype("int64"))
            d = d[~d.transit_id.isin(have)]
            parts.append(pd.DataFrame({"t_mjd": d.t_gaia_mjd, "mag": np.nan, "transit_id": d.transit_id, "source_id": s,
                                       "sep_arcsec": seps[s]}))
    others = pd.concat(parts, ignore_index=True) if parts else None
    raw_onb = tables.get("onboard_detection_af_xp")
    onb = normalise_onboard(raw_onb, ra, dec) if raw_onb is not None else None
    cal = None
    if onb is not None and len(onb):
        allrows = pd.concat([v[["transit_id", "mag"]] for v in ep.values() if len(v)], ignore_index=True)
        m = onb.merge(allrows, on="transit_id")
        cal = calibrate_onboard(m.g_onboard, m.mag)
    lc = classify(exp, target, onboard=onb, others=others, stars=stars, onboard_cal=cal, params=params)
    return lc, exp, reconcile(exp)
