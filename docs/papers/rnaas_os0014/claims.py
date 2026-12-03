"""Receipts for the OS-0014 research note: `uv run oddsky paper-check docs/papers/rnaas_os0014/claims.py`.

Each number in the text is recomputed here from the tables in data/ (cut from the case by build_receipts.py). Numbers
that cannot be recomputed from those tables are declared `external` with where they come from, and are listed in every
report: the referee should look hardest at those.
"""
import json

import numpy as np
import pandas as pd

DOCUMENT = "../RNAAS_OS-0014_draft.md"
CASE = "cases/OS-0014/case.yaml"
PRE = 57800.0      # "normal" is the median before this date
T_DR4 = 55197.0    # Gaia epoch times are days from this MJD
STAR = 6733428488637673984
RA, DEC = 278.275875, -36.120292
R_SUN_KM, AU_KM, GM_SUN = 6.957e5, 1.495979e8, 1.32712e11


def most_dimming(u, k, n=1201, half=2.4):
    """The most that ANY fixed pattern of opacity (0 <= T <= 1, any shape) can dim a limb-darkened disc when it moves
    k pixels: integral of max(0, I(q) - I(q + d)). Derivation and a test against 4,000 random screens are in
    checks/speed_bound.py. Returns the bound and the pixel size in stellar radii."""
    x = np.linspace(-half, half, n)
    X, Y = np.meshgrid(x, x)
    r2 = X ** 2 + Y ** 2
    img = np.where(r2 < 1, 1 - u * (1 - np.sqrt(np.clip(1 - r2, 0, 1))), 0.0)
    img /= img.sum()
    return np.clip(img - np.roll(img, -k, axis=1), 0, None).sum(), x[1] - x[0]


def build(c):
    c.skip_after = "## Acknowledgments"  # grant numbers and DOIs are not results
    asn = c.table("data/asassn.csv")
    nexp = c.table("data/neowise_exp.csv")
    nvis = c.table("data/neowise.csv")
    sm = c.table("data/skymapper.csv")
    gaia = c.table("data/gaia_dr4_epoch_photometry.csv", dtype={"source_id": "int64", "transit_id": "int64"})
    src = c.table("data/gaia_dr3_source.csv").iloc[0]
    v2 = c.table("data/asassn_skypatrol_v2.csv")

    # --- the star (Gaia DR3 source row, as stored in the case)
    for phrase in ("(G = 12.46)", "G = 12.46, BP−RP"):
        c.number(phrase, src.G)
    c.number("BP−RP = 0.80", src.bp_rp)
    c.number("ϖ = 2.35 mas", src.parallax_mas)
    c.every("d ≈ 420 pc", [415 <= 1000 / src.parallax_mas <= 430])
    c.every("Teff ≈ 6000 K", [abs(src.teff_gspphot - 6000) < 100])
    c.external("1.65 × 10⁸ AllWISE sources", "hunts/H-0002/README.md: 164.7 million stars in the corrected pass (sky2)")

    # --- ASAS-SN Photometry Database
    det = asn[asn.flag.isna() | (asn.flag == "")].sort_values("t_mjd")
    lim = asn[asn.flag == "upper_limit"]
    pre = det[det.t_mjd < 57829]
    v0 = pre.mag.median()
    blocked = lambda m: 100 * (1 - 10 ** (-0.4 * (m - v0)))  # noqa: E731
    c.number("V = 12.70", v0)
    c.number("rms 0.015 mag", pre.mag.std())
    c.number("until MJD 57828.4", pre.t_mjd.max())
    p31 = det[det.t_mjd.between(57831, 57832)].iloc[0]
    p37 = det[det.t_mjd.between(57837, 57838)].iloc[0]
    c.number("falls by 10% on MJD 57831.3", blocked(p31.mag))
    c.number("on MJD 57831.3 and reaches", p31.t_mjd)
    c.number("V = 15.46 on 57837.4", p37.mag)
    c.number("on 57837.4. The star", p37.t_mjd)
    c.number("17 epochs", len(lim))
    c.span("MJD 57839.3 to 57911.4", lim.t_mjd)
    c.every("each epoch gives V > 15.7", lim.mag.round(1) >= 15.7)
    raw = c.table("data/asassn_photometry_database.csv")
    raw = raw.assign(mjd=raw.hjd - 2400000.5)
    stack = raw[raw.mjd.between(lim.t_mjd.min() - 0.5, lim.t_mjd.max() + 0.5) & (raw.mag_err > 90)]
    f0 = raw[raw.mjd < 57829].flux.median()
    for err in (np.sqrt((stack.flux_err ** 2).sum()) / len(stack), stack.flux.std(ddof=1) / np.sqrt(len(stack))):
        c.every("ΔV > 4.0 mag (3σ)", [len(stack) == 17, -2.5 * np.log10((stack.flux.mean() + 3 * err) / f0) > 4.0])
    rec = det[det.t_mjd > 57912].iloc[:2]
    c.number("V = 14.64 by 57923.3", rec.mag.iloc[0])
    c.number("by 57923.3", rec.t_mjd.iloc[0])
    c.number("to 12.68 by 57933.3", rec.mag.iloc[1])
    c.number("by 57933.3", rec.t_mjd.iloc[1])
    c.number("at least 72 days", lim.t_mjd.max() - lim.t_mjd.min())
    c.every("more than 3 mag fainter", lim.mag - v0 > 3.0)
    comp = c.table("data/asassn_comparison_stars.csv")
    comp = comp.assign(mjd=comp.hjd - 2400000.5, mag=pd.to_numeric(comp.mag, errors="coerce"))
    worst = []
    for _, g in comp.groupby("star"):
        worst.append((g[g.mjd.between(57831, 57934)].mag - g[g.mjd < 57829].mag.median()).abs().max())
    c.every("Eight comparison stars stay within 0.15 mag", [len(worst) == 8, max(worst) < 0.15, max(worst) > 0.14])

    # --- NEOWISE single exposures at ingress
    for band, phrase in (("W1", "W1 fell from 1.13 to 3.65 mag"), ("W2", "W2 from 0.41 to 2.03 mag")):
        x = nexp[nexp.band == band]
        c.span(phrase, x[x.t_mjd.between(57839, 57841)].mag - x[x.t_mjd < PRE].mag.median())
    c.span("MJD 57839.9–57840.9", nexp[nexp.t_mjd.between(57839, 57841)].t_mjd)

    # --- SkyMapper DR4
    night = sm[sm.t_mjd.between(57898, 57899)]
    c.number("MJD 57898.6", night.t_mjd.iloc[0])
    for band, phrase in (("g", "g = 18.58"), ("r", "r = 18.30"), ("i", "i = 18.31")):
        c.number(phrase, night[night.band == band].mag.iloc[0])
    vbest = night[night.band == "v"].sort_values("err").iloc[0]
    c.number("v = 19.65 ± 0.04", vbest.mag)
    c.number("± 0.04, which", vbest.err)
    best = pd.concat([night[night.band.isin(list("gri"))], vbest.to_frame().T])
    down = [float(r.mag) - sm[(sm.band == r.band) & (sm.t_mjd < PRE)].mag.median() for r in best.itertuples()]
    c.span("5.8–6.0 mag below normal", down)
    c.every("g, r and i carry blend flags", night[night.band.isin(list("gri"))].flag.notna())
    field = c.table("data/skymapper_field_20170525.csv")
    sep = np.hypot((field.ra_img - RA) * np.cos(np.radians(DEC)), field.decl_img - DEC) * 3600
    nb = sep[(sep > 2) & (sep < 5)]
    c.every("a neighbour 4.2″ away", [len(nb) >= 3, 4.15 <= nb.min() < 4.25, nb.max() < 4.4])

    # --- ATLAS
    atl = c.table("data/atlas.csv")
    co = atl[atl.band.isin(["ATLAS_c", "ATLAS_o"])]
    at = co[co.flag.isna()]                                               # unflagged forced fluxes on reduced images
    pct = []
    for band in ("ATLAS_c", "ATLAS_o"):
        x = at[at.band == band]
        normal = x[x.t_mjd.between(58119, 58484)].flux_ujy.median()      # the 2018 median
        pct.append(x.assign(night=np.floor(x.t_mjd), pct=100 * x.flux_ujy / normal))
    pct = pd.concat(pct)
    deepn = pct[pct.t_mjd.between(57840, 57915)]
    nightly = deepn.groupby(["band", "night"]).pct.median()
    c.every("at most 0.3–0.7% of normal flux", [0.3 <= nightly.min() < 0.4, 0.6 < nightly.max() <= 0.7])
    for phrase in ("c and o from MJD 57856 to 57911", "occulted from MJD 57856 to 57911"):
        c.every(phrase, [round(deepn.t_mjd.min()) == 57856, round(deepn.t_mjd.max()) == 57911])
    eg = pct[(pct.band == "ATLAS_o") & pct.t_mjd.between(57922, 57927)].groupby("night").agg(t=("t_mjd", "mean"), pct=("pct", "median"))
    c.number("22% of normal on MJD 57922.5", eg.pct.iloc[0])
    c.number("on MJD 57922.5", eg.t.iloc[0])
    c.number("80% on 57926.5", eg.pct.iloc[-1])
    c.number("on 57926.5)", eg.t.iloc[-1])
    span = [eg.t.iloc[-1] - p31.t_mjd, rec.t_mjd.iloc[1] - pre.t_mjd.max()]   # first dip to 80% back; last normal to normal again
    c.every("about 95–105 days", [95 <= span[0] < 96, 104 < span[1] <= 105])
    c.every("about 100 days", [95 <= min(span), max(span) <= 105])
    c.every("for about two months", [50 <= deepn.t_mjd.max() - deepn.t_mjd.min() <= 65])
    for phrase in ("at least 99.3% blocked", "at least 99.3% occulted"):
        c.every(phrase, [100 - nightly.max() >= 99.3])
    later = co[co.t_mjd > 58100]                                          # flagged rows too: a saturated star is not a missing one
    nights = later.assign(night=np.floor(later.t_mjd)).groupby(["band", "night"]).flux_ujy.median().reset_index()
    nights["low"] = nights.flux_ujy < 0.5 * nights.groupby("band").flux_ujy.transform("median")
    seq = nights.groupby("night").low.all().sort_index()
    c.every("ATLAS shows no repeat between 2018 and 2026", [not (seq & seq.shift(1, fill_value=False)).any(), seq.mean() < 0.02])
    gaps = np.diff(seq.index.values)
    c.span("yearly gaps of 93–152 days", gaps[gaps > 60])

    # --- Gaia DR4
    g = gaia.assign(mjd=gaia.g_obs_time + T_DR4).sort_values("mjd")
    base = g[g.mjd < PRE]
    bg = base.g_mag.median()
    ev = g[g.mjd.between(57831, 57933)]
    deep = ev[ev.g_mag - bg > 4]
    ing = ev[ev.g_mag - bg < 4]
    c.number("has 46 transits", len(g))
    c.number("five of them in the event", len(ev))
    c.number("baseline of G = 12.470", bg)
    c.every("0.28 and 0.54 mag down", [list((ing.g_mag - bg).round(2)) == [0.28, 0.54]])
    c.every("at MJD 57832.87 and 57833.04", [list(ing.mjd.round(2)) == [57832.87, 57833.04]])
    c.every("G = 18.657, 18.685 and 18.674", [list(deep.g_mag.round(3)) == [18.657, 18.685, 18.674]])
    c.every("at MJD 57867.10, 57883.28 and 57883.36", [list(deep.mjd.round(2)) == [57867.10, 57883.28, 57883.36]])
    frac = 100 * 10 ** (-0.4 * (deep.g_mag - bg))
    c.span("0.33–0.34% of normal flux", frac)
    c.number("The residual of 0.33%", frac.min())
    c.number("steady over 16 days", deep.mjd.max() - deep.mjd.min())
    c.span("G = 18.66 to 18.68", deep.g_mag)
    c.every("6.2 mag below normal", (deep.g_mag - bg).round(1) == 6.2)
    col = deep.bp_mag - deep.rp_mag
    c.every("BP−RP is 0.65, 0.76 and 0.82", [list(col.round(2)) == [0.65, 0.76, 0.82]])
    c.number("against 0.81 normally", (base.bp_mag - base.rp_mag).median())
    for phrase in ("grey to about 0.1 mag", "BP−RP unchanged to about 0.1 mag"):
        c.every(phrase, [abs(col.mean() - (base.bp_mag - base.rp_mag).median()) < 0.1,
                         abs(((deep.bp_mag - base.bp_mag.median()) - (deep.rp_mag - base.rp_mag.median())).mean()) < 0.15])
    i2 = ing.iloc[1]
    c.number("0.74 mag down in BP", i2.bp_mag - base.bp_mag.median())
    c.number("0.34 in RP", i2.rp_mag - base.rp_mag.median())
    c.number("BP−RP = 1.21", i2.bp_mag - i2.rp_mag)
    after = g[g.mjd > 57950]
    c.number("by 0.037 mag in Gaia G", bg - after.g_mag.median())

    cls = c.table("data/gaia_dr4_vari_classifier_result.csv").iloc[0]
    vs = c.table("data/gaia_dr4_vari_summary.csv").iloc[0]
    st = c.table("data/gaia_dr4_vari_short_timescale.csv").iloc[0]
    c.every("class eclipsing binary (probability 0.96", [cls.classifier_best_class_name == "ECL", round(cls.classifier_best_class_prob, 2) == 0.96])
    c.every("from 43 transits that omit the three deep ones", [vs.num_selected_g_fov == 43, vs.max_mag_g_fov < 13.1, len(deep) == 3, len(g) - vs.num_selected_g_fov == 3])
    c.number("short-timescale amplitude of 6.23 mag", st.amplitude_estimate)
    c.every("no orbital solution", [not vs.in_vari_eclipsing_binary, not vs.in_vari_rotation_modulation, not vs.in_vari_compact_companion])
    c.external("flags the star as an", "cases/OS-0014/predictions/dr4/TABLES_2026-12-02.md: gaia_source.phot_variable_flag = VARIABLE; the orbit tables return no row")

    # --- ASAS-SN Sky Patrol V2.0
    vv = v2[v2.band == "V"]
    w = vv[vv.t_mjd.between(57839, 57912)]
    c.number("returns V = 12.53", w.mag.median())
    c.number("0.17 mag brighter than the database before the event", v0 - vv[vv.t_mjd < 57829].mag.median())
    c.ignore("The four other data sets", "ATLAS, SkyMapper, NEOWISE and Gaia DR4, each checked above")

    # --- geometry: the fastest a straight edge can dim a limb-darkened disc
    f_occ = 1 - 10 ** (-0.4 * (ing.g_mag.values - bg))
    dt = (ing.mjd.values[1] - ing.mjd.values[0]) * 86400
    c.number("the two Gaia ingress transits", len(ing))
    c.number("4.2 hr apart", dt / 3600)
    c.number("rose from 22%", 100 * f_occ[0])
    c.number("to 39%", 100 * f_occ[1])
    speeds = []
    for u in (0.0, 0.7):                                                      # no limb darkening, and more than a G dwarf has in G
        k = next(k for k in range(1, 600) if most_dimming(u, k)[0] >= f_occ[1] - f_occ[0])
        speeds += [k * most_dimming(u, 1)[1] * r * R_SUN_KM / dt for r in (1.1, 1.2)]
    v = min(speeds)
    c.every("relative to each other at 12 km s⁻¹ or", [12.0 <= v < 12.5, max(speeds) < 15])
    a_au = GM_SUN * 1.1 / v ** 2 / AU_KM
    c.every("do the limits become 12 km s⁻¹, 0.5 AU and", [12.0 <= v < 12.5, 0.48 < v * 72 * 86400 / AU_KM < 0.56])
    c.every("a ≲ 7 AU", [6.0 < a_au < 7.0])
    # what holds whether or not the star is a binary: normal on the last pre-event epoch, more than 94% occulted on the first limit
    first = lim.sort_values("t_mjd").iloc[0]
    span_d = first.t_mjd - pre.t_mjd.max()
    c.number("in 10.9 days", span_d)
    slow = []
    for u in (0.0, 0.7):
        k = next(k for k in range(1, 1100) if most_dimming(u, k)[0] >= 0.92)
        slow.append(k * most_dimming(u, 1)[1])
    c.every("at least 1.6 stellar radii", [1.55 < min(slow) < 1.7])
    v_slow = min(slow) * 1.1 * R_SUN_KM / (span_d * 86400)
    c.every("≳ 1 km s⁻¹) is no firmer", [1.0 < v_slow < 1.6])
    orbit_diam = 2 * (43 / 2) * 1.9 * 86400 / (2 * np.pi) / (1.15 * R_SUN_KM)      # K = half the RV range, P = 1.9 d, in stellar radii
    c.every("a binary orbit wider\nthan the star supplies that too", [orbit_diam > 1.0])
    rv = c.table("data/gaia_dr4_epoch_rv.csv", dtype={"source_id": "int64", "transit_id": "int64"})
    rv = rv[rv.rv_validity_flag].assign(mjd=lambda d: d.obs_time_rv + T_DR4)
    c.number("has 14 epoch radial", len(rv))
    c.span("errors of 3–13 km s⁻¹", rv.radial_velocity_error)
    out = rv[~rv.mjd.between(57831, 57933)]
    c.every("Leaving out the one taken during ingress", [len(rv) - len(out) == 1])
    c.number("they span 43 km s⁻¹", out.radial_velocity.max() - out.radial_velocity.min())
    wgt = 1 / out.radial_velocity_error ** 2
    mean = (wgt * out.radial_velocity).sum() / wgt.sum()
    chi2 = (((out.radial_velocity - mean) / out.radial_velocity_error) ** 2).sum()
    c.number("χ² = 62 about a constant", chi2)
    c.number("12 degrees of freedom", len(out) - 1)
    c.every("unless those errors are underestimated twofold", [chi2 / 4 < 21.03, chi2 / 2.25 > 21.03])   # 21.03: 95% point of chi2 with 12 dof
    c.every("A star in a close binary moves that fast by itself", [(out.radial_velocity.max() - out.radial_velocity.min()) / 2 > v])
    c.ignore("1.1–1.2 R☉", "assumed stellar radius for a G0 dwarf")
    c.ignore("~1.1 M☉", "assumed stellar mass for a G0 dwarf")

    # --- before and after
    w1, w2 = nvis[nvis.band == "W1"].sort_values("t_mjd"), nvis[nvis.band == "W2"].sort_values("t_mjd")
    m = pd.merge_asof(w1[["t_mjd", "mag"]], w2[["t_mjd", "mag"]], on="t_mjd", tolerance=10, direction="nearest", suffixes=("1", "2"))
    m = m[~m.t_mjd.between(57831, 57933)].assign(c=lambda d: d.mag1 - d.mag2)
    red = m[m.c > 0.03]
    last_blue = m[m.t_mjd < red.t_mjd.min()].t_mjd.max()
    c.number("Between MJD 58008", last_blue)
    c.number("and 58204", red.t_mjd.min() - 0.5)
    c.every("3–9 months after the occultation ended", [2.4 <= (last_blue - 57933) / 30.4 <= 3.1, 8.5 <= (red.t_mjd.min() - 57933) / 30.4 <= 9.5])
    shift = red.c.median() - m[m.t_mjd < red.t_mjd.min()].c.median()
    for phrase in ("reddened by about 0.15 mag", "reddened by 0.15 mag"):
        c.every(phrase, [0.125 <= shift <= 0.175])
    for phrase in ("stayed redder through 2024", "stayed so through 2024"):
        c.every(phrase, m[m.t_mjd > red.t_mjd.min()].c > 0.03)
    c.number("this star brightened by 0.19 mag", w2[w2.t_mjd < PRE].mag.median() - w2[w2.t_mjd > 58100].mag.median())
    c.external("W1−W3 = −0.18 ± 0.16", f"{CASE} claim C6 (AllWISE catalog)")
    c.external("0.02–0.03 mag fainter in W2", "hunts/H-0002/README.md: quiet photospheres drift 0.02-0.03 mag fainter by 2024")

    # --- the plates
    pl = c.table("data/dasch_dr7_lightcurve.csv", index_col=False)
    cmp_ = c.table("data/dasch_1924_comparison.csv")
    con = json.loads((c.root / "data/dasch_constraints.json").read_text())
    yr = 2000 + (pl.date_jd - 2451545.0) / 365.25
    c.number("has 2,348 plates", len(pl))
    c.every("from 1889 to 1989", [int(yr.min()) == 1889, int(yr.max()) == 1989])
    c.number("on 1,176", pl.magcal_local.notna().sum())
    ax = pl[(pl.series == "ax") & (pl.plate_number == 488)].iloc[0]
    day = pd.Timestamp("1858-11-17") + pd.to_timedelta(ax.date_jd - 2400000.5, unit="D")
    det_jd = pl[pl.magcal_local.notna()].date_jd.values
    c.every("ax 488 (1924 April 30, limit 14.4)", [str(day.date()) == "1924-04-30", round(ax.limiting_mag_local, 1) == 14.4, pd.isna(ax.magcal_local)])
    c.every("misses the star with no detection within 50 days", [np.abs(det_jd - ax.date_jd).min() > 50])
    on = cmp_[(cmp_.plate == "ax488") & cmp_.on_plate]
    c.every("eleven of twelve comparison stars", [len(on) == 12, on.detected.sum() == 11])
    c.span("from 12.9 to 13.9 mag", on.mag)
    c.number("93.0 yr before the 2017 event", (2400000.5 + 57885 - ax.date_jd) / 365.25)
    axd = pl[(pl.series == "ax") & (pl.limiting_mag_local >= 14.3)]
    c.number("miss the star 23% of the time", 100 * axd.magcal_local.isna().mean())
    c.external("exclude 97.6% of periods between 1 and 30 yr", f"{CASE} claim C17 (scripts/os0014_dasch.py period scan); reproduced by the referee (97.59%)")
    c.external("62% of those from 30 to 130 yr", "referee report, finding 4, from the same scan: 38% of periods from 30 to 130 yr remain allowed")
    c.external("an allowed period near 93 yr", "scripts/os0014_dasch.py period scan")
    c.every("exclude most periods under 30 yr", [con["min_allowed_period_yr"] > 12])

    # --- not results
    for phrase, why in (
            ("on 2 December 2026 (manuscript AAS84426)", "submission date and number"), ("AAS84426_merged_as_submitted.pdf", "file name"), ("dbf_figure1.csv", "file name"), ("![Figure 1: the 2017 occultation in five surveys, and the NEOWISE record from 2014 to 2024](rnaas_os0014/figure1.png)", "the figure itself"), ("A three-month, near-total", "title; the duration is checked in the text"),
            ("6733428488637673984", "identifier"),
            ("18ʰ33ᵐ06.21ˢ", "coordinate"), ("−36°07′13.05″", "coordinate"), ("in 2017", "year of the event"),
            ("occulted in 2017", "year"), ("4.6 µm", "band wavelength"), ("3.4 µm", "band wavelength"),
            ("from 2018 to 2026", "years of ATLAS coverage"), ("|b| ≥ 10°", "search cut"), ("(3σ)", "confidence level"),
            ("NEOWISE from 2014 to 2017", "years"), ("by 2024", "year"), ("Phased on 2017", "year"),
            ("The 2017 occultation", "year"), ("2014–2024", "years"), ("(case OS-0014)", "case number"), ("Figure 1", "figure number"),
            ("over one day", "the span is checked as dates"), ("Gaia Collaboration 2016, 2026", "citation"),
            ("Gaia Collaboration 2023", "citation"), ("DASCH DR7", "release"), ("Gaia DR4", "release"), ("Gaia DR3", "release"),
            ("SkyMapper DR4", "release"), ("ASASSN-21qj", "name"), ("Sky Patrol V2.0", "product version"),
            ("if repeats resemble 2017", "year")):
        c.ignore(phrase, why)
    for y in (2010, 2012, 2014, 2018, 2019, 2023, 2024):
        c.ignore(f"et al. {y}", "citation year")
    c.ignore("et al.\n2010", "citation year")
    c.review("reviews/referee.md")
