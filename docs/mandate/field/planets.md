> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a survey of one area of astrophysics. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Exoplanets, solar system, disks and the ISM: where practice was shaped by scarce careful labour

Written 2026-11-29 for Oddsky. Scope: exoplanet detection and demographics, atmospheres, protoplanetary and debris disks, star formation and ISM, small bodies.

**How to read the evidence tags**

- `[F]` = I fetched the page (arXiv abstract, ar5iv full text, agency page) in this session and the claim is on it.
- `[S]` = the claim comes from a search-tool summary of the cited paper; I did not open the full text. Treat as "probably right, check before quoting".
- `[Q]` = I ran the query myself today against a public service; the query is given.
- `[J]` = my judgement, not an established result.
- `[M]` = from memory, not checked. Used only for dates of well-known missions.
- COULD NOT VERIFY = I tried or ran out of search budget; see section 7.

The web-search budget for this session ran out before I finished (the tool refused the last two searches). Section 7 lists exactly what that left unchecked. Nothing below is presented as "nothing found" where the truth is "not searched".

---

## 1. MAP: the central open questions and their measurement chains

The questions are quoted from the two decadal surveys. Astro2020 Appendix E (Panel on Exoplanets, Astrobiology and the Solar System) and Appendix F (Panel on the ISM and Star and Planet Formation) `[F]` https://www.nationalacademies.org/read/26141/chapter/15 and https://www.nationalacademies.org/read/26141/chapter/16 ; planetary decadal "Origins, Worlds, and Life" Table 3-1 `[F]` https://www.nationalacademies.org/read/26522/chapter/5 .

| # | Question (source label) | Chain from photons to conclusion |
|---|---|---|
| 1 | "What is the range of planetary system architectures, and is the configuration of the solar system common?" (E-Q1; sub-question E-Q1a on demographics "beyond the reach of current surveys") | Pixels -> aperture or PSF photometry -> detrended light curve -> periodic transit search -> threshold-crossing events -> vetting (human or automated) -> candidate catalogue -> stellar radii from Gaia + spectroscopy -> per-star detection efficiency from injected transits -> reliability from scrambled/inverted data -> occurrence-rate model -> extrapolation to unobserved periods |
| 2 | "Where are the nearby potentially habitable planets?" (E-Q1e) and eta-Earth | Same chain as 1, plus an extrapolation of completeness beyond the periods the survey covered. Bryson et al. 2021 state the two ends of their eta-Earth range come from "extreme assumptions about extrapolating completeness" `[F]` arXiv:2010.14812 |
| 3 | "What are the properties of individual planets, and which processes lead to planetary diversity?" (E-Q2; interiors E-Q2a) | Transit depth -> radius (needs dilution and stellar radius) ; spectra -> radial velocities (template matching or CCF) -> activity modelling (GP) -> semi-amplitude -> mass -> density -> composition model -> population mass-radius relation |
| 4 | "What fundamental planetary parameters and processes determine the complexity of planetary atmospheres?" (E-Q2c) and "Do any nearby planets exhibit biosignatures?" (E-Q4c) | JWST up-the-ramp frames -> ramp fitting, 1/f and background removal -> spectral extraction -> per-channel light-curve fits (limb darkening, systematics) -> transmission/emission spectrum -> detector offsets -> stellar contamination model -> retrieval with chosen chemistry/cloud model -> detection significance by model comparison |
| 5 | "Is planet formation fast or slow?" with "What are the origins and demographics of disk substructures?" (F-Q4, F-Q4a) | ALMA visibilities -> calibration, self-calibration -> imaging (CLEAN) or visibility-domain fitting -> radial profile -> substructure identification -> flux -> dust mass via assumed temperature and opacity -> population statistics versus stellar mass, age, region |
| 6 | "How does the distribution of dust and small bodies in mature systems connect to the..." planets (E-Q1d, title truncated in my fetch) | Far-IR/mm photometry -> photosphere subtraction -> excess significance -> fractional luminosity and radius -> incidence versus spectral type and age |
| 7 | "How do star-forming structures arise from, and interact with, the diffuse interstellar medium?" (F-Q1) and "What regulates the structure and motions within molecular clouds?" (F-Q2) | Stellar photometry/spectra + parallaxes -> per-star extinction -> 3D dust density inversion ; 21 cm and CO cubes -> column densities via optically-thin assumption and X_CO -> cloud catalogues -> masses, virial parameters, star-formation efficiencies |
| 8 | "Is the stellar initial mass function universal?" (F-Q3c) | Out of my scope beyond noting it uses the same extinction and completeness chain as 7; I did not research it |
| 9 | "Accretion in the outer solar system" and "Impacts and dynamics" (OWL Q2, Q4): size and orbit distributions of small-body populations | Survey exposures -> difference imaging -> single-night tracklets (2+ detections) -> multi-night linking -> orbit fit -> MPC designation -> debiasing with a survey simulator -> population model |
| 10 | "Evolution of the protoplanetary disk" (OWL Q1) as recorded in small bodies; activity and volatiles in the main belt | Images of known objects -> search for coma/tail -> activity confirmation at later apparitions -> occurrence rate of active objects -> volatile inventory |

`[J]` Questions 1, 3, 4, 5 and 9 are the ones where the chain has a long human-attention segment in the middle. Questions 2, 6 (partly) and the biosignature half of 4 are limited by photons (section 5).

---

## 2. WHERE THE TIME GOES

### 2.1 Transit demographics (questions 1, 2)

- **Human vetting is the throughput limit, and it destroys the selection function.** For the TESS prime mission, 32,814 threshold-crossing events on 16,489 targets were "manually vetted"; each target was inspected by 3 to 5 vetters drawn from about 40 rotating volunteers, then about 200 per sector went to group sessions of "about 50 TCEs per two hours"; the output was 2,241 TOIs, 565 of which were later shown false by follow-up `[F]` ar5iv full text of Guerrero et al. 2021, arXiv:2103.12538.
- **Practitioners say the result is unusable for demographics.** Kunimoto et al. 2025: current TESS planet catalogues are rendered "unsuitable by the subjectivity of vetting by eye", and finding planets "still requires heavy manual inspection" `[F]` arXiv:2509.10619. The same paper notes the TESS-ExoClass triage tool "is not yet fully automated" and that the Faint Star Search contributed "over 3400 TOIs (45% of all TOIs)" while also not fully automated `[S]`.
- **Kepler solved this once, by removing humans.** DR25 used the Robovetter, which "automatically vets the DR25 Threshold Crossing Events", and measured completeness and reliability by running the pipeline on injected, inverted and scrambled light curves. Result: above 85% completeness and above 98% reliability at P < 100 d, but 76.7% completeness and 50.5% reliability for low-S/N candidates at 200 to 500 d around FGK dwarfs `[F]` arXiv:1710.06758.
- **Lag from last photon to usable statistics.** Kepler prime mission ended 2013 `[M]`; the automated catalogue appeared October 2017 `[F]` arXiv:1710.06758; the eta-Earth analysis that uses its completeness and reliability products appeared October 2020 `[F]` arXiv:2010.14812. K2 ended 2018 `[M]`; "the first full K2 transiting exoplanet sample" built with an automated procedure appeared September 2021, with maximum completeness 61% `[F]` arXiv:2109.02675. TESS launched 2018 `[M]`; in September 2025 its catalogues were still described as unsuitable for demographics `[F]` arXiv:2509.10619.
- **Completeness simulations are redone by each team.** This is the transit analogue of "artificial star tests". Every TESS occurrence paper I found ran its own injections: 1000 injections into each of 7154 QLP and 1927 SPOC light curves (arXiv:2403.03261); 565,808 injections with the vetting step skipped and its false-negative rate "assumed negligible" (arXiv:2609.37517); about 72 million injections (arXiv:2509.08773) `[S]` for all three. The one shared product I found is TIaRA's gridded sensitivity maps for P > 25 d on GitHub (Rodel et al. 2024, MNRAS 529, 715) `[S]`. I found no public per-star TESS detection-efficiency product equivalent to Kepler DR25's; that is a negative from two searches, not a proof of absence.
- **The backlog.** NASA Exoplanet Archive TOI table today: 8,175 TOIs, of which 4,828 are still "PC" (planet candidate), 822 confirmed, 609 known planets, 1,322 false positives, 98 false alarms, 494 ambiguous `[Q]` `select tfopwg_disp, count(*) from toi group by tfopwg_disp` at https://exoplanetarchive.ipac.caltech.edu/TAP/sync . The archive's counts page gives 1,977 Kepler and 975 K2 candidates "yet to be confirmed" `[F]` https://exoplanetarchive.ipac.caltech.edu/docs/counts_detail.html .
- **Limited by:** human attention (vetting), convention (private injections), and for eta-Earth, photons (section 5). Compute is not the limit: the injection campaigns above run on university clusters.

### 2.2 Masses and the mass-radius relation (question 3)

- **Limited by telescope time and by a publication convention.** Masses are published when the RV signal clears a significance threshold. Teske et al. 2021 (Magellan-TESS Survey) describe this as publication bias and note that no published mass-radius relation accounts for the time-varying selection function `[S]` arXiv:2011.11560; the abstract confirms the survey was designed around "a quantitative selection function" to counter it `[F]`. Simulations of APF follow-up found "the significance cut does indeed produce most of the bias in the M-R relation" `[S]` arXiv:1810.06569. Weiss & Marcy 2014 already called the cut "especially pernicious for small planets" `[S]` arXiv:1312.0936.
- **Public data that nobody has turned into masses.** The ESO archive holds 356,128 reduced HARPS spectra of 9,708 target names and 28,023 ESPRESSO spectra of 1,836 target names `[Q]` (query in section 6). I cross-matched those against the TOI table at 20 arcsec: **162 TOIs still dispositioned "PC" have 10 or more public HARPS+ESPRESSO spectra, 103 have 20 or more, and 54 of those with 20 or more have catalogue radius below 4 Earth radii (45 host stars)** `[Q]`. Caveats, all mine: "PC" is the TFOP working-group label and lags the literature, so some of these have published masses; some spectra predate TESS and were taken for other reasons; the match is positional and ignores proper motion; ESO's ObsCore lists only pipeline-processed products. The number is an upper bound on the file drawer, not a measurement of it.
- **Homogeneous re-analysis changes answers.** Osborne et al. 2025 refitted public HARPS RVs for 85 small planets with 12 model variants and found the eccentricity treatment "can significantly impact the RV amplitude" `[S]` arXiv:2411.12723. The TESS-Keck Survey released 9,204 RVs and mass constraints for 126 planets and candidates, 58 at 5 sigma or better `[F]` arXiv:2405.14786.
- **Radii are not settled either.** A 2025 study finds blended light makes TESS radii too small by a weighted median of about 6%, skewing densities by about 20% `[S]` arXiv:2506.19985.

### 2.3 Atmospheres (question 4)

- **Limited by human reduction choices at the 50 to 100 ppm level, and by photons for small planets.** Six independent reductions of the same WASP-39b NIRSpec PRISM data give retrieved properties differing "often exceeding one order of magnitude", "comparable to those caused by modelling assumptions" `[F]` arXiv:2602.06722. For KELT-7b, three pipelines gave offsets of the same order as the features retrievals fit `[S]` arXiv:2509.12479. For WASP-39b, moving one step (group-level background subtraction) ahead of another (linearity correction) shifted the PRISM baseline `[S]` arXiv:2405.06737.
- **The headline case.** K2-18b: the original analysis used "a single data reduction and retrieval framework"; a reanalysis with 60 data treatments and over 250 retrievals confirms CH4 at about 4 sigma and finds "no statistically significant or reliable evidence" for CO2 or DMS `[F]` arXiv:2501.18477. A joint three-pipeline analysis estimates about 25 more MIRI transits for a 3 sigma test `[S]` arXiv:2505.13407. A September 2026 uniform MIRI-LRS survey of 10 planets reports the opposite leaning, "hints of complex molecules" in three temperate sub-Neptunes `[F]` arXiv:2609.05264. The disagreement is live.
- **Uncertainties are underestimated even within one pipeline.** The COMPASS uniform re-analysis of seven G395H spectra finds real error bars about 5% (NRS1) and 12% (NRS2) larger than predicted `[S]` arXiv:2511.18196.
- **Access is by committee.** JWST Cycle 4: 2,377 proposals requesting 75,138 hours for 8,500 available, about 9:1 `[S]` https://www.stsci.edu/contents/newsletters/2025-volume-42-issue-01/jwst-cycle-4-tac-results . About one third of JWST data papers are already by non-proposing teams `[F]` arXiv:2512.18101.

### 2.4 Disks (questions 5, 6)

- **Limited by angular resolution and by who gets targeted.** In the Bae et al. PPVII compilation, of 256 disks observed at low effective resolution (disk diameter / beam <= 3), substructure was detected in 2% `[S]` arXiv:2210.13314. A 2026 study of 26 previously unresolved extended disks plus literature data for 730 disks finds substructure in about 91% of extended disks `[S]` arXiv:2602.12906; compact-disk surveys report 44% and 55% `[S]` arXiv:2610.20393. The dust-evolution review says the most extended disks are the brightest "and therefore the most often selected for high-resolution observations" `[S]` arXiv:2310.09077.
- **Masses rest on two fixed numbers.** The standard conversion assumes optically thin emission, opacity 2.3 cm2/g at 230 GHz and often 20 K; radiative-transfer work finds this can underestimate mass "by a factor of a few to several hundreds" depending on optical depth `[S]` A&A 668, A175 (Liu et al. 2022). Manara et al. 2018 found dust masses 3 to 5 times too small to build observed planet cores `[S]` (reported by later papers; I did not open the original).
- **Debris-disk incidence is a function of survey depth.** The Herschel DEBRIS M-dwarf detection rate (2.1%) is lower than for FGK stars, but the M-dwarf survey was "about ten times shallower" and the K-star rate at equal depth would be "statistically consistent" `[S]` arXiv:2106.13847.
- **Access.** ALMA Cycle 12: 1,640 proposals, 12-m oversubscription 7.0 `[S]` https://almascience.eso.org/news/cycle-12-proposal-submission-statistics . About 40% of 2024 ALMA papers used archival data, up from 21% in 2018 `[S]` arXiv:2601.16687 and https://almascience.eso.org/news/alma-publication-statistics .
- **Limited by:** instruments (resolution, sensitivity), theory (opacities, CO chemistry), and targeting incentives. Labour matters less here than in 2.1 to 2.3; the homogeneous archival re-reductions that exist are sized by person-effort (33 disks in arXiv:2503.05872; 36 Herbig disks in arXiv:2112.03297) `[S]`.

### 2.5 ISM (question 7)

- **Default products are known to be biased and are still the default.** The SFD map contains extragalactic large-scale-structure imprints `[S]` (Chiang 2023, ApJ 958, 118). The DESI stellar reddening map differs from SFD "by up to 80 mmag in E(B-V)" `[S]` arXiv:2409.05140. A November 2026 comparison of six reddening maps says none "are a priori known to be the 'true' reddening map", with median absolute deviations near 11 mmag `[S]` arXiv:2611.14640.
- **The extinction curve is not constant.** Zhang & Green 2025 mapped R(V) for 130 million stars and found systematic variation with density, including steepening at intermediate density that was not expected `[S]` Science 387, 1209, doi:10.1126/science.ado9787.
- **X_CO.** Bolatto et al. 2013 recommend 2e20 cm-2 (K km/s)-1 with +/-0.1 dex in the inner Milky Way disk and +/-0.3 dex for other normal galaxies, and say "considerable variation can exist on small scales" `[S]` arXiv:1301.3498.
- **Limited by:** theory and calibration more than labour `[J]`. The large recent advances (Edenhofer et al. 2024, arXiv:2308.01295; Zhang & Green) were made by small teams with good inference methods and Gaia data, which is evidence that labour was not the binding constraint.

### 2.6 Small bodies (questions 9, 10)

- **Linking rules discard short arcs by design.** Rubin's pipeline requires tracklets on three nights within about 14 to 15 nights `[S]` https://dp1.lsst.io/processing/moving/ss_linking.html . Unlinked tracklets go to the MPC Isolated Tracklet File: 3.1 million unique names as of March 2023, mostly Pan-STARRS and Catalina `[S]` (Weryk, Veres & Wainscoat, Planetary Defense Conference 2023 abstract; conference material, not a refereed paper).
- **Candidates are lost for want of follow-up.** Of more than 17,000 NEOCP candidates in 2013 to 2016, about 11% were never confirmed; 926 +/- 50 of those were probably real near-Earth asteroids, 18% of NEA discoveries in the period `[F]` arXiv:1805.02804.
- **Archives yield objects whenever someone looks.** Holman et al. 2018 linked about 41,000 new orbits from the ITF `[S]` arXiv:1805.02638; a 2024 method reports "tens of thousands of new objects" from the ITF `[F]` arXiv:2401.01202; the Asteroid Institute reported 27,500 candidates from NOIRLab Source Catalog DR2 `[S]` (press release, https://b612foundation.org/asteroid-institute-and-google-cloud-identify-27500-new-asteroids/ ); 61% of asteroid trails found in 37,000 HST archival images matched no known object `[S]` arXiv:2202.00246; JWST exoplanet time series of TRAPPIST-1 contained 138 unknown decametre asteroids `[S]` arXiv:2502.01744.
- **Activity detection is done by eye.** The Active Asteroids project had about 8,300 volunteers examine about 430,000 DECam thumbnails, at least 15 volunteers per image, with the science team re-inspecting the high scorers; yield 16 new active objects `[S]` arXiv:2403.09768. A targeted main-belt-comet search "chose manual review over a fully automated process" `[S]` arXiv:2211.01435.
- **Limited by:** human attention and follow-up telescope time. This subfield has moved fastest toward automation (HelioLinC, THOR, ADAM precovery), so the remaining gap is smaller than it looks.

### 2.7 Cross-cutting

- 12% of HST GO/GTO/SNAP/DD programmes through Cycle 29 have produced no science publication; half of programmes publish within 1.5 yr and 80% within 3.8 yr; HST archival papers now outnumber original-team papers by more than 3 to 1; only about 10% of MAST papers use more than one mission `[F]` arXiv:2512.18101. The last number is the closest thing I found to a measurement of "heterogeneous data is avoided".

---

## 3. CONVENTIONS THAT LOOK LIKE SCARCITY

Each entry: what is done / why / evidence it is standard / scientific cost.

**C1. A planet mass is published only when the RV detection is significant.**
Why: a non-detection is not a paper; each target costs tens of spectra. Standard: named as publication bias by Teske et al. `[S]` arXiv:2011.11560, Burt et al. 2018 `[S]` arXiv:1810.06569, Weiss & Marcy 2014 `[S]` arXiv:1312.0936. Cost: the small-planet mass-radius relation is biased high at fixed radius; composition inferences (rocky fraction, water worlds) inherit it.

**C2. One team, one reduction, one spectrum per JWST dataset; inter-detector offsets fitted as free parameters.**
Why: a careful reduction takes weeks of expert time. Standard: K2-18b's original claim used "a single data reduction and retrieval framework" `[F]` arXiv:2501.18477; multi-pipeline checks exist but as optional robustness sections `[S]` arXiv:2510.11479. Cost: reduction variance comparable to model variance `[F]` arXiv:2602.06722, and it is not in the error bars.

**C3. Candidates are vetted by eye; the catalogue has no measured completeness or reliability.**
Why: human vetters were available and automated vetters took years to build. Standard: `[F]` arXiv:2103.12538 (32,814 TCEs by eye). Cost: `[F]` arXiv:2509.10619, the catalogues are unsuitable for demographics; TESS occurrence rates exist only for subsamples re-searched from scratch.

**C4. Injection-recovery is rebuilt privately for each paper and the per-star results are not released.**
Why: the injections are tied to one team's detrending and search code. Standard: section 2.1, three independent campaigns `[S]`. Cost: results are not comparable across papers; one paper skipped vetting completeness entirely `[S]` arXiv:2609.37517.

**C5. Signals with fewer than three transits are dropped, or carried with placeholder periods.**
Why: a period needs three events; aliases need follow-up. Standard: "standard search procedures require three or more transits" `[S]` arXiv:1901.01974; TOIs with one or two transits carry P = 0 or P = the gap `[F]` arXiv:2611.03019. Cost: of 28 duo-transit TOIs that a catalogue-period cut places in the conservative habitable zone, about two are expected to be there `[F]` arXiv:2611.03019 (single-author preprint, unrefereed).

**C6. Analyses restrict to the homogeneous, best-characterised subsample.**
Why: reconciling stellar parameters and cadences across sources is tedious. Standard: the radius-valley analysis of Ho & Van Eylen cut 1,272 planets to 431 by requiring short-cadence data `[S]` arXiv:2301.04062; RV multiplicity work removes "non-survey-mode detections" `[S]` arXiv:2603.01534. Cost: two thirds of the sample unused; conclusions about valley depth and slope rest on a few hundred planets. `[J]` Here the cut is partly justified: the removed data are worse, not merely different.

**C7. High-resolution disk imaging goes to bright, large disks; dust masses use a fixed temperature and opacity.**
Why: time allocation rewards guaranteed structure; radiative transfer per disk is expensive. Standard: `[S]` arXiv:2310.09077, arXiv:2210.13314, A&A 668, A175. Cost: substructure demographics for compact disks, which are most disks, are close to unknown; the mass budget problem may be partly an artefact.

**C8. Disk incidence is quoted as a detection fraction across observations of unequal depth.**
Why: survival analysis and per-target sensitivity maps take effort. Standard and cost: `[S]` arXiv:2106.13847, the M-dwarf debris "deficit" is consistent with being a depth effect. Counter-example: survival analysis is used for Chamaeleon II `[S]`, so this convention is weakening.

**C9. One default reddening map and R_V = 3.1.**
Why: SFD is a single file everyone has. Standard: `[S]` arXiv:2409.05140 treats SFD as the baseline to beat. Cost: spatially correlated, redshift-dependent over-correction `[S]` (Chiang 2023); Cepheid distances shift when R(V) maps are used `[S]` arXiv:2512.11758.

**C10. A single CO-to-H2 factor.**
Why: no independent mass tracer per cloud was available. Standard: `[S]` arXiv:1301.3498. Cost: cloud masses, virial parameters and star-formation efficiencies carry an unpropagated factor-of-two systematic.

**C11. Moving-object detections that do not link within about two weeks are parked.**
Why: combinatorics, and false-linkage risk. Standard: `[S]` Rubin DP1 documentation; ITF size. Cost: distant and slow objects, and anything seen once per lunation, are under-represented; 18% of NEAs in 2013 to 2016 were seen and lost `[F]` arXiv:1805.02804.

**C12. Cometary activity is found by people looking at thumbnails, without a measured detection efficiency.**
Why: activity is morphologically varied and faint. Standard: `[S]` arXiv:2403.09768, arXiv:2211.01435. Cost: no occurrence rate with a completeness correction at DECam depth; the best limits with measured efficiency date from PTF (66% efficiency, at most 33 active per million main-belt asteroids) `[S]` arXiv:1305.7176.

**C13. Selection functions are not published with candidate lists.**
Standard: the November 2026 DECam linking paper states it has "no validated selection function" `[F]` arXiv:2611.14330; Magellan-TESS notes the general absence for RV follow-up `[S]`. Cost: candidate lists cannot become population statements.

---

## 4. INVERSIONS

Ranked by (value if it works) x (chance not already done) x (feasibility in weeks). Scores 1 to 5 are my judgement. "Search" lines give the queries I ran for prior art; all were single queries unless stated, so prior-art coverage is thin.

### Rank 1. I1 (inverts C1): every public RV of every transit candidate, masses or limits for all

- **Data:** ESO Science Archive TAP, https://archive.eso.org/tap_obs (HARPS, ESPRESSO reduced spectra and CCFs, public after proprietary period); HARPS-RVBank (252,615 RVs of 5,239 stars, https://www2.mpia-hd.mpg.de/homes/trifonov/HARPS_RVBank.html `[S]` arXiv:2001.05942); TKS release of 9,204 RVs `[F]` arXiv:2405.14786; TOI table at the NASA Exoplanet Archive. Keck/KOA and NEID archives are likely usable but I did not verify access.
- **Measurement:** for each TOI/K2/Kepler candidate with N >= 10 public RVs, fit the semi-amplitude at the transit ephemeris with a fixed, preregistered activity model; report the posterior including those consistent with zero. Then fit the mass-radius relation with and without the significance cut.
- **Control that could embarrass it:** (a) blind recovery of published masses from the same spectra; (b) the same fit at scrambled ephemerides must return zero; (c) sealed predictions of masses for planets whose mass papers have not yet appeared.
- **What would matter:** a shift in mean density at 1 to 2 Earth radii once limits are included; or a demonstration that the bias is small. Either is citable.
- **Residual bias it cannot fix:** which targets got observed, and when observers stopped. State it.
- **Compute:** laptop to <$100 if using archive CCF RVs; <$1000 if re-extracting RVs from spectra.
- **Prior art:** Osborne et al. 2025 (85 published planets, arXiv:2411.12723); TKS uniform analysis; scattered single-target archive limits (arXiv:2501.14355, arXiv:2209.09597). Search: "public HARPS ESPRESSO archival spectra of TESS TOIs unpublished radial velocities mass upper limits ... unbiased sample archive" (extended mode). The tool's own summary: no systematic census found.
- **Scores:** value 4, novelty 4, feasibility 4.

### Rank 2. I2 (inverts C2): a reduction ensemble for every public JWST transit spectrum

- **Data:** MAST JWST uncalibrated time-series products for NIRSpec BOTS, NIRISS SOSS, NIRCam grism and MIRI LRS (https://mast.stsci.edu); open pipelines Eureka!, exoTEDRF, ExoTiC-JEDI, Tiberius (names from `[S]` arXiv:2510.11479, arXiv:2511.18196).
- **Measurement:** run each dataset through at least three pipelines and a preregistered grid of the choices known to matter (background step order, 1/f treatment, saturation handling, limb darkening). Publish the per-wavelength between-reduction covariance and re-run the published retrieval with that covariance added.
- **Control:** inject a known spectrum at pixel level into out-of-transit integrations; run the ensemble on a split of real data with no transit and require a flat result; fix the grid before looking at any spectrum.
- **What would matter:** a table of published molecular detections with significance before and after reduction variance; a measured noise floor per mode.
- **Compute:** <$1000 cloud (my estimate; tens of GB per visit, a few hundred visits). Storage dominates.
- **Prior art:** one planet at a time (60 treatments for K2-18b, arXiv:2501.18477; six reductions for WASP-39b, arXiv:2602.06722); one pipeline across seven planets (COMPASS, arXiv:2511.18196); 10 MIRI planets with one method (arXiv:2609.05264). Search: "uniform homogeneous reanalysis of all public JWST transmission spectra population study single pipeline many planets". Nothing found crossing many planets with many pipelines.
- **Scores:** value 5, novelty 3, feasibility 3. The pipelines need expert configuration per mode; this is the main risk.

### Rank 3. I12 (inverts C12): active-object occurrence with a measured detection efficiency

- **Data:** DECam public images via NOIRLab Astro Data Archive (https://astroarchive.noirlab.edu) and NOIRLab Source Catalog DR2 at Astro Data Lab; ZTF public data releases at IRSA; ephemerides of known objects from JPL Horizons or IMCCE SkyBoT.
- **Measurement:** cut out every archival detection of every known main-belt asteroid; search for extended emission with a fixed algorithm; inject synthetic comae and tails of known surface brightness into the same cutouts to measure efficiency as a function of activity level, seeing and trailing; report active fraction versus orbit with completeness.
- **Control:** the 430,000 volunteer-classified thumbnails and their 16 confirmed objects are a labelled test set (arXiv:2403.09768); field stars at matched magnitude give the false-positive rate; seal the candidate list before checking against known active objects.
- **What would matter:** a main-belt-comet occurrence rate at DECam depth with a real efficiency curve, compared with the PTF limit.
- **Compute:** <$1000 cloud.
- **Prior art:** Waszczak et al. 2013 (PTF, efficiency measured, arXiv:1305.7176); Sonnett et al. 2011 (injected tails, arXiv:1108.3095); Tails for ZTF comets (arXiv:2102.13352); Active Asteroids. Search: "automated detection cometary activity main-belt comets occurrence rate completeness injected synthetic tails ZTF ATLAS DECam deep learning survey efficiency". Nothing found for DECam or ATLAS with injected-activity completeness. Rubin will overtake this within a few years `[J]`.
- **Scores:** value 3, novelty 4, feasibility 4.

### Rank 4. I3/I4 (invert C3, C4): a shared TESS selection function

- **Data:** TESS-SPOC and QLP light curves at MAST; LEO-Vetter is public `[F]` arXiv:2509.10619.
- **Measurement:** per-star detection efficiency on a period-radius grid for every star with a public light curve, with vetting included, released as a table others can reuse.
- **Control:** reproduce Kepler-field occurrence rates where TESS overlaps; recover known TOIs at the predicted rate (COUNTESS recovered 115 of 159, `[F]` arXiv:2606.13789).
- **Compute:** <$1000 to more; tens of millions of injections are routine (arXiv:2509.08773).
- **Prior art:** LEO-Vetter, TIaRA, COUNTESS, the Faint Star Search. Search: "TESS per-star detection efficiency public catalog all-sky completeness injection recovery product released". No per-star product found, but the group that built LEO-Vetter is plainly heading there.
- **Scores:** value 5, novelty 2, feasibility 2.

### Rank 5. I7 (inverts C7): substructure occurrence corrected for resolution, including compact disks

- **Data:** ALMA Science Archive calibrated visibilities (https://almascience.eso.org/aq/).
- **Measurement:** visibility-domain radial-profile fits for every archival Class II disk; inject rings and gaps into the visibilities to get detectability versus disk size/beam; report occurrence corrected for that.
- **Control:** DSHARP and other high-resolution disks degraded to survey resolution must return their known structure at the predicted rate.
- **Compute:** more than $1000 if re-calibrating; <$1000 if archive-calibrated measurement sets suffice (not verified).
- **Prior art:** arXiv:2602.12906 (730 disks from literature), arXiv:2001.02666 (homogeneous re-reduction of three regions), arXiv:2610.20393. Search: "homogeneous re-reduction ALMA archive all protoplanetary disks uniform catalog visibilities fitting hundreds of disks". This is being done piecemeal by specialists.
- **Scores:** value 4, novelty 2, feasibility 2.

### Rank 6. I9 (inverts C9): a sealed-prediction referee for reddening maps

- **Data:** SFD, CSFD (https://lambda.gsfc.nasa.gov/product/foreground/fg_csfd_reddening_map_info.html), Bayestar19, Edenhofer et al. 2024, the DESI stellar map; held-out stars from a spectroscopic release not used by any of them.
- **Measurement:** each map's predicted colour excess per held-out star, scored against spectroscopically predicted intrinsic colours; map where each fails beyond its stated uncertainty.
- **Control:** the held-out set must be chosen and sealed before scoring; a null using stars at |b| > 60 with negligible dust.
- **Compute:** laptop.
- **Prior art:** arXiv:2409.05140, arXiv:2611.14640 (six maps, galaxy-density test), arXiv:2212.04514. Largely done, though not with 3D maps in the comparisons I saw.
- **Scores:** value 3, novelty 2, feasibility 5.

### Rank 7. I11/I13 (invert C11, C13): a selection function for archival multi-year linking

- **Data:** NOIRLab Source Catalog DR2; MPC ITF (https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz, URL from `[S]` arXiv:1805.02638).
- **Measurement:** inject synthetic objects from a population model into the detection catalogue, run a public linker, publish efficiency versus magnitude, rate and orbit.
- **Control:** held-out known objects, as in arXiv:2611.14330 (which recovered 36.2% of 931 secure known objects with both linkers combined `[F]`).
- **Prior art:** dense. HelioLinC, THOR, arXiv:2401.01202, arXiv:2611.14330. The new part is only the selection function.
- **Scores:** value 3, novelty 2, feasibility 3.

### Rank 8. I5 (inverts C5): periods for few-transit candidates

Already done this month: arXiv:2611.03019 `[F]`. Useful only as an independent replication with sealed predictions against future sectors. Scores: value 3, novelty 1, feasibility 5.

### Rank 9. I10 (inverts C10): per-cloud X_CO from 3D dust

Data exist (Edenhofer 3D dust, arXiv:2308.01295; CO and HI surveys). I could not run the prior-art search (budget exhausted). COULD NOT VERIFY novelty. Not ranked on evidence.

### I6, I8

`[J]` For C6 (homogeneous-subsample cuts) and C8 (unequal-depth incidence) the inversion is a hierarchical model with per-object noise and per-target sensitivity. It is method work that specialists already know how to do, and I found no reason to think an outside group would do it better.

---

## 5. WHERE AI WOULD NOT HELP

- **Eta-Earth.** Bryson et al.: uncertainties stem from the small number of detected small habitable-zone planets, and the range is set by how completeness is extrapolated beyond the periods DR25 covers `[F]` arXiv:2010.14812. DR25 reliability at 200 to 500 d for low-S/N FGK candidates is 50.5% `[F]` arXiv:1710.06758. Kepler has no more photons. Reanalysis has been tried many times, giving values from about 2% to above 70% `[S]` (SAG13 closeout report). More labour reshuffles assumptions.
- **Biosignatures on temperate small planets.** About 25 more MIRI transits of K2-18b for a 3 sigma test `[S]` arXiv:2505.13407. That is telescope time.
- **Rocky planets around M dwarfs.** Stellar contamination in TRAPPIST-1 transits exceeds predicted atmospheric signals, and the authors say they are "unable to confidently model" it; "further stellar model fidelity is critically required" `[S]` arXiv:2512.07695, arXiv:2409.19333. This is a stellar-atmosphere theory limit. I2 would not fix it.
- **Disk masses.** Opacity and optical depth are physics unknowns; factor of a few to hundreds `[S]`. Needs longer wavelengths and resolved multi-band data.
- **Compact-disk substructure.** Below the beam there is nothing to analyse. Visibility fitting gains a factor of a few in resolution at best `[J]`.
- **X_CO and CO-dark gas.** Needs an independent tracer; analysis of existing CO cubes cannot supply it.
- **NEO follow-up.** 11% of NEOCP candidates lost because nobody pointed a telescope in time `[F]` arXiv:1805.02804. Archive mining recovers some after the fact; it does not replace timely astrometry.
- **Confirming candidates.** 4,828 unconfirmed TOIs is partly an RV-time and imaging-time backlog. I1 shows some data exist, but for most candidates there are none.
- **Small-body composition.** Needs spectra. Not researched further.
- `[J]` **Where the field has already automated.** Kepler DR25, HelioLinC/THOR, 3D dust mapping. The "humans by hand" picture from the one astronomer is accurate for TOI vetting, JWST reductions, activity searches and RV publication practice. It is out of date for Kepler statistics and asteroid linking, and mostly wrong for dust mapping.

---

## 6. THE TOP THREE

### A. The RV file drawer (I1)

Masses of small planets are published when significant, and the field has said for a decade that this biases the mass-radius relation. Nobody has counted what sits unpublished. Today's cross-match gives 162 unconfirmed TOIs with 10 or more public HARPS or ESPRESSO spectra, 54 of them small with 20 or more (an upper bound; some are published under other names). Fit a semi-amplitude at the known ephemeris for every one, with a preregistered activity model, and publish all posteriors including nulls. The embarrassing control is blind recovery of published masses from the same spectra, plus sealed predictions for masses not yet published. The result specialists would care about is the mass-radius relation with and without the significance cut. Weakness: target selection and stopping rules remain uncontrolled.

Start: `SELECT instrument_name, target_name, AVG(s_ra), AVG(s_dec), COUNT(*) FROM ivoa.ObsCore WHERE instrument_name IN ('HARPS','ESPRESSO') AND dataproduct_type='spectrum' GROUP BY instrument_name, target_name` at https://archive.eso.org/tap_obs/sync (ran today, 11,544 rows), joined to `select toi,tid,ra,dec,tfopwg_disp,pl_rade from toi` at https://exoplanetarchive.ipac.caltech.edu/TAP/sync .

### B. The JWST reduction ensemble (I2)

Six reductions of one WASP-39b dataset give retrieved abundances differing by more than a factor of ten; the K2-18b DMS claim did not survive 60 data treatments. Each such test was one planet and a large team. Run every public transit time series through three or more open pipelines over a preregistered grid of the known sensitive choices, and publish the between-reduction covariance per wavelength as a reusable systematic term. Controls: pixel-level injection of a known spectrum into out-of-transit integrations, a no-transit null, and the grid frozen before any spectrum is seen. The output specialists want is a table of published detections with significance before and after. Risks: pipeline configuration per instrument mode needs real expertise, and an ensemble of wrong reductions is not a right one. It does nothing for stellar contamination.

Start: MAST query for JWST observations with exposure type NRS_BRIGHTOBJ and public release date in the past, product type UNCAL (syntax not verified; see section 7).

### C. Active-object occurrence with injected comae (I12)

Main-belt comets constrain where ice survived in the asteroid belt. The largest search to date had 8,300 volunteers look at 430,000 DECam thumbnails and found 16 active objects, with no detection-efficiency curve, so no occurrence rate follows. The last rate with measured efficiency is from PTF in 2013. Cut out every archival DECam and ZTF detection of every known main-belt asteroid, run a fixed extendedness search, and inject synthetic comae into the same cutouts to measure efficiency against activity level. Controls: the volunteer-labelled set as ground truth, matched field stars for false positives, and a sealed candidate list checked afterwards against known active objects. Weakness: Rubin will do this better within a few years, so the value is a pre-Rubin baseline and a method. My prior-art search here was a single query.

Start: the Active Asteroids labelled set from arXiv:2403.09768 (data location not verified), then NOIRLab Source Catalog DR2 detections at Astro Data Lab matched to known-object ephemerides.

---

## 7. WHAT I COULD NOT VERIFY

**Search budget.** The session's web-search allowance ran out. Two searches were refused: (1) prior art for per-cloud X_CO from 3D dust maps; (2) the current size of the MPC Isolated Tracklet File and Rubin's effect on it. Both are open, not negative.

**Claims resting on search summaries (`[S]`).** I did not open the full text for: Kunimoto LEO-Vetter details beyond the abstract; the three TESS injection campaigns; TIaRA; Teske, Burt, Weiss & Marcy on publication bias (Teske abstract fetched, the specific "no published relation accounts for selection" statement not seen by me); Osborne 2025; arXiv:2506.19985; KELT-7b; Sarkar et al.; arXiv:2505.13407; COMPASS; JWST Cycle 4 and ALMA Cycle 12 statistics pages; every disk number in 2.4; every ISM number in 2.5; Rubin linking rules; ITF size; Holman 2018; THOR 27,500 (press release only, no paper seen); Hubble Asteroid Hunter; Burdanov 2025 (preprint says 139, Nature says 138); Active Asteroids numbers; Waszczak 2013; Sonnett 2011; Herman, Zhu & Wu on the three-transit rule; the SAG13 eta-Earth range; TRAPPIST-1 contamination quotes.

**Specific items.**
- Manara et al. 2018 mass-budget result: reported by later papers, original not opened.
- Bae et al. PPVII "2% of 256 disks": from a search summary; the abstract I fetched has no numbers.
- Whether SPOC publishes any pixel-level injection product for TESS: not established either way.
- Kepler DR25 pixel-level injection paper (Christiansen et al.): I believe it exists but did not fetch it, so it is not cited.
- Mission dates marked `[M]`.
- The exoplanet share of JWST Cycle 4 proposals: the statistics PDF was unreadable to the search tool.
- TESS and Kepler archival-paper fractions: the MAST impact paper gives them only in figures.
- Two November 2026 preprints I rely on as prior art (arXiv:2611.03019, arXiv:2611.14330) are single-author and unrefereed. I read abstracts only.
- My TOI x ESO cross-match: 20 arcsec positional match, no proper-motion correction, no check of which "PC" TOIs already have published masses, ESO ObsCore only. Script and downloads were scratch files in /tmp and are not part of the repository.
- MAST query syntax and the location of the Active Asteroids labelled data in section 6: not tested.
- Keck/KOA, NEID and HARPS-N archive access for I1: not checked.
- Compute cost estimates throughout section 4: my estimates, no benchmark run.
- I did not research the IMF question (F-Q3c), HI surveys specifically, or small-body composition; the task scope mentioned HI/CO surveys and I covered only X_CO.
- Astro2020 sub-question titles E-Q1c, E-Q1d, E-Q2d were truncated by the fetch tool.
