> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Digest: hunts H-0001 to H-0009 and cases OS-0010 to OS-0019

Compiled 2026-11-28 from the repo at `.` (branch `AlanShortz/pasted-text-go`, HEAD `b382106`).
Sources read: every `.md` under `hunts/H-0001` .. `hunts/H-0009` (READMEs, object notes, `reviews/`, `predictions/`), the key CSV tables (row counts re-counted where quoted), `cases/OS-0010` .. `OS-0019` (`case.yaml`, `skeptic.json`, `reviews/`), `git log -- hunts/H-000N`, `docs/SEALS.md`, `docs/OPEN_QUESTIONS.md`, and the parts of H-0010/H-0014/H-0016 that report back on these hunts.

Conventions used below.

- **DEMONSTRATED**: reproduced on a second instrument or by an independent re-derivation whose files are in the repo.
- **PROVISIONAL**: one instrument, or refereed but resting on judgement/unreproducible scratch work.
- **DISPROVED / WITHDRAWN**: retracted in the record.
- **UNTESTED**: stated, never checked.
- "Referee" always means another Claude agent run under `docs/REFEREE.md` (`claude-referee`). No human astronomer has reviewed any result in these nine hunts. Referee and investigator share a model family, so "independent" means independent code and data pulls, not independent priors.
- All nine hunts were run in five calendar days, 2026-10-27 to 2026-10-31 (commit dates).
- No case in OS-0010..0019 has an `investigations/` directory. Reviews exist in the case folders only for OS-0012, 0013, 0014, 0015, 0016, 0017; OS-0010 and OS-0011 were never refereed; OS-0018 and OS-0019 were refereed at hunt level (`hunts/H-0008/reviews/`).

---

## H-0001: Sun-like stars that Gaia caught fading

History: `54d913a` (2026-10-27, created), `01d48e4` (2026-10-27, "two new eclipsing binaries, a false positive caught by our own referee").

**1. Question.** Which main-sequence FGK stars did Gaia DR3 see dim in 2014-2017 that nobody has explained? Motivation: unexplained deep dips on Sun-like stars (ASASSN-21qj-like events).

**2. Data and method.** `hunts/H-0001/query.adql` on `gaiadr3.vari_summary` joined to `gaia_source`: G 10.5-15.5, BP-RP 0.55-1.5, M_G 2.5-7.5, parallax/error > 10, RUWE < 1.4, `ipd_frac_multi_peak` <= 2, >= 20 G epochs, G range > 0.2 mag, G skewness > 2.5. Scripts `scripts/hunt_h0001.py`, `_score.py`, `_triage.py`, `_vet.py`. Follow-up with ZTF, NEOWISE, TESS. Compute: Gaia TAP and a laptop; no cost recorded.

Funnel (README; CSV row counts confirmed): 22,125 (`candidates.csv`) -> 2,020 not Gaia-classified EB (`scored.csv`) -> 18 with a > 0.8 mag dip on 2+ transits (62 stars removed for spurious 3+ mag single-transit window artifacts) -> 3 not explained by VSX/SIMBAD/ZTF catalogues -> 3 cases. `vet/` holds 16 JSON files, not 18.

**3. Results.**

- No new main-sequence dipper in the sample. PROVISIONAL (a negative result with no measured completeness; see item 8).
- OS-0011, Gaia DR3 2037357495383317504: uncatalogued Algol-type EB, P = 2.52961 d, T0 = MJD 57377.958, primary 0.86 mag (r), secondary 0.054 (r), 0.175 (W1). Gaia (2014-17) and ZTF (2018-25) phase together over 11 years. DEMONSTRATED as a two-instrument ephemeris; never refereed; `skeptic.json` warns "optical data from 1 independent source".
- OS-0012, Gaia DR3 4482344869315388928: detached eccentric K1V+K4V EB, P = 11.900804 d, T0 = MJD 57099.3619, e ~ 0.15, secondary at phase 0.404 (0.42 mag in r). DEMONSTRATED by the referee's joint fit (reduced chi2 1.16 over 11,651 points, ZTF g/r + Gaia G + W1/W2 + TESS S80). The fit code is "outside the tools" and not in the repo.
- OS-0010, NSV 1302: a known Per OB2 young star, irregular dipper (ZTF g 1.2 mag range over 450 points, dBP/dRP = 1.32 with r = 0.98, W1-W2 = 0.43). PROVISIONAL, single optical instrument, not refereed.
- "Sun-sized dark occulter, P = 2.380206 d" for OS-0012: DISPROVED (below).

**4. Where Oddsky fooled itself.**

- **The P/5 alias (OS-0012).** The case was first folded at 2.380206 d and described as a Sun-sized companion "that gives off no light". Caught by the referee (`cases/OS-0012/reviews/claude-referee-2026-10-27.md`) before any announcement. Root cause: the `eclipse_period` score rewards "all deep points at one phase", which favours a sub-harmonic that stacks primary and secondary; the secondary sits at phase 0.404 ~ 2/5, so folding at P/5 puts it on the primary and empties "phase 0.5". The case had checked P/2, 2P, 3P but not 5P. Evidence: 15 of 40 predicted cycles flat; depth follows cycle number mod 5 (all 21 cycles = 0 mod 5 deep; all 21 cycles = 1, 3, 4 flat). Changes made: `eclipse_period` now runs a missing-eclipse test by cycle mod k and emits `period_multiple_warning` (`src/oddsky/tools.py` lines ~273-301); `fold` reports even/odd-cycle depths and a secondary scan; v0.3.0 (commit `01d48e4`). Case claims C2, C4, C5, C8, C9, C10 carry `retracted:`; status `closed`.
- **Stale prose that still asserts the retracted claim.** `hunts/H-0001/README.md` (current HEAD) still reads "OS-0012: a new eclipsing system, P = 2.380206 d, whose Sun-sized occulter shows no light of its own", although the commit message says "H-0001 write-up updated". `site/hunts.json` has the corrected verdict (2.5 and 11.9 days). `cases/OS-0011/case.yaml` summary still says OS-0011 "serves as the control that makes OS-0012 strange". Neither was fixed.
- Gaia windowing artifacts (62 stars with spurious 3+ mag single transits) and one blend with a catalogued eclipsing neighbour were caught by the funnel and the Skeptic blend check; these are controls working, not failures.

**5. Unfinished.** OS-0012 follow-ups: two RV epochs at quadrature (K ~ 50-60 km/s expected, SB2); a routine VSX submission for both EBs (not filed). OS-0010 TESS 1-3 h "dips" of 0.7-2.5 mag are flagged as probable systematics and never checked on target pixels. Six further stars carry "only a Gaia VAR entry with a pipeline period" and were not followed up.

**6. Sealed predictions.** None (`predictions: []` in OS-0010, 0011, 0012).

**7. Tools produced.** `eclipse_period`, `fold`, `observer_agreement` (all in `src/oddsky/tools.py`); Gaia epoch photometry as a series `GAIA:G/BP/RP` (`src/oddsky/data/gaia_epoch.py`); per-exposure NEOWISE series (`src/oddsky/data/neowise.py`).

**8. Completeness.** None measured. The skewness > 2.5 and ">= 2 transits deeper than 0.8 mag" cuts on ~50 sparse Gaia epochs have no injection test, so the "no new dipper" verdict has no stated sensitivity (depth, duration, duty cycle).

---

## H-0002: infrared afterglows on Sun-like stars

History: `54d913a` (pilot), `6c98bbd` (2026-10-27, full-sky run), `48d0c79`, `4428e0b` (2026-10-28, bug fix and sky2 re-run), `32a9ad0` (2026-10-28, audit of the advisor brief).

**1. Question.** ASASSN-21qj was found because debris crossed the line of sight; the hot dust glows in the infrared from every direction, so an infrared-first search should find more such events than optical dimming does. Which FGK main-sequence stars brightened by > 0.2 mag in W2 and reddened in W1-W2 after a photospheric baseline?

**2. Data and method.** IRSA NEOWISE-R single-exposure Parquet on AWS, read on Google Cloud Batch (`infra/gcp/sky1.json`, `sky2.json`; code `src/oddsky/sky/neowise_pixel.py`). 10,145 HEALPix pixels at |b| >= 10 deg plus ASASSN-21qj's pixel; 146.6 billion detections; 2.99 TB of Parquet columns. sky1: 176,852,114 star rows, 114,745,763 with >= 8 visits, 18,080,793 "testable photospheres" (>= 8 visits, |W1-W2 baseline| < 0.15, baseline W2 scatter < 0.05, W1 < 13.5; `queries.sql` #1). Compute: 508 tasks, 24 spot VMs, 1 h 53 min, "~$2-8" (the only cost figure in the nine hunts). sky2 re-run: 508/508 tasks in ~1 h 50 min; 164,710,052 rows; 24,470,530 testable (+35%). Tables in BigQuery `oddsky-sky-br3c3.sky.sky2_*` (not in the repo). Vetting scripts `scripts/hunt_h0002_vet.py`, `_deepvet.py`, `_direction.py`, `_centroid_raw.py`.

Funnel (sky1): 224 afterglow flags -> 80 with a Gaia stellar parallax (144 without: galaxies) -> 43 not blended/paired -> 26 passing the centroid and < 20% neighbour-flux tests -> 6 main sequence with no pre-2010 dust -> 2 not catalogued. sky2: 314 flags (162 shared with sky1, 62 gone, 152 new); the 152 new ones vet to 101 E, 23 C, 22 D, 7 B, 1 A.

**3. Results.**

- ASASSN-21qj recovered blind: W2 +0.79 mag, 79 sigma (sky1), 46 sigma (sky2, baseline scatter no longer understated). DEMONSTRATED (a single positive control).
- **OS-0014**, Gaia DR3 6733428488637673984 (G0 dwarf, ~420 pc). A ~95-105 day near-total occultation in spring 2017: ASAS-SN 17 non-detections MJD 57839.3-57911.4 (stacked dV > 4.1 at 3 sigma); SkyMapper 5.4-6.0 mag deep in v, g, r, i on MJD 57898.6; NEOWISE ingress over 14 exposures (W1 1.15 -> 3.65 mag below baseline in 0.98 d); ATLAS 0.34-0.68% of normal flux over MJD 57856-57911 (>= 99.3% blocked) and an 8-day egress. Then a W1-W2 reddening of ~0.15 mag from MJD 58008-58204 that persists to 2024. The occultation is DEMONSTRATED (four instruments; ATLAS data in the case). ATLAS 2018-2026 shows no repeat over ~940 nights. The "~650 K excess" is PROVISIONAL: claim C20 shows that if the photosphere brightened by the observed ~0.05 mag also in the infrared, the W1 excess disappears and W2's falls to 14-16%; only the colour change is robust. The causal link occultation -> excess is UNTESTED. Referee: >= 97% astrophysical and on the system.
- **OS-0013**, Gaia DR3 5792808347020475136 (K3V, 247 pc). W1/W2 rose 0.168/0.359 mag between MJD 58178.5 and 58341.7 (2018); 27 field stars within 300" change by +0.006/+0.014 mag (robust sigma 0.005); centroid shift 0.013 +/- 0.008". SPHEREx (487 images, 2025 Aug - 2026 Oct, `cases/OS-0013/reviews/spherex-2026-10-30.md`): +35.8 +/- 3.1% at 4.4-5.0 um against +40.7% predicted, +13.0 +/- 2.3% at 3.0-3.8 um, no field star above +7.6%, centroid within ~0.5". The existence and persistence of the excess is DEMONSTRATED (second instrument, scripts in `cases/OS-0013/reviews/spherex-2026-10-30/`). "Collisional debris" is PROVISIONAL (referee's own split: 45% collision, 34% "unexplained or instrumental", 10% unresolved companion). Novelty is partial: VarWISE (Paz et al. 2026) already lists the variability, mis-typed "lpv".
- No new afterglow survivor in the 35% larger sky2 sample. PROVISIONAL (no completeness figure).
- 0.02-0.03 mag late-mission W2 fading drift of quiet photospheres (0.026-0.034 with the fix). DEMONSTRATED internally (18-24 M stars; confirmed on control stars in H-0006).

**4. Where Oddsky fooled itself.**

- **`BUG-2026-10-28.md`: neighbouring stars' visits merged.** `oddsky.sky.neowise_pixel.visits()` detected a new source with `df["allwise_cntr"].ne(df["allwise_cntr"].shift())`; `Series.shift()` upcasts int64 to float64, and 19-digit AllWISE cntrs differ by less than float64 spacing (256-512 at 1e18), so neighbours compared equal and star B's first visit was medianed into star A's last. Every star lost its true first visit; most had one contaminated visit; ~12 M phantom light curves. How caught: a "vanishing excess" query returned 1,746 stars, and re-fetching five from IRSA showed four unchanged; AllWISE 2851042501351049620 had 27 W1 detections in sky1 against 15 in the raw Parquet. Measured impact on three pixels: 68-84% of stars changed `n_visits`; testable photospheres +38% to +121%. Fix: compare as int64 (`np.r_[True, cn[1:] != cn[:-1]]`); regression test `tests/test_sky.py::test_neighbouring_19_digit_cntrs_stay_separate` (exists). Consequence for the science: the two survivors stand (vetted on IRSA re-fetches by position), but "H-0002 tested about three-quarters of the stars it could have", and every single-visit feature in `sky1_*` is unreliable.
- **Second float bug**, found during the re-run: `hunt_h0002_vet.py` read `source_id` from a mixed-dtype row, rounding ...096256 to ...096384 and using the rounded id in the blend check. Fixed. `runs/sky1/vetted.parquet` was built with the bug and its tier assignments were never re-checked (the BUG file says so).
- **sky2's one new tier-A flag was an impostor.** Gaia DR3 1244878889014096256 (W2 +0.29 in 2024): the per-visit centroid moved from 0.24-0.46" to 0.90-0.92" toward a G = 20.0 source 4.22" away. Caught by the raw-Parquet centroid test (`scripts/hunt_h0002_centroid_raw.py`).
- **OS-0014 was undersold and mis-described.** The hunt presented it as "a Sun-like star with a new warm glow" and treated the MJD 57840 visit as an "odd visit". The referee turned that visit into the main result. Retractions in `case.yaml`: C2 (cut cause: SAA 70/299 and moon 36/299, not SAA alone), C4 ("small grains, not an opaque body": SkyMapper shows grey depth), C5 (the 1.8-d TESS signal is not securely on the target, TIC contamination 0.41; `duplicated_source` = True), C8 and C10 (ASASSN-21qj analogy overstated, IR rise precedes transit there; occulter is at >~ 1 AU not 0.24 AU).
- **The referee and fact-checkers also erred, and were corrected by an audit.** `32a9ad0` ("Audit of the brief sent to the advisor: errata in three cases"): ASAS-SN non-detections 17 not 15 (C23); ATLAS depth 0.34-0.68% not 0.2-0.4% (C27); duration 95-105 d and circular-orbit bound 180-270 AU, not ~100 or 110-250 AU (C28); the 1924 plate was first dismissed as "local plate quality" using a comparison star that is missed on all six plates checked (C22 superseded by C26). OS-0013: G is 13.52 not 13.1; TESS dip limit ~8% of aperture, i.e. 35-40% on the star, not 5%; the "93%" is for a source within 0.2", of which ~10% is an unresolved companion (C10-C13). The referee report itself mis-cross-references its retractions (stated in its own header). A brief had already gone to an outside advisor with these errors.
- Skeptic status at the time the cases were opened: OS-0013 `1 fail` (TESS dip at a momentum dump), and both OS-0013 and OS-0014 warn "the only optical data are TESS" (the ASAS-SN/SkyMapper/ATLAS evidence was assembled outside the tools).

**5. Unfinished.**

- 144 parallax-free flags (candidate TDE dust echoes / AGN flares) and ~2,000 fading AGN-coloured sources: "kept for later", never vetted here (H-0016 section 6 proposes a hunt on them).
- The 101 tier-E and 23 tier-C new sky2 flags were only tiered, not examined.
- OS-0014: plate ax488 (1924 Apr 30, limit 14.40) misses the target while every comparison star 12.90-13.90 is detected, 93.01 yr before 2017; needs a plate expert. Spectra (Li, H-alpha, RVs), mid-IR, Gaia DR4 epoch photometry and epoch RVs. `duplicated_source` not resolved.
- OS-0013: 0.1 mag ASAS-SN brightening on MJD 58300-58306 inside the onset window unexplained (C11); a 35% gap in optical coverage of the onset; unexplained +5-6% at H and K in SPHEREx; lithium.
- A draft RNAAS and an advisor brief exist (`docs/briefs/`); nothing has been submitted.

**6. Sealed predictions.** None in OS-0013 or OS-0014 (`predictions: []`), although the OS-0014 referee asked for two ("no repeat within ~10 yr"; "the excess stays on-source and varies").

**7. Tools produced.** `src/oddsky/sky/neowise_pixel.py` (per-pixel visit builder and features), `infra/gcp/make_job.py` and job specs, `src/oddsky/data/atlas.py` (written during OS-0014/H-0004 follow-up), `scripts/os0014_dasch.py`, `scripts/os0014_tess_pixels.py`.

**8. Completeness.** One positive control (ASASSN-21qj). No injection-recovery. `queries.sql` #2 defines the W2-rise background tail, but no false-positive rate per star is reported. The bug cost ~26% of the testable sample in sky1; nothing measures what the baseline-quiet and colour cuts cost in sky2. Onset dates of flags "spread evenly over 2017-2023" is the only instrumental-epoch check.

---

## H-0003: new R CrB stars in Gaia DR3 (parked)

History: one commit, `01d48e4` (2026-10-27).

**1. Question.** Can Gaia's 2014-17 light curves turn up R CrB stars the specialists missed? (Per `site/hunts.json`; the hunt has no README.)

**2. Data and method.** `hunts/H-0003/query.adql`: `vari_summary` G range > 1.5, skewness > 1.0, >= 15 epochs, G < 17, BP-RP 0.5-4.0. `candidates.csv` 5,114 rows; `scored.csv` 100 rows with R CrB-likeness features (`scripts/hunt_h0003*.py`).

**3. Results.** Parked. Root `README.md` line 127: the best candidates were "a VY Scl binary, a Mira, an S star and a T Tauri star". PROVISIONAL at best: there is no write-up, no vet output and no named objects in the hunt folder, so the statement cannot be checked from the files.

**4. Self-deception.** None recorded. The hunt was abandoned on a judgement that the field was already mined.

**5. Unfinished.** One loose end surfaced later: `hunts/H-0014/README.md` reports Gaia DR3 198809985981609600 from this list with two 1.6-1.8 mag dips 471 days apart (2015 Apr, 2016 Aug), VSX "generic variable", not claimed.

**6-8.** No predictions. Its `scored.csv` became pool B (45 stars) of H-0004. `src/oddsky/analysis/fades.py::rcb_features` dates from this line of work. No completeness test.

---

## H-0004: stars that go dark

History: `a568f33` (2026-10-27, ATLAS client, fade classifier, OS-0013 as first numbered), `8ffad4d` (renumbered to OS-0015 after referee), `25cc193` (ATLAS confirmation), `3c18f62` (advisor's name removed).

**1. Question.** Which of Tisserand et al. (2020)'s 2,356 WISE/2MASS R CrB candidates have declined since anyone last looked (2022-2026), and what else deep and aperiodic is in the same light curves? The southern 1,067 had never been screened at ATLAS depth.

**2. Data and method.** Pool A 2,356 + pool B 45 = 2,401 (`pool.csv`). After removing 447 known/classified: 1,954 (`candidates.csv`, `scored.csv`). ZTF for dec > -30 (887 stars; 473 with 30+ nights). Classifier `rcb_like`: fade >= 1 mag at >= 0.02 mag/day, not periodic, not a one-night glitch (`scripts/hunt_h0004_score.py`, `src/oddsky/analysis/fades.py`). 63 `rcb_like` + 2 `eclipse_like` = 65 reviewed (`review.md`, `vet/` 65 files) -> 16 uncatalogued -> "2 worth a case".

What `scored.csv` actually shows: 1,089 `not_fetched`, 392 `too_few_points`, 247 `no_event`, 110 `mira_like`, 63 `rcb_like`, 24 `unclassified`, 14 `erratic`, 10 `slow_variable`, 3 `artifact`, 2 `eclipse_like`. Only 10 stars have any ATLAS data. So 56% of the candidate list was never looked at.

**3. Results.**

- **OS-0015**, Gaia DR3 4152421080966024704 (T20-2682): four full-depth eclipses in four consecutive cycles (2019-2022), 1.5-1.65 mag in r and 1.8-2.2 in g, P = 385.69 d, T0 = MJD 58702.2, O-C within +/-0.7 d, d(g)/d(r) = 1.30 (r = 0.99, 253 pairs). ATLAS (613 good exposures) shows cycles 0, 2, 3 and the 2023 cycle 4 that ZTF missed (15.32, 15.85 at -2 and -1 d). DEMONSTRATED (two surveys, same ephemeris). Interpretation (KH 15D-like young binary vs circumsecondary disk) is PROVISIONAL; no spectrum. Referee: mundane ~5%.
- No new R CrB star. PROVISIONAL and weak: north only, ZTF-limited (r < 13 saturates, where most known R CrB stars are).
- T20-41 (2MASS J07235669-1240141): 4.5-mag aperiodic fades in ATLAS+ZTF 2016-2026 in a crowded field; and T20-5021 ([KDM2001] 2730, LMC outskirts, ATLAS only): two 5-mag drops on a ~950-day cycle. Both UNTESTED ("not claimed").
- Classifier recall on real R CrB stars: 14 of 14 that declined in AAVSO V 2015-2026 flagged, 5 at maximum correctly `no_event`, 1 sparse record `artifact`; on ZTF, 14 of 14 declining RCB flagged and 12 of 12 dLHdC `no_event` (28 usable of 73 Karambelkar+2022 stars). DEMONSTRATED (`calibration.csv`, `scored_calibration.csv`, `aavso_cal/`), but see item 8.

**4. Where Oddsky fooled itself.**

- **Framing of OS-0015.** First title: "a red giant eclipsed every 386 days by something 80 suns wide". Referee (`cases/OS-0015/reviews/claude-referee-2026-10-27.md`): the 18-19 d chord of 67-97 Rsun is R_occulter + R_star; the star is 20-100 Lsun (R <~ 10 Rsun), Class II SED, 4.3" from IRAS 18180-1342. C9 retracted.
- **A missed event and a false one.** The investigators missed the fourth full-depth eclipse (Aug 2020, g = 18.18 on MJD 59086.2), because `find_excursions` did not list a single 2.2-mag night and the ZTF fetch dropped `catflags = 32768` rows. They also claimed a "2023 ingress" (C3) that lies 7.3-10.3 d after the predicted minimum; retracted.
- **Empty tool fields quoted as results.** C5's text literally contains "folded depths None (g) and None (r) mag ... ISM-dust expectation None"; retracted and replaced by C10.
- **"Flat at 0.02 mag" was wrong** (nightly medians span 0.17-0.22 mag); **"not previously catalogued as variable" was false in letter** (ATLAS Heinze+2018 "dubious", Gaia DR2 LPV candidate). Root cause: novelty check queried VSX alone.
- **`skeptic_report` passed "onset seen"** for a dip whose predicted minimum lay in a data gap.
- **A sealed prediction that probably cannot resolve.** C23 (audit 2026-10-28): P1's window MJD 61770-61806 has the star 10-41 deg from the Sun; ZTF has never observed it closer than 39 deg. "P1 is therefore very likely unresolvable as sealed". Recorded before the window; the seal was not changed.
- **Hypothesis text cannot be edited**: H1 still reads "opaque ... 60-100 Rsun ... crosses the red giant" (C26 notes it).
- **Rules tuned on the calibration set after seeing it**: "has a maximum" replaced "mostly at maximum", and four events (not three) are needed to call a cadence periodic, because R CrB's own three declines spaced evenly. The 14/14 recall is therefore partly in-sample.
- **README inconsistencies.** The funnel ends "worth a case: 2" but "What survived" lists three objects, one of them (T20-5021) ATLAS-only and outside the northern ZTF funnel.
- **Found later by H-0014**: H-0004's Gaia ids were saved as floats (`4.756341994426711e+18`), up to +/-512 off; and H-0004 "had run VSX only on its final shortlist and never fetched these southern or non-ZTF stars", so a DR3 pass over the list re-found 7 known R CrB stars. Its 45 "deep declines" were mostly Miras.

**5. Unfinished.** The southern half: README says 1,067 queued on a shared ATLAS server at ~3 stars/hour, 10 done; `scored.csv` says 1,089 not fetched. There is no later commit under `hunts/H-0004` completing it (H-0014 covered the list with Gaia DR3 2014-17 only). T20-41 and T20-5021 need cases. Fourteen "slow or noisy" uncatalogued picks were dismissed by eye with no recorded criteria. OS-0015: spectrum at maximum; eccentric-orbit secondary near phase 0.36-0.44 (0.11-0.14 mag in r, recurring in 2024 and 2025, C24); NEOWISE 0.09-0.12 mag brightening near eclipse phase (C20, "a lead"). `docs/OPEN_QUESTIONS.md` lists four human decisions (confirmation criterion, spectra, courtesy to Tisserand/Karambelkar, venue), all open.

**6. Sealed predictions** (in `cases/OS-0015/case.yaml`, registered 2026-10-27T19:34:18Z; graded on `ZTF:ZTF_r`):

- P1: at least one ZTF r night in MJD 61770-61806 (2028 Jan 17 +/- 18 d) fainter than 15.78. p = 0.75, resolve by 2028-03-01. Likely unresolvable (C23).
- P2: no ZTF r night in MJD 61380-61740 (2027 season) fainter than 15.3. p = 0.70, resolve by 2028-01-01.

Both need ZTF 2027-28 data to become public.

**7. Tools produced.** `src/oddsky/data/atlas.py` (ATLAS forced photometry client), `src/oddsky/analysis/fades.py` (`fade_events`, `rcb_features`), `src/oddsky/data/aavso.py`. Referee-requested fixes: per-cycle depth in `fold`, single deep nights in `find_excursions`, keep flagged ZTF rows, novelty against ATLAS-VAR and Gaia DR2 LPV.

**8. Completeness.** Recall on known decliners 14/14 (AAVSO) and 14/14 (ZTF) with partially in-sample rules; binomial 95% lower bound ~0.77 each even if taken at face value. No false-positive rate beyond the funnel itself: 63 `rcb_like` out of 473 scored, of which 47 were catalogued non-RCB variables, so precision for "is an R CrB star" on this pool is 0 of 63.

---

## H-0005: the Gaia alerts nobody finished

History: one commit, `0784daf` (2026-10-28).

**1. Question.** Which fading Gaia Science Alerts (2016-2025) on ordinary-looking stars were never explained, and what did those stars do before and after the alert?

**2. Data and method.** `alerts.csv` 27,076 alerts -> 173 fading > 0.5 mag, historic G < 16.5, class "unknown" (`candidates.csv`, 173 rows) -> 79 whose comment names no class or young star -> 12 dwarfs (parallax/error > 5, M_G > 4) -> 12 followed up -> 4 candidates. Archives: Gaia alerts and DR3 epochs, ZTF, NEOWISE, AllWISE, 2MASS, Pan-STARRS DR2, CRTS, POSS plates (`dss/`), TESS, ATLAS. Scripts `scripts/hunt_h0005_*.py`. No cloud compute.

**3. Results.**

- Gaia20cdd (Gaia DR3 1624711296862985472): at least ten dimming events 2007-2025, up to 3.55 mag in g, hours to ~300 d, in CRTS, PS1, Gaia, ZTF (two fields), NEOWISE, TESS, ATLAS; thick-disk K dwarf (parallax 0.624 +/- 0.035 mas) with W1-W2 = 0.23 +/- 0.04 and a 4.8 sigma W3 excess (T ~ 500 K). The dimming is DEMONSTRATED. "Old field main-sequence dipper, VSX type NL/VY: is wrong" is PROVISIONAL (no spectrum; rests on GALEX NUV and Gaia H-alpha pseudo-EW +0.09 +/- 0.11 nm).
- Gaia20fgk (Gaia DR3 523457286761045120): faint at every sampled epoch 1991.7-2015.5, bright 1954.7, 2015.6-2020.4 and 2024-2026; fades 3-5+ mag. The photometric history is DEMONSTRATED (eight datasets; plate photometry reproduced by the referee: O -0.16, E +0.14, J +2.85, N +1.75, F +6.42). Nature PROVISIONAL (referee: YSO fader or VY Scl low states, ~0.7 combined).
- Gaia20fmb and Gaia20cmg: UNTESTED (not refereed). Gaia20dhm: "slow 1-mag fade, unexplained but not pursued".
- The 392.2-day clock of Gaia20cdd: DISPROVED.

**4. Where Oddsky fooled itself.**

- **The 392.2-day clock.** Fitted to four hand-picked minima with a quoted false-alarm rate of 0.25% from a 300-500 d search. Referee (`reviews/Gaia20cdd-referee-2026-10-28.md`): scanning 150-1300 d gives 2.5% before counting post-hoc choices; CRTS and PS1 data the case never fetched hold three more deep minima at phases -0.12, 0.56, 0.50; P/2 fits equally; several complexes outlast the period; one minimum was a single Gaia point whose +/-8-15 d freedom moves the rms from 1.0 to 6.7 d. Root cause: a period quoted without every archive covering the span and with a trials factor confined to the range already chosen. The retracted clock's prediction (MJD 61317, 2026 Oct 4; first mis-converted to Nov 14) was then checked: ATLAS shows no dip (o +0.06 on Sep 27, +0.12 on Oct 17).
- **"Nearly grey", "five episodes", "nothing found"**: all wrong. W1 dimmed 0.42 mag when i dimmed 3.07; at least ten events; the star is in VSX (Otero 2020) and ATLAS-VAR.
- **Gaia20fgk as "a Sun-like dwarf behind an external, grey, optically thick occulter"**: withdrawn. Gaia shows H-alpha pseudo-EW -0.72 nm (most extreme 0.1% of 3,738 field stars) and GSP-Phot [M/H] = -4.09 (a failed fit). "Shrinking durations" and a "~10-year period" had no basis; two PS1 points quoted in the text fail the investigators' own quality cut. Root cause: taking "dwarf"/"Sun-like" from GSP-Phot without a validity gate, and writing "flat" without comparing rms (0.155 mag) to errors (0.02).
- **NEOWISE visit medians biased bright** when built from 1-4 of ~20 frames; in-eclipse W1 values are upper envelopes.
- **Outage read as absence.** SIMBAD/CDS were unreachable all day; VSX returned a Cloudflare 403; the first Gaia20cdd novelty statement was "nothing found". Tool changes requested: VizieR/VSX mirror fallbacks, a CRTS client (none exists), automatic P/2 and 2P folds with a "covered cycles with no event" count, Monte Carlo over the full period range, detection fraction per NEOWISE visit, gate on `mh_gspphot > -2.5`, default Gaia epoch fetch for alert candidates. The H-0005 files do not show which of these were implemented.
- **The two pilots that preceded the hunt** (1,746 "vanishing excesses" and 46,760 "grey single-visit dips", 98% of the clean ones in Feb-Oct 2019) were artifacts of the sky1 merge bug plus Mira halos; this is how the bug was found.

**5. Unfinished.** No Oddsky case exists for any H-0005 object (no ledger, no Skeptic run, no call ids). One spectrum each for Gaia20fgk (bright now, g ~ 17) and Gaia20cdd. IPHAS, SIMBAD and the full Tzanidakis+2025 machine-readable table (81 ZTF main-sequence dippers) were never checked. TESS sectors 75-86 for Gaia20cdd. The weak ~196-d tendency (8 of 11 minima within +/-8 d; "a few percent after trials") is open; next grid points MJD 61317 + 196.1 n. VSX type correction not proposed. 161 of the 173 fading "unknown" alerts were set aside by comment text or giant/dwarf cuts without individual checks.

**6. Sealed predictions.** None. The write-up explicitly declines to date Gaia20fgk's next fade.

**7. Tools produced.** Scripts only: `scripts/hunt_h0005_dss_phot.py` (relative photometry on POSS plates against Gaia stars), `hunt_h0005_fgk_compile.py`, `hunt_h0005_tess_pixels.py`. `hunts/H-0005/alerts.csv` became the local Gaia alerts index reused by H-0007 to H-0010.

**8. Completeness.** None. The referee's permutation tests are for one star's periodicity. Referee scripts live in `~/oddsky-runs/research-2026-10-28/` (outside the repo), so the period tests are not reproducible from the repo.

---

## H-0006: dust that vanished

History: `48d0c79` (2026-10-28), `32a9ad0` (audit), `f9f6373` (2026-10-30, literature check, PR #47).

**1. Question.** Which stars had warm dust when WISE first looked and lost it during NEOWISE (2014-2024), as TYC 8241 2652 1 did? The H-0002 sky table made it a single query.

**2. Data and method.** `sky1_features` query #3 (`hunts/H-0002/queries.sql`): >= 12 visits, baseline W2 scatter < 0.05, W1 < 13, W1-W2 excess > 0.25, W2 fainter by > 0.2, excess down > 60%. 108 flags (`flags.csv`, 108 rows) -> 11 Gaia stars with parallax/error > 5 (`vetted.csv`, 11 rows) -> 2 still down > 40% without the final visit -> 1 after CatWISE red-neighbour, Gaia AGN and centroid tests. Scripts `scripts/hunt_h0006_pull.py`, `_vet.py`, `_sheet.py`. One BigQuery query plus IRSA pulls.

**3. Results.**

- **J160708.51-320101.1** (Gaia DR3 6036595883378187008, Upper Sco / rho Sco, ~M1, 147 pc, Luhman 2022b "full" disk): W1-W2 0.29-0.57 over 16 visits to Aug 2021, then 0.05-0.11 on all five visits from Feb 2022 to mid-2024; SPHEREx 2025-26 gives 15.9 mJy at 4.4-5.0 um against ~31 mJy pre-step. The step is DEMONSTRATED in two instruments (raw IRSA exposures 12-26 per post-step visit, a constant control star 18.5" away, both scan directions, centroid test; SPHEREx). Referee: mundane ~3%. "Inner disk cleared" is UNTESTED: nothing has measured 10-24 um since 2010 (W3 = 7.51, W4 = 5.05). Novelty PROVISIONAL: 0 ADS hits on 26 name forms, absent from VarWISE; precedent PDS 70 (Gaidos et al. 2024, off for up to a year then back). Status in README: "survives; interpretation open; not announced". It was never made a case.
- J124045.55-155542.0 (halo G dwarf, [M/H] = -1.4): DISPROVED, a blend separating from a static red AGN 5" east (centroid drift -14 +/- 3 mas/yr).
- LMC J053700.12-712445.9 and SMC J010347.02-723643.0: DISPROVED by the second referee (`reviews/claude-referee-mc-2026-10-28.md`): catalogued C-rich SR AGB stars (OGLE-LMC-LPV-74526, P = 452 d with a 4,525 d trend; OGLE-SMC-LPV-15813, P = 1,159 d), P(mundane) 0.90 and 0.95.

**4. Where Oddsky fooled itself.**

- **The survivor's selection depended on the sky1 bug.** In sky2 the same query returns 24 flags, not 108, and J160708 no longer passes the quiet-baseline cut (true baseline scatter 0.137 against a cut of 0.05). Its vetting (IRSA single exposures, SPHEREx) is unaffected, but the "funnel" that found it does not reproduce. The README says the funnel "should be repeated" on sky2; there is no record that it was.
- **8 of 9 final-visit failures and an LMC "phantom visit"** (MJD 58674.93, n = 110, no IRSA exposure behind it) were the merge bug.
- **Column semantics.** `color_end` and `w2_end` are changes from baseline, not end values; the vanishing-dust query H-0002 had left in `queries.sql` read them as colours and returned 1,995 red sources (fixed).
- **Magellanic pair.** Claimed as dust loss after an instrument control passed (same-pixel stars change by < 0.05 mag/yr). The control was fine; the physics was not checked: both are known LPVs and VarWISE variables, the SMC star's excess had risen from ~0.1 (2008-10) to 0.34 (2014) before falling, and fades and rises pass the cut about 1:1 among 188 similar sources. "~1 year collapse" was the W2 step, not the colour decline (6.4 and 8 yr). Rule adopted: pair every "fade" query with the mirror "rise" query; veto LPVs/carbon stars (Gaia `vari_long_period_variable`, OGLE) first; check the pre-baseline history (AllWISE MEP, Spitzer).
- **Silent client failures.** `oddsky.data.tess` failed silently without `lightkurve`; `oddsky.data.asassn` needs `skypatrol`; neither raised an error the investigators saw. `hunt_h0006_vet.drift` fitted RA only.
- "M1.5" spectral type was Kuruwita et al.'s RV template, not a classification (corrected in README); "Upper Sco or Lupus" corrected to rho Sco.

**5. Unfinished.** 10-20 um photometry now (the decisive observation; needs a human with telescope access). High-resolution spectrum and RV epochs (Kuruwita's four RVs span 9 km/s). No optical light curve across Aug 2021 - Feb 2022 except ATLAS half-year medians (flat within 0.04 mag). Not checked: an all-catalogue VizieR cone search, ATels. The 34 no-parallax flags produced only the two killed Magellanic stars; the sky2 list of 24 was not re-vetted. The 2014 visits are missing from the sky pass for both Magellanic stars (a second sky-pass defect reported by the referee, `_read_release`; no fix recorded).

**6. Sealed predictions.** None.

**7. Tools produced.** Forced SPHEREx photometry scripts (in the referee scratch area and `cases/OS-0013/reviews/spherex-2026-10-30/scripts/`); a requested `oddsky.data.spherex` client does not exist in `src/oddsky/data/`. Empirical NEOWISE-epoch M-dwarf photosphere colour (W1-W2 = 0.09 +/- 0.04 for BP-RP 2.25-2.45).

**8. Completeness.** None. The referee scripts for both reports are in `/tmp/referee_h0005*` (not in the repo).

---

## H-0007: one night in the infrared

History: `b40c93d`, `449e136`, `3d688ca`, `58ed46c` (all 2026-10-29), `d05dad5` (2026-10-30, exact Gaia ids).

**1. Question.** Which ordinary stars were much brighter or fainter on exactly one of NEOWISE's ~21 day-long visits and normal on all others, equally at 3.4 and 4.6 um? An achromatic one-visit brightening is the signature of microlensing.

**2. Data and method.** BigQuery `sky2_lightcurves` (|b| >= 10 deg; stored only for W1 < 13 with W2 peak-to-peak >= 0.3 mag or a W2 rise).

- Pass 1 (`scripts/hunt_h0007_dips.py`): 17,545,832 quiet stars, 5,303 with stored light curves; event = W1 and W2 both >= 0.25 mag and >= 5 sigma. 74 dimming stars (58 in VSX, 16 not; `work/novsx.csv` has 16 rows), 62 brightening.
- Pass 2 (`hunt_h0007_lens.py`): 79,191 stars; 1-3 consecutive visits >= max(0.15 mag, 6 sigma) in both bands, |dW1 - dW2| <= 0.08 + 0.12|dW|, every other visit within 4 sigma. 107 brightenings + 87 fades (`work/lens_events.csv`, 194 rows); 36 + 63 stellar-coloured, not at an edge; 20 + 38 already in VSX.
- Pass 3 (`hunt_h0007_faint_fetch.py`, `hunt_h0007_faint.py`): 64,451,651 stars with 13 <= W1 < 15; 7,804 with catalogue swings >= 0.4 mag in both bands; IRSA single exposures for each. 64 events (`work/faint_events.csv`), 30 clean (`work/faint_clean.csv`).
- Cross-check run `sky2keep` on Google Cloud (`infra/gcp/neowise_keep.py`): 3,610 of 3,635 pixels; the job ended FAILED on 25 dense pixels. No cost recorded.

**3. Results.**

- Blind recoveries: OS-0014 (deepest Sun-like dip), 13 dwarf novae/CVs in pass 2 and 10 in pass 3, Gaia20fnr, and the Gaia DR3 lens 4084984459435880064 (NEOWISE A ~ 12, dW1 = -2.69, dW2 = -2.71; Gaia amplitudes 2.99/3.01/3.02 in BP/G/RP). DEMONSTRATED.
- **OS-0016**, Gaia DR3 170329679884731008 (red-clump giant, ~3 kpc, l = 162.8, b = -15.3). NEOWISE x2.731 (W1) and x2.716 (W2) on 2017 Aug 27-28 in 13 exposures; 211 field stars +0.002 +/- 0.007 mag. ATLAS (2,911 o frames 2015-2026): one event, x2.79 on the NEOWISE night, peak ~x7.3 on Sep 13, nothing else in 11 years. The event is DEMONSTRATED (two instruments). Microlensing ~0.95 (second referee). Asymmetric light curve DEMONSTRATED (symmetric model chi2 462/69 vs 98/67; both ATLAS units). Annual parallax PROVISIONAL ("candidate measurement": only pi_E,par ~ 0.62 robust; |piE| 0.6-1.6; constant acceleration fits better, chi2 78.7). Lens mass: not measured.
- **OS-0017**, Gaia DR3 6772245406602788608 (halo K giant, > ~6 kpc). NEOWISE x1.98 in both bands on 2020 Apr 9-10 (only one of 2,021 field stars to change); ATLAS x2.42 on Mar 11, x1.99 on Apr 10, 88 nights, two units, c/o = 1.05 +/- 0.03; ZTF tail (only one of 84 quadrant stars). DEMONSTRATED (three surveys). Peak and rise unobserved; parallax model PROVISIONAL (joint chi2 715 -> 460). P(mundane) 0.02.
- DX And: P_orb = 0.440972 d from TESS (4 sectors, phase-coherent 2019-2024: 250, 249, 241, 246 deg) and ATLAS (0.440971/0.440973 d), against the catalogued 0.440502 d (a likely one-year alias). DEMONSTRATED in two instruments, "not refereed", literature not read (web search only), not reported.
- VSX type error: ASASSN-V J185744.81-204632.6 typed YSO is a Gaia DR3 microlensing event on a K giant.
- Two deepest uncatalogued fades (J191517.51-230501.6, J181854.69-500545.7): DISPROVED, AllWISE association flipping between components of 1.9" pairs.

**4. Where Oddsky fooled itself.**

- **Faint "brightenings" are mostly latents.** 33 of 55 pass-3 brightenings sit in a visit with persistence/halo flags on 20-80% of frames (0% in other visits), chi2 3-13 times normal. Caught by the exposure-level check built during the hunt.
- **CAPTCHA read as "no match".** `vsx.aavso.org` rate-limits after ~150 cone queries; the script treated the CAPTCHA page as an empty result, so DX And "looked uncatalogued for an hour". Fix: `scripts/hunt_h0007_vsx.py` uses the VizieR mirror `vizier.idia.ac.za` and reports errors as errors.
- **Float ids again**: a cross-match table whose Gaia ids became float once a row had no match (and, per H-0008's README, the H-0007 tables "fixed" that day were re-corrupted the next).
- **OS-0016 first write-up** (first referee, `reviews/claude-referee-2026-10-29.md`): "tE >~ 20 d from the in-visit slope" was wrong (the slope locates the peak, says little about tE; grid fit gives 6-53 d); "ZTF r rms 0.05" was 0.011 after `catflags = 0`; "18 control stars" were mostly 3-5 mag fainter than the target (replaced by 211 magnitude-matched); a link pointed to a file that did not exist.
- **OS-0016 parallax overclaim** (second referee, `reviews/claude-referee-2-2026-10-29.md`): "piE = 1.05 +/- 0.13, 0.19 Msun at 0.5 kpc" had P ~ 0.3 of being an honest interval. pi_perp moves from -0.45 to -1.4 with a 1% zero point for ATLAS unit 02a; a second u0 solution (tE 51.8 d) existed; MCMC was seeded in one mode; fs = 1 was assumed and reported as measured. The first fit text had also called the curve "symmetric with Paczynski shape" (rejected at delta chi2 ~ 365). Nightly binning with `floor(mjd - 0.3)` split Hawaii nights.
- **OS-0017 first write-up** (`reviews/claude-referee-J193353-2026-10-29.md`): "the visit shows a slow decline" (slope within the star's own baseline-visit distribution); "one exposure 4 days later still x1.75" was a moon-masked frame; Teff 5,840 K assumed A_G 3.6 times the dust map (really ~4,900 K); "peaking before Apr 9" from an uninformative slope.
- **The referee fooled itself too.** The first OS-0017 referee fitted t0 = 2020 Apr 10 +/- 7 d, A = 1.95 and predicted ATLAS accordingly; ATLAS showed the peak ~3 weeks earlier and higher (x2.42 on Mar 11). The ATLAS referee (`reviews/claude-referee-J193353-atlas-2026-10-29.md`) records that the first referee's "Apr 2-17 range was 2-3 weeks off" and adds a practice rule: quote the profile range when one epoch pins the peak. The investigators' no-parallax fit (tE 62.7 +/- 1.1 d) had covariance errors with an unsampled peak and was reported as "agreement" where it systematically under-predicted.

**5. Unfinished.**

- Open leads listed in the README, none pursued: single-visit 0.3-0.5 mag grey dips with no VSX entry, likely long-period EBs: J051437.36-103357.0 (halo giant, 40 ZTF points 0.2-0.43 mag deep), J181519.10+093636.5 (dips in pairs ~25 d apart every ~324 d), J173006.47-101342.6 (P ~ 222 d or alias), J160841.91-105450.3, J233050.98-092126.7. ZTF files are in `hunts/H-0007/work/ztf_*.csv`.
- Pass 3 covered W1 13-15 only for stars with catalogue swings >= 0.4 mag; events with A < 1.45 on faint stars were never searched (addressed in part by H-0008).
- 63 stellar-coloured fades from pass 2: 38 in VSX, the rest only spot-checked (two artifacts).
- DX And: in outburst on 2026 Oct 25-26; no follow-up or report.
- OS-0016: ASAS-SN (service down since 2026-10-13) as a third instrument for the asymmetry; ADS unchecked; AO imaging of the lens ~2030. OS-0017: ASAS-SN for 2020 Feb-Mar; MOA 2020 unchecked; Gaia transits on 2020 Feb 28, Mar 12, Apr 17 with no alert (DR5).

**6. Sealed predictions.**

- `cases/OS-0016/case.yaml` P1 (registered 2026-10-29T15:48:50Z): Gaia DR4 `GAIA:G` brightest night in MJD 57954-58019 at least 1.0 mag brighter than the MJD 56800-57900 median (models: -0.40, -0.88, -2.07 on Jul 27, Aug 22, Sep 18). p = 0.80, resolve by 2027-06-30. Graded by Gaia DR4 (2 Dec 2026). The Sep 18 transit is a single field of view; H-0008 later changed the grader to keep variability-outlier transits, a change made before DR4 exists but after this seal.
- OS-0017: none sealed (`predictions: []`); the DR5 numbers (-0.6, -1.0, -0.6) are prose only.

**7. Tools produced.** `scripts/hunt_h0007_exposures.py` (exposure-level vetting with magnitude-matched controls), `hunt_h0007_lensfit.py` (became `lens_fit`), `hunt_h0007_xmatch.py`, `hunt_h0007_vsx.py` (reused by H-0008/9), `infra/gcp/neowise_keep.py`. Requested additions: GOST transit lookup in `oddsky.data.gaia`, unit column and saturation flag in `oddsky.data.atlas`, comparison-star correction for ZTF.

**8. Completeness.** No injection test. Two expected-rate estimates by the referee: ~0.07 events like OS-0016 expected among the hunt's anticentre stars (optical depth ~1.1e-8), "a 1-in-15 outcome"; optical depth ~9e-8 on OS-0017's sightline, "a few A >~ 2 snapshots" expected among 64.5 M faint stars. These are order-of-magnitude consistency checks, not a selection function. Cross-check agreement: 37 of 39 cloud-run brightenings also in the exposure-level list.

---

## H-0008: the lensing sky

History: `b4be434` (2026-10-29), `d05dad5`, `f4accee` (PR #45, whole sky incl. LMC), `43c9285` (#46, OS-0018/0019), `f9f6373`, `db61e96` (#48, southern ATLAS), `51e92a8` (#50), `8d00dfa` (#51), `e3d6c45` (#52), `ddcd772` (#54), all 2026-10-30/31.

**1. Question.** Search every NEOWISE star, Galactic plane included, for one-visit achromatic brightenings. NEOWISE is too sparse to find most events, but achromaticity from 3.4 to 4.6 um is rare in anything else.

**2. Data and method.** Run `sky3lens` (`infra/gcp/neowise_lens.py`, `sky3lens*.json`): all 12,288 HEALPix pixels (27 densest on 64 GB machines), 106.7 billion detections, 194.7 M stars with >= 10 visits, "about 3 hours" on spot VMs; no cost recorded. Event: 1-3 consecutive visits brighter in W1 and W2 by >= max(0.2 mag, 6 sigma), equal to 0.1 + 15%, all other visits quiet. Funnel: 2,465 events -> 1,022 isolated brightenings not at an edge (`work/sky3_brighten.csv`, 1,022 rows; 821 isolated fades not followed; 622 at first/last visit) -> 666 clean (`sky3_clean.csv`) -> classes in `sky3_classified.csv`: 64 known lenses, 2 own, 41 CV, 26 young star, 105 other variable, 428 unclassified; 66 strong (`sky3_strong.csv`). Reference list `ext/reference_lenses.csv` (KMTNet 2016-2024, OGLE EWS 2014-2025, OGLE GVS, Gaia DR3 and alerts, Zhai+2024 all 177, Rodriguez+2022, Medford+2023, two TNS candidates). Follow-up: ZTF, ATLAS forced photometry (tasks 5272650-1 and a queue of ten, `work/atlas/queue.csv`).

**3. Results.**

- 64 known microlensing events recovered blind (60 by position and time; 4 on VSX type alone). DEMONSTRATED: 0 matches in 200 position-shifted trials; time-shift trials give 0-3, so <= ~2 chance matches (`reviews/claude-referee-2026-10-30/` r10).
- **OS-0018**, J180624.78-090411.4 (Gaia DR3 4158424169627436800, ZTF22abjkknd): single symmetric event, x5.4 at 2022 Sep 19-20 in ATLAS (24-26 nights near peak), x3.5 in NEOWISE on Aug 31; tE 112-131 d (95%), 113-153 d across 18 reductions; u0 0.16-0.23; beats a Pearson VII bump by delta chi2 26-88. DEMONSTRATED (ATLAS + ZTF + NEOWISE); P(microlensing) 0.95 (ATLAS referee). "Apparently unreported" PROVISIONAL (MOA, ASAS-SN unchecked; ADS full text misses 2 of 7 positive controls). No lens mass (allowed ~0.3-10 Msun).
- **OS-0019**, J183040.98-220950.3 (ZTF22aalviwh): real, single, achromatic x1.55-1.6 brightening, 2022 Aug 15-20, on the M giant (ZTF difference centroid 0.09"). PROVISIONAL as a lens (P 0.65): tE runs 77 to > 700 d with reduction choices and a lens needs 80-90% blend Gaia does not see. Fitted parameters WITHDRAWN. Note `case.yaml` status says `reproduced` (the brightening), while the README table says "Candidate".
- Southern ATLAS follow-up of ten: J163539 (P 0.75, now OS-0020), J173150 (0.55, OS-0021), J174440 = Gaia23boj (0.70), J191120 = Gaia21atr (0.55), J175634 (0.75, OS-0028), J174744 (0.40), J075219 (0.30), J075928 (unusable), J185846 and J182120 (not lenses). All PROVISIONAL.
- NEOWISE recovery fractions (referee, real visit dates): inner bulge 6/239 = 2.5% (0.9-5.4%); elsewhere 4/29 = 14% (3.9-32%); Zhai disk 6/85; disk events with AllWISE W1 <= 15: 6/15 = 40% (16-68%). PROVISIONAL (small numbers).
- "About 80% of the unclassified behave like ordinary variables; 10-25% lens-like" (achromaticity mixture 0.19, 68% range 0.13-0.27). PROVISIONAL.
- "Four new microlensing events": three DISPROVED as new. First-draft efficiency figures (KMT 3/167, OGLE 4/118, Gaia 4/7): WITHDRAWN.

**4. Where Oddsky fooled itself.**

- **Three false discoveries from an incomplete reference list.** The first README called J204610, J190512, J173342 and J180624 "new". The referee (`reviews/claude-referee-2026-10-30.md`) found J204610 = ZTF22aagdkla and J190512 = ZTF21aaowecs in the full Zhai et al. 2024 machine-readable table (177 events; the investigators had 52 rows from the arXiv HTML), and J173342 = AT 2021aicc on TNS as an ALeRCE microlensing candidate. Root causes: online-only journal tables not fetched; TNS returned HTTP 429 and the vet script wrote an empty string, read as "nothing there" (the `tns` column was empty for all 70 strong events; a paced re-query found objects at 7). Fix: `scripts/hunt_h0008_vet.py` records non-200 as an error (line 30 comment: "429 = rate limited: an error, never 'nothing there'"); `scripts/hunt_tns_retry.py`; reference list rebuilt (`hunt_h0008_reference.py`, `hunt_h0008_zhai.py`).
- **Float ids, twice more.** Concatenating empty per-pixel tables made `allwise_cntr` float; the VSX step re-read the cross-match without fixing dtype, so Gaia ids became `4.08e+18`. The id-based `gaiadr3.vari_microlensing` check then returned an empty table silently. Counts were unchanged only because all 14 DR3 lenses had also matched by position.
- **Efficiency model wrong.** `hunt_h0008_efficiency.py` assumed NEOWISE sees a star when solar elongation is 90 +/- 1 deg; at the real visit times 63% of visits fall outside that window (one of the two yearly visits drifts ~3 weeks). "Catchable" used an optical magnitude, not the W1 flux share: most recoveries were "not catchable" (KMT 7 of 10). Claim "works as a survey in the disk/halo" replaced by "a useful independent detector for bright disk events, not yet a survey with a known selection function".
- **Structural blind spots found by the referee**: saturated peaks dropped (ZTF19abagvae, +2.54 mag in W1, absent from the raw table); "every other visit quiet" rejects 31% of tE 100-150 d and 34% of tE > 150 d events against ~6% for tE < 70 d (noise-free simulation, r20); only AllWISE-matched sources searched (59 of 85 Zhai disk events have none within 3"). These motivated H-0009.
- **First ATLAS fit of OS-0018/0019** (`reviews/claude-referee-atlas-2026-10-30.md`): a chi/N < 10 cut removed the peak; baseline taken inside the lens wings (|dt| > 250 d, now 400 d); the only ZTF data on the rise (r field 1428) dropped; baseline scatter double-counted; a Gaussian as the only rival shape.
- **Sealed-prediction design flaw caught before sealing**: GOST puts only 2 Gaia transits in OS-0018's drafted DR5 window and 1 in OS-0019's; the grader returns "unresolvable" below 3 points. Also the grader dropped Gaia's variability-outlier transits, which during a lens peak are the peak. Windows were widened and the grader changed (`src/oddsky/data/gaia_epoch.py` keeps "rejected_by_variability" rows, flagged) before any DR4 data existed.
- **Southern first pass** (`reviews/claude-referee-atlas10-2026-10-30.md`): J191120's "x110 spike" and J075219's "x48" were ratios to near-zero or negative ATLAS c baselines (really x30-50 and x5-8); "single-night" events had 20 and 6 nights above 5 sigma; blend fractions at the fit bounds (0.02, 1.5) were reported as values; a claimed delta chi2 of 7,900 over a bump was 65-117 with fair fits. Lesson: equal W1 and W2 brightening is no lens test when W1-W2 is already ~0; both non-lenses passed it.
- **J175634's "parallax solution"** (tE 92 d, u0 0.02, fs 0.07) was a blending degeneracy; static tE ~ 11 d was right (`reviews/claude-referee-atlas10b-2026-10-31.md`). J174744's "brightening from 2021 Oct" fell in the conjunction gap.
- The Gaia "VARIABLE flag 0.7%" statistic for the unclassified was circular (VSX includes Gaia DR3 classes); dropped.
- Document hygiene: the README's section on the 428 unclassified has lost its heading (text starts "They cluster in the Galactic plane"); it cites "66 strong" and "70 strong events of the first pass"; the referee report speaks of 60 known and 432 unclassified (pre-correction numbers).

**5. Unfinished.**

- 428 unclassified clean brightenings; of 66 strong, most lie south of ZTF. 821 isolated one-visit fades "not followed up" (taken up in H-0016 section 6: 701 clean, 177 catalogued EBs).
- 622 events at the first or last visit were discarded unexamined.
- TNS report for OS-0018 drafted, not filed (`drafts/tns_report_OS-0018.md`); needs the owner's account; whether TNS accepts a years-old event is unverified.
- J175634 (OS-0028): GOST puts a Gaia transit at 2022 Mar 25 00:11 UT, at t0, predicted 2.1-2.8 mag bright, and there is no Gaia alert; only DR5 can test.
- Why Gaia did not alert on J163539 or J173150; MOA 2022 (alert page empty); OGLE photometry of Gaia23boj; ASAS-SN.
- Four Gaia alerts never classified coincide with strong achromatic events: Gaia21atr, Gaia23boj, Gaia23bnj, Gaia23crp.
- Efficiency never recomputed with a W1-based criterion (the referee's follow-up 4).

**6. Sealed predictions** (in the case files, registered 2026-10-30T15:28-15:32Z, all on `GAIA:G`).

- OS-0018 P1: DR4, no night in 2014 Jul - 2020 Jan more than 0.5 mag brighter than the median (p 0.85). P2/P3: DR4 median 2014 Jul - 2016 Jun within 0.1 mag of 2018 Jan - 2020 Jan (p 0.90, 0.95; tests that ATLAS's 10-40% low pre-2019 flux is instrumental). All resolve by 2027-12-31. P4: DR5 brightest night in 2022 Feb - 2023 May more than 1.2 mag brighter than 2015-2021 (p 0.85). P5, P6: DR5 rising and falling wings > 0.1 mag (p 0.80, 0.85). Resolve by 2032-12-31.
- OS-0019 P1: DR4 no repeat > 0.3 mag (p 0.80, by 2027-12-31). P2: DR5 brightest night in 2022 Feb - 2023 May > 0.3 mag brighter (p 0.85, by 2032-12-31).
- OS-0020 and OS-0021 (H-0008 objects) were sealed under H-0009 (below).
- P1 of each lens case is a low-information "no repeat" bet; P2/P3 of OS-0018 are the same test twice (two-sided form), counted as two ledger entries.

**7. Tools produced.** `lens_fit` (`src/oddsky/tools.py` line 343; engine `src/oddsky/analysis/lensing.py`, class `Problem`): point lens with and without annual parallax, per-series blending, chi-square profile ranges, warnings for unsampled peaks and asymmetry. Reproduces OS-0016 (tE 47-52 d) and OS-0017 (t0 2020 Mar 19-22, tE 39-48 d). `infra/gcp/neowise_lens.py`; `scripts/hunt_h0008_events.py`, `_classify.py`, `_vet.py`, `_reference.py`, `_ads.py`, `_atlas_fit.py`; the referee's excess-flux fit library `reviews/claude-referee-atlas10-2026-10-30/fitlib.py` (copied forward, not promoted to `src/`).

**8. Completeness / false-positive quantification.** This hunt has the most: (a) false-match rate of the catalogue cross-match (0 in 200 position shifts; <= 2 by time); (b) recovery fractions against catalogued events at real visit dates, with binomial intervals; (c) a noise-free simulation of the quiet-elsewhere rule's loss versus tE; (d) an achromaticity mixture estimate for the unclassified. There is still no injection-recovery into real NEOWISE light curves, no efficiency as a function of (tE, u0, W1, crowding), and no estimate of how many strong unclassified events are expected from non-lens variables. The referee's sentence stands: "not yet a survey with a known selection function".

---

## H-0009: the long lenses

History: `43c9285` (2026-10-30, long-lens pass), `56be3e6` (#49, survey done), `51e92a8` (#50, six DR4 predictions), `ee9621d` (#53, ATLAS referee, artifact test), `ddcd772` (#54, OS-0026..28), `46339fc` (#55, DR3 sweep), `9b124d8` (#56, OS-0029), `c9e0cfb` (#57, ensemble forecast), 2026-10-30/31.

**1. Question.** Rerun the all-sky search without H-0008's blind spots (saturated peaks, multi-visit long events), because black-hole lenses have tE > 100 d.

**2. Data and method.** `infra/gcp/neowise_lens.py --mode long`, run `sky4long` (`sky4long.json` 12,261 pixels; `_lmc.json` 27 on 64 GB; `_dense.json` 257 inner-plane pixels that ran out of memory on 7 GB and were rerun on 32 GB). 108.3 billion detections; 211.7 M stars with >= 10 visits. Changes: keep saturated frames (`satfrac`), keep lowercase h/d-flagged frames (`hdfrac`), keep nb 2-3 deblended frames (`nbfrac`), allow one block of up to 6 non-quiet visits. Funnel: 3,757 raw single-peaked brightenings -> 2,638 not at an edge (`work/sky4_brighten.csv`) -> 1,308 clean -> 118 known lenses, 50 CV, 36 young star, 212 other, 892 unclassified (576 one-visit, 316 two-to-six-visit) -> 122 strong unexplained (`work/sky4_strong.csv`, 122 rows; 56 not in H-0008) -> 112 after exposure-level artifacts (`frame_artifact` True for 10; `off_target` True for 31). No cost or wall time recorded.

**3. Results.**

- 118 known lenses recovered blind (114 by position and time) against 64. DEMONSTRATED as a count against the same reference list. Of the 58 new ones: 31 have halo/spike-flagged event frames, 25 deblended, 19 multi-visit, 4 saturated.
- Detection on catchable known events (`work/efficiency.csv`, confirmed): all 353: 18 strict vs 43 long; outside inner bulge 112: 12 vs 22; inner bulge 241: 6 vs 21; Zhai disk W1 <= 15, n = 15: 6 vs 10; tE > 100 d, n = 126: 5 vs 11; tE <= 100 d, n = 227: 13 vs 32. DEMONSTRATED as tabulated. The absolute rate is 43/353 = 12%; for tE > 100 d it is 11/126 = 9%. The README's own reading: most of the gain is from stars never searched, not from the long-event rule.
- Three strong events confirmed as achromatic brightenings by Gaia DR3 epoch photometry: J172057 (G x6.12, BP x6.10, RP x6.23 at -7 d; on Gaia DR3 5959812622743175552, 0.59" away, not the matched star at 2.2"; OS-0026), J180402 (G x2.60, RP x2.69; OS-0027), J180839 (G x1.52; dBP - dRP = 0.00 +/- 0.02; OS-0029). DEMONSTRATED as two-instrument achromatic events (`work/gaia_dr3_sweep.csv`, 3 rows with that verdict). The DR3 classifier labels all three MICROLENSING (0.60, 0.26, 0.21); none is in `vari_microlensing`. These are the only three of 118 with DR3 epoch photometry, so "3 of 3" is a selection effect (DR3 published epochs only for flagged-variable sources).
- ATLAS follow-up of ten: 2 lens candidates (above), J174401 inconclusive (P 0.40), 2 not lenses, 2 IR-only, 2 on a neighbour, 1 unconstrained. PROVISIONAL.
- "About 20% (95%: 6-50%) of strong in-span events are lenses on the Gaia star": 14/23 known lenses have a VARIABLE Gaia source within 4" against 3/28 strong events. PROVISIONAL; the calibration lenses are optically brighter (median G 16.1 vs 17.2) and the DR3 VARIABLE flag missed 9 of 23 known lenses.
- A black-hole lens candidate: none identified. The "long, colour-neutral" family is named as where one would hide; UNTESTED.

**4. Where Oddsky fooled itself.**

- **Relaxed rules let exposure-level artifacts in.** In some frames a brighter neighbour 2-5" away is not detected separately and its flux lands in a detection near the target; the "within 2" of the AllWISE position" rule keeps exactly those frames. 10 of the 56 new strong events (0 of the 66 shared with H-0008; 2 of 117 known lenses). Caught by the referee downloading every single exposure for all 122 strong events and 117 known lenses (`reviews/claude-referee-atlas-2026-10-31.md`). One of the README's three highlighted examples (J194519.88+274002.7) was such an artifact; another (J182621.38-175812.7) was a neighbour 2.5" away. Fix specified, not yet run: visit medians from every detection matched to the source, and re-association by centroid shift.
- **Wrong star matched.** The survey's rule (brightest Gaia star within 3") chose the wrong star for J172057, J182621 and J184240; 31 of 122 strong events (and 13 of 117 known lenses) brightened off the matched star.
- **Two more blind spots in H-0008 found while testing**: stars beside a bright one carry lowercase `h` on every frame, and in dense fields most frames are deblended, so H-0008 had never searched them (40-70% more stars per plane pixel in the long pass).
- **First ATLAS read**: J174401 "x5" was a ratio to a wide-PSF 2016-19 baseline (really x2.4-2.6); J180402's "x3" was a single wide-PSF night; J025145 "flat" actually dims 7-17% at the IR peak and is a catalogued B8 young star; peak guesses sat on unrelated ATLAS maxima months from the NEOWISE visit; nearly every blend fraction at a bound.
- **Prediction proposal defects** (`predictions/dr4_referee.md`): no `resolve_by`, so `sky.seal()` would default to window end + 30 d, i.e. 2015-2018, and close any thin check as "unresolvable" at once; four of six targets had no case for the grader to fetch; 13 proposed seals would have scored one bet up to three times (P(1b | 1a) ~ 0.99), cut to 6. A supporting test (p7, "0 of 918 transits rejected") could never see a rejected transit because NaN rows were dropped first; the CCD-deficit evidence used J163539 as its own calibrator (recalibrated on 47 DR3 lenses: median 6th percentile, likelihood ratio ~9 at <= 5th percentile).
- **Ensemble forecast defects** (`predictions/dr4_ensemble_referee.md`, nine fixes applied before sealing): the lens fraction was calibrated on "a VARIABLE Gaia source anywhere within 4"" while the DR4 rule grades only the matched star; corrected headline 11.3 -> 8.9 expected passes. Centroid likelihood ratios used an off-target rate that included frame artifacts (0.35/1.30 -> 0.48/1.16). A duplicated transit could make a PASS. OS-0025's sealed statement was misquoted.
- **Sealed stakes already look miscalibrated by the project's own later analysis**: on the ensemble's calibration, OS-0022, OS-0024 and OS-0025 pass with probability 0.24-0.29 against sealed stakes of 0.50, 0.70 and 0.45. The README says so and leaves the seals.
- **Silent fallback**: `gaia_epoch.fetch` swallowed any DR4 error and fell back to DR3. H-0014's dry run confirms the consequence would have been all 15 predictions and the ensemble waiting to the resolve-by date and closing unresolved, and adds a grader hold.
- Document hygiene: the README header still says "Status: ... candidates not yet followed up; not refereed" above two referee sections; one sentence is garbled ("102 lie within 5 deg of the plane and 112 have no ZTF window and ATLAS is the next check"); "122 strong" in the root README is pre-artifact (112 after).

**5. Unfinished.**

- 112 strong unexplained events; 10 had ATLAS. By the DR3 sweep's table of 118 deduplicated H-0008+H-0009 strong events: 3 confirmed, 25 in the DR3 span with no flagged source, 7 with no Gaia source, 29 wait for DR4, 54 wait for DR5. 19 have no Gaia DR3 source within 4".
- 31 off-target events need re-matching; for 11 of 22 examined no Gaia source reproduces the centroid shift (red IR sources).
- 892 unclassified clean events overall, 316 of them multi-visit.
- Rerun with the exposure-level fix: listed under "Next", not done in this hunt.
- Still missed: ZTF21acqomnw (8 NEOWISE visits), ZTF18absrimp (no detection associated with its AllWISE source).
- 5 Gaia alerts never classified among the strong events (`tns` column: AT 2023gcb, 2021cwl, 2023fru, 2023tvg, 2022eim).
- J173349: OGLE observed the field in 2015 with no alert.

**6. Sealed predictions.**

- Six per-event Gaia DR4 predictions, one each, cases OS-0020..0025 (sealed in `51e92a8`, 2026-10-30; resolve by 2027-12-31; graded on `GAIA:G` by the hosted grader):
  - OS-0020 J163539: median more than 1.2 mag brighter in 2017 Jul 15 - Oct 16, p 0.93.
  - OS-0021 J173150: brightest night in 2018 Feb 1 - Oct 9 more than 1.0 mag brighter, p 0.90.
  - OS-0022 J124517: median > 0.15 mag brighter in 2018 May 17 - Aug 10, p 0.50.
  - OS-0023 J160706: median > 0.5 mag brighter in 2017 Jul 11 - Sep 29, p 0.74.
  - OS-0024 J131026: median > 0.2 mag brighter in 2015 Jun 12 - Oct 5, p 0.70.
  - OS-0025 J154239: median > 0.15 mag brighter in 2017 Jul 11 - Sep 24, p 0.45 (a neighbour 3.2" away may be the variable).
  Each window holds 5-10 GOST transits; <= 3% chance of "unresolvable".
- Ensemble forecast `hunts/H-0009/predictions/dr4_ensemble.md`, sealed 2026-11-01 03:17 UTC, commit `c9e0cfb` (original `47f90fa`), sha256 `cb4bd6126cf0caf4a518d0e40018cb943bd5899cefd571a5fbe4ff081a07d187` (`docs/SEALS.md`). Sample 118 -> 64 in the DR4 span -> 50 with a Gaia star -> 47 testable (>= 2 GOST transits within +/-30 d). PASS rule: >= 2 transits within +/-30 d with flux ratio >= 1 + max(0.15, 5 s) against a baseline > 150 d away (>= 10 transits). Forecast: 8.9 passes expected (median 8; 80% 5-14; 90% 4-15), 5.7 of them lens-like; 43.3 of 47 expected to resolve; 62% of colour-measurable passes achromatic. "~20% are lens-like brightenings of the matched star" is falsified by <= 5 or >= 17 passes (conditional on non-lens priors), firmly by <= 3 or >= 20. Grader `predictions/dr4_ensemble_grade.py`; sample `dr4_ensemble_sample.csv`. Graded by Gaia DR4 epoch photometry, release scheduled 2 December 2026 (four days after this digest). The repository went public on 12 November 2026, which is the externally checkable timestamp.
- Stated power of the test (document section 3.5): a true lens fraction of 0 lands in the "too few" region with probability 0.61 and 0.4 lands in "too many" with 0.46; for a firm verdict 0.19 and 0.16. "The count cannot tell 0.15 from 0.25."

**7. Tools produced.** `infra/gcp/neowise_lens.py --mode long`; `scripts/hunt_h0009_efficiency.py`, `hunt_h0009_atlas_queue.py`, `hunt_tns_retry.py`; the exposure-level centroid test (`reviews/claude-referee-atlas-2026-10-31/` r8b, r9); `src/oddsky/data/gaia_epoch.py::fetch_report` (records which release answered and why one failed); GOST transit forecasts (`predictions/work/gost/`); the ensemble grader. Later generalised into `src/oddsky/dr4day/` and `src/oddsky/analysis/lenspop.py` (outside this digest's hunts).

**8. Completeness / false-positive quantification.**

- Recovery on catalogued events at real visit dates (table above): 12% overall, 9% for tE > 100 d, 10/15 for bright disk events.
- A seven-pixel test on named missed events.
- Artifact rate among new strong events: 10/56 = 18% frame artifacts; 31/122 = 25% off-target.
- Grader false-positive controls: 0 passes in 181 sliding-time trials on three stars; 0 of 6 at +/-400 d; simulated flat-star pass rate 0.9%.
- Still absent: injection-recovery in real exposure data; efficiency versus tE, u0, blend and crowding; an expected count of non-lens achromatic multi-visit events (the R and F scenario fractions in the forecast are, in the document's words, "judgement").

---

## Cross-cutting observations

### Recurring failure classes

1. **Identifier precision (int64 -> float64).** At least six occurrences: sky1 `visits()` (H-0002, `BUG-2026-10-28.md`); `hunt_h0002_vet.py` source ids; an H-0007 cross-match table; H-0008 twice (`allwise_cntr` after concatenating empty tables; Gaia ids as `4.08e+18`, which silently emptied a catalogue check and re-corrupted the H-0007 tables); H-0004's saved Gaia ids (found by H-0014). One regression test exists for the first. The others were fixed by regenerating tables; no repo-wide guard is recorded in these hunts.
2. **Service failure read as a negative result.** TNS 429 -> "no TNS object" (H-0008, H-0009: 32 and 60 lookups); VSX CAPTCHA -> "uncatalogued" (H-0007); CDS/SIMBAD down -> "nothing found" (H-0005); TESS/ASAS-SN clients failing silently for missing dependencies (H-0006); Gaia DR4 errors falling back to DR3 silently (H-0009). ASAS-SN Sky Patrol is reported down "since 13 Oct 2026" in the H-0006, H-0007 and H-0008 reports (the OS-0013/OS-0014 referees did obtain ASAS-SN V on 27 Oct), so the ASAS-SN checks requested for OS-0016, OS-0017, OS-0018 and J160708 were never made.
3. **Novelty claimed against an incomplete reference set.** OS-0015 ("not catalogued": ATLAS-VAR, Gaia DR2 LPV), OS-0013 (VarWISE), Gaia20cdd and Gaia20fgk (VSX), the Magellanic pair (OGLE, VarWISE), three of four H-0008 "new" lenses (Zhai full table, TNS). In every case the referee found it; in no case did the investigators. "Apparently unreported" now carries a list of what was not checked (MOA, ASAS-SN, ADS coverage) in each write-up.
4. **Period and timing overclaims from few points.** OS-0012 (P/5 alias), Gaia20cdd (392.2 d from four hand-picked minima, trials factor confined to 300-500 d), Gaia20fgk (9-10 yr period, shrinking durations), OS-0015 ("2023 ingress"), OS-0016/0017 (tE and peak date from an in-visit slope; covariance errors with an unsampled peak), and the first OS-0017 referee's own fit.
5. **Ratios to bad baselines and fit parameters at bounds reported as measurements.** J191120 "x110", J075219 "x48", J174401 "x5", J180402 "x3" (wide-PSF or negative ATLAS baselines); blend fractions at 0.02/1.5; OS-0016 fs = 1 assumed.
6. **Association and blending in a 6" beam.** AGN blends (H-0002 sky2 tier A, H-0006 halo star), deblend flips (H-0007 fades), wrong Gaia star (H-0009: 31/122), latents (H-0007: 33/55), frame artifacts (H-0009: 10/56).
7. **Physical framing ahead of the data.** "Invisible companion", "red giant 80 suns wide", "Sun-like dwarf behind an occulter", "the disk vanished", "four new events", "piE = 1.05 +/- 0.13, 0.19 Msun". Each was cut back by a referee to a plainer statement.
8. **Selection that does not reproduce.** J160708 was selected only because of the sky1 bug; H-0004's periodicity rules were adjusted on the calibration stars; the Gaia20cdd minima were hand-picked.
9. **Stale text after a retraction.** `hunts/H-0001/README.md` still asserts the retracted OS-0012 claim; `cases/OS-0011/case.yaml` still calls OS-0012 "strange"; OS-0015 H1 still says "red giant" (hypotheses are not editable); `hunts/H-0009/README.md` says "not refereed" above its referee sections; the H-0004 funnel count disagrees with its own survivor list.
10. **Reviewers are not error-free and are not independent in kind.** The 2026-10-28 audit found numeric errors in referee and fact-check claims for OS-0013, 0014, 0015 after a brief had gone to an outside advisor; a referee's ATLAS prediction failed. Referee scratch work for H-0005, H-0006 and OS-0014 sits in `/tmp` or `~/oddsky-runs`, not in the repo, so those reports cannot be re-run from the repository. From H-0007 onward referee scripts are committed under `reviews/<name>/`.

### What these hunts never measured

- **Selection functions.** No hunt ran injection-recovery through its own pipeline on real data. The nearest things are H-0008/H-0009's recovery of catalogued events (12% overall, with unknown overlap between "catchable" and what the detector can see), one noise-free simulation of a single cut, H-0004's 14/14 recall on a partly in-sample calibration set, and single positive controls (ASASSN-21qj). Consequence: every negative result ("no new dipper", "no new afterglow in 24.5 M photospheres", "no new R CrB") lacks a sensitivity statement, and no event rate or optical depth can be derived from 118 recoveries or 112 candidates.
- **False-positive rates of the detectors.** H-0008 measured the catalogue-match false rate, and H-0009 the grader's flat-star pass rate. Nobody measured how many achromatic one-visit brightenings the noise, latents and ordinary variables produce per million stars as a function of magnitude and crowding, so "strong unexplained" has no expected background.
- **Look-elsewhere accounting.** Searches covered 18-212 million stars with thresholds like 6 sigma per band, yet no trials-corrected significance is given for any survivor; survivors are instead validated one by one on other instruments, which works for the reproduced cases and leaves the unreproduced ones (the 112, the tier lists) uninterpreted. Explicit trial corrections appear only in referee reports (Gaia20cdd 0.25% -> 2.5% -> "a few percent"; OS-0016 "0.07 expected"). The referee probabilities (93%, >= 97%, 5%, 0.95, 0.65...) are judgements, not computed posteriors, and are quoted to two digits.
- **The mirror populations.** H-0006's rule ("pair every fade query with the rise query") was applied there but not systematically: H-0008's 821 fades and 622 edge events, H-0007's fades, and H-0002's ~2,000 faders were set aside.
- **Calibration of the forecasts.** No sealed prediction from these hunts has resolved yet. The first grading is Gaia DR4 on 2 December 2026; the project's own later analysis already rates three of the six H-0009 stakes at roughly half their sealed probability.
- **Human verification.** No spectrum, no new observation, no external expert reading of a plate or a light curve, and no submission (VSX, TNS, RNAAS) came out of H-0001 to H-0009. Every "needs an astronomer" item is still open.
- **Cost.** Only H-0002 records compute cost ("~$2-8"); H-0008 and H-0009 give wall time or nothing.

### The five highest-value unexploited leads

1. **Measure the NEOWISE lens search's selection function by injection, then turn 118 recoveries into a rate.** The machinery exists (`infra/gcp/neowise_lens.py`, real visit dates, GOST, `lens_fit`), and the per-pixel exposure data are already being read. Injecting point-lens events (tE, u0, blend, W1, crowding) into real single-exposure light curves and rerunning both modes would give the first efficiency map for an all-sky infrared microlensing search, quantify the tE > 100 d sensitivity that the black-hole question needs (currently 11/126 on catalogued events, with a cut known to lose a third of long events), and supply the background expectation that the 112 strong events lack. Without it H-0008/H-0009 remain, in the referee's words, "not yet a survey with a known selection function", and no population statement is defensible.

2. **The 112 strong events, with the exposure-level fix and re-association, graded by Gaia DR4.** 61 are testable in DR4 (47 in the sealed ensemble), 31 are off-target and need re-matching, 316 unclassified multi-visit events sit below the "strong" cut, and the fix for the frame artifact (use every matched detection; re-associate by centroid shift) is specified but not run. DR3 confirmed all three events it could see, each on a star the DR3 classifier had already called MICROLENSING but left out of its catalogue, which suggests the yield is real. This is where a long-tE or dark-lens event would be, and the sealed forecast makes the result interpretable whichever way it falls.

3. **H-0002's unexamined extragalactic by-products.** 144 parallax-free afterglow flags (nuclear infrared flares: candidate TDE dust echoes and AGN flares) and ~2,000 fading AGN-coloured sources (candidate mid-infrared changing-look quasars) were produced in sky1, grew in sky2 (101 new tier-E flags), and were never vetted. The table already exists in BigQuery; the vetting tools (centroid test, CatWISE neighbours, mirror-query rule, VarWISE lookup) were all built in H-0002/H-0006. Whether the list adds anything to published mid-infrared flare samples is unchecked (no literature comparison exists in the repo), so the first step is a novelty cross-match, done against complete machine-readable tables this time. It is a different science case from everything else the project has pursued, and it costs queries, not compute.

4. **Unclassified Gaia alerts and Gaia's alert completeness, using NEOWISE achromaticity.** Three by-products point the same way: five never-classified Gaia alerts coincide with strong achromatic NEOWISE events (the `tns` column of `sky4_strong.csv` lists AT 2023gcb = Gaia23boj, AT 2021cwl = Gaia21atr, AT 2023tvg = Gaia23crp, AT 2023fru and AT 2022eim; the H-0008 README also names Gaia23bnj); the H-0009 referee measured that Gaia alerted on only 5 of 12 bright (>= 1.5 mag, G < 17) and 5 of 47 (>= 1 mag) DR3 lenses peaking 2016-07 to 2017-05; and OS-0017, J163539, J173150 and J175634 each had Gaia transits near peak with no alert. `hunts/H-0005/alerts.csv` (27,076 alerts) crossed with the sky4 light curves would classify alerts that have no spectrum, and the alert-completeness measurement is a concrete, checkable statement about a major survey that DR4 epoch photometry can extend. H-0005 itself examined only 12 of 173 fading "unknown" alerts individually and left two candidates (Gaia20fmb, Gaia20cmg) unrefereed.

5. **OS-0014, the strongest single object, has cheap decisive tests still open.** (a) Gaia DR4 epoch photometry and epoch RVs cover the 2017 event and the suspected spectroscopic binary (RV error 8.5 km/s from 7 transits; `duplicated_source` unresolved), and no prediction was sealed for either despite the referee's request; (b) plate ax488 of 1924 Apr 30 misses only the target, 93.01 yr before 2017, inside the allowed period window, and has never been inspected by someone who knows plate defects; (c) the "650 K excess" is not robust to a 0.05 mag photospheric brightening (C20), which SPHEREx spectrophotometry of the kind already done for OS-0013 and J160708 could settle. The same SPHEREx route, plus one 10-20 um measurement, is the open test for J160708.51-320101.1 (H-0006), which has survived two reviews and still has no case, no ledger and no sealed prediction.

Runners-up, each small and nearly finished: the DX And orbital-period correction (0.440972 d against the catalogued 0.440502 d, two instruments, star in outburst in late October 2026, not reported); the two uncatalogued eclipsing binaries OS-0011 and OS-0012 (VSX submissions not filed); H-0007's five long-period eclipsing-binary candidates with ZTF data already in `hunts/H-0007/work/`; H-0004's 1,089 unfetched candidates plus T20-41 and T20-5021.
