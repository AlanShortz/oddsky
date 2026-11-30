> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a hostile review of the survey beside it. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Critique of machinery.md, sections 4 and 6

Review date: 2026-11-29. Reviewer stance: skeptical specialist. Scope: I1 to I3 (the top three) and I4 to I8 (the next five).

## How this review was sourced, and its main limitation

**No keyword search ran.** The shared web-search budget was already exhausted when this review started. I issued eight queries and all eight were refused before execution. For the record, they were:

1. Faerber / López-Corredoira chi-squared analysis of cosmological parameter measurements over time (I4)
2. Periodic quasar candidates CRTS / PTF re-tested with extended baselines, ZTF, red noise (I5)
3. ALMA archive systematic reanalysis, automated mining, A3COSMOS / ALMACAL / ECOGAL / ARI-L, unpublished projects (I2)
4. SIMBAD cross-identification error rate, Gaia cross-match of historical catalogues, HD identifications (I3)
5. Multiverse analysis / specification curve / many analysts in astrophysics, Gaia RUWE and zero-point choices (I1)
6. Gaia two-parameter sources, proper motions from Pan-STARRS, GPS1+ (I7)
7. Public release of artificial-star tests, PHAT / PHATTER HLSP, Balrog DES Y3 injections (I8)
8. GaiaUnlimited applied to external catalogues, completeness relative to Gaia (I6)

What I did instead: recalled the prior art a specialist would name, then fetched each arXiv abstract page by id to confirm it exists and says what I remember. I did not use arXiv or ADS site search. Labels below:

- **[FETCHED]**: I opened the arXiv or agency page in this session and the claim is in it.
- **[MEMORY]**: I believe it, did not or could not fetch it. Treat as a lead to check, not as a citation.

Consequence: every "nobody has done X" below means "I know of no one and could not search". The ALREADY DONE verdicts rest on fetched papers and are solid. The WORTH A PILOT verdicts carry a real risk that a search would turn up prior art. Rerun the eight queries above before committing a week to any of them.

## Factual errors and unsupported citations in machinery.md

1. **arXiv:2010.01138 is not a blinding paper (I4).** It is "DES Year 1 Results: Cosmological Constraints from Cluster Abundances, Weak Lensing, and Galaxy Correlations" (To et al.) [FETCHED]. The DES blinding reference is Muir et al., "Blinding multi-probe cosmological experiments", arXiv:1911.05929 [FETCHED]. arXiv:2404.07282 is correct: Andrade et al., DESI catalogue-level blinding validation [FETCHED]. arXiv:2304.00701 (HSC Y3) not re-checked.
2. **arXiv:2403.05620 does not look like a source for "about 10% classified, 73% in one targeted programme" (Q6 chain).** It is "Hawai'i Supernova Flows", a near-infrared peculiar-velocity survey: 1,217 transients, 668 spectroscopically confirmed SNe Ia [FETCHED]. Neither figure is in the abstract. Either the id is wrong or the numbers come from the introduction of an unrelated paper. Unsupported as cited.
3. **arXiv:1207.6042 is the Gaia spectrophotometric standard stars survey (Pancino et al.) [FETCHED]**, not a paper about a misidentified white dwarf. The anecdote may sit in its body (the paper discusses rejected candidates), but the abstract does not support it and I could not verify it. Since this is one of only two pieces of evidence offered for C10 and I3, the evidential base for "cross-identification errors propagate" is thinner than the file suggests.
4. **arXiv:1708.02617: "real tests at only 6 positions" is not in the abstract** (PHAT XIX, ancient SFH of the M31 disk) [FETCHED]. May be in the body. Unverified.
5. **The I6 control is a category error.** "Recover Kepler DR25 and APOGEE functions that are already published" cannot work for Kepler. DR25 completeness (arXiv:1710.06758) is transit-detection efficiency as a function of period, radius and noise. It is not a source-catalogue completeness in magnitude and crowding, and Gaia cannot be used as truth for it. For APOGEE, the selection function is design-based (targeting by field, colour, H-magnitude cohort); Cantat-Gaudin et al. state they "separately constructed the selection function of the APOGEE DR17 red clump stars" from APOGEE's own targeting (arXiv:2401.05023 [FETCHED]). So neither named control tests the proposed method.
6. **C3 overstates how unstudied RUWE is.** The quote "have not been investigated to our knowledge" is attributed to the body of arXiv:2401.05023 and I could not confirm it from the abstract. Regardless, RUWE as a binarity tracer is a literature of its own: Belokurov et al., arXiv:2003.05467 [FETCHED], which is entirely about RUWE and unresolved companions; Penoyre et al. 2020 and 2022 [MEMORY]; and the file's own arXiv:2404.14127. What is unquantified is the downstream effect on population inference, which is a narrower claim.
7. **Numbers attributed to arXiv:2512.18101 that are not in its abstract:** "88% of programmes have a publication" and "about 10% multi-mission". The abstract supports only the 3:1 archival ratio and the 1.5 yr / 3.8 yr first-paper times [FETCHED]. The file does say Sec. 4 for the first; the second is uncited to a section. Unverified, not shown wrong.
8. **arXiv:1802.03272: the 47.1% figure is not in the abstract**, which cites "30-50%" from Sterzik et al. and gives 1,278 programmes polled, 965 valid responses [FETCHED]. Probably correct from the body; the file should say so.
9. **arXiv:2601.16687 says nothing in its abstract about why ALMA projects do not publish** [FETCHED]. I2's motivation leans on an ESO (VLT) self-report figure and transfers it to ALMA without saying so.

Checked and correct: JWST Cycle 5 figures (2,930 / 254 / 99,782 h / about 8,000 h / 191 + 322 panelists / 75 disqualified) [FETCHED, STScI]; Gaia DR3 two-parameter count 343,964,953 [FETCHED, ESA]; arXiv:2609.35900 exists and contains 11 of 13, twelve paths, 2.16 to 3.53 kpc [FETCHED]; arXiv:2605.30023 is the ALMA disks archival summary [FETCHED]; arXiv:2405.19135 is Harris and Speagle with released code [FETCHED]; **Gaia DR4 is dated 2 December 2026 on the ESA release page [FETCHED, https://www.cosmos.esa.int/web/gaia/release]**, so the file's "not verified on the web" caveat can be removed. `astrometric_params_solved` is the right column (value 3 for position-only) [MEMORY, standard usage].

The DR4 date is three days after this review. That changes the ranking of everything Gaia-based; see I1 and I7.

---

## I1. Specification-grid replication of Gaia-based numbers (ranked 1)

**Already done?** Not in the proposed cross-paper form, as far as I know (no search). But the idea is much less new than the file implies:

- Within a single analysis it is standard at the top end. SH0ES published "a comprehensive set of ~70 analysis variants" for H0 (Riess et al., arXiv:2112.04510 [FETCHED]). That is a specification grid, run by the authors.
- Many-analyst studies exist in astronomy: Hinkel et al. gave the same four stellar spectra to several groups and compared abundances (arXiv:1607.03130 [FETCHED]). Lensing time-delay and shear challenges, and the JWST ERS multi-pipeline reductions, are the same design [MEMORY].
- Compilations already show between-analysis spread exceeding quoted errors for Gaia-era quantities: the local dark matter density review (de Salas and Widmark, arXiv:2012.11477 [FETCHED]), and the Milky Way mass and rotation-curve literature [MEMORY].
- The live Gaia example is the wide-binary gravity test. Banik et al. find Newton preferred "at 19 sigma" from 8,611 DR3 wide binaries (arXiv:2311.03436 [FETCHED]); Chae and Hernandez report the opposite sign from overlapping DR3 data with different quality cuts and treatment of hidden companions [MEMORY]. That dispute is a specification dispute and the file does not mention it.
- arXiv:2609.35900 is a seven-author agent benchmark, with one controlled case. It is an anecdote, as the file says.

**Why a specialist expects it to fail or bore.**

- The grid is not exchangeable. "RUWE none / 1.25 / 1.4 / sky-varying" are not four equally defensible choices for any given science case. No cut is indefensible for a parallax-based cluster distance; any cut is indefensible for a binary-fraction study. A spread computed over paths the authors would reject on physical grounds measures the reviewer's ignorance. Every author will say this, and they will be right for most of the grid.
- The headline result is already known in the cases where it is clean. For anything dominated by Gaia parallaxes of bright or distant sources, the zero-point systematic (order 10 microarcseconds, position-, magnitude- and colour-dependent; Lindegren et al. 2021, arXiv:2012.01742 [MEMORY]) exceeds the formal error, and competent papers quote it separately. "Specification spread over statistical error is above 1" will be answered with "yes, that is the systematic term in our error budget".
- Which error is the denominator? Papers quote stat, stat plus sys, or neither. The ratio is undefined until that is fixed per paper, and fixing it is a judgement call that drives the answer.
- Forking paths one level up. Twenty papers chosen by hand, grid chosen by the auditor: the audit has exactly the flexibility it claims to expose. An unregistered version is worthless.
- Few interesting results are Gaia-only. Most headline numbers combine Gaia with spectroscopy, isochrones, extinction maps and a selection function. Reproduction at the paper's own path will fail for mundane reasons (unpublished cross-match tables, unstated ADQL, DR2 versus EDR3 versus DR3) in a large share of cases, and the proposed control then discards them, leaving a biased remainder of well-documented papers.
- The stated control is necessary but weak. Reproducing at the authors' path shows the harness runs; it does not show which other paths are wrong.

**Version that would make a specialist sit up.** Turn it into a forecast with an external referee, and the calendar hands you one: **DR4 on 2 December 2026**.

- Take DR3-based headline numbers chosen by a mechanical rule (for example, every 2023 to 2025 A&A or ApJ paper in one narrow class with public code and Gaia-only astrometric input: open-cluster distances, the solar-neighbourhood rotation-curve slope, wide-binary gravity tests).
- For each, register before DR4 is touched: the reproduced value, the quoted error, and the specification spread over a grid whose paths were each marked defensible or not by someone blind to the outcome.
- After DR4, rerun the authors' path on DR4. Score whether the DR3-to-DR4 shift is covered by the quoted error, and whether the registered specification spread predicted the size of the shift better than the quoted error did.
- A retrospective version needs no waiting: DR2 papers re-run on DR3. Do this first; it calibrates the method on a known outcome.

**Decisive control.** A mock catalogue with known truth (GUMS or the Rybizki et al. EDR3 mock [MEMORY]) pushed through the same grid. This separates paths that are merely different from paths that are biased, which the proposal as written cannot do. Second control: the DR2-to-DR3 retrodiction above.

**Verdict: WORTH A PILOT**, but not as written, and the ranking at number 1 is too generous for the written version. First week: (a) pick one narrow class by rule and write the rule down; (b) run DR2-to-DR3 retrodiction on five papers in that class; (c) seal the DR3 predictions for the same class before 2 December, or accept that the sealed-prediction version is lost and only the retrodiction remains. If (c) cannot be done in three days, the clean experiment becomes DR4-to-DR5, years away. The naive 20-paper ratio without the forecast element is NAIVE.

---

## I2. Census of unpublished public ALMA projects (ranked 2)

**Already done?** Partly, by people with far more ALMA expertise, and never organised around publication status:

- A3COSMOS: automated mining of all public ALMA continuum data in COSMOS, about 1,000 detections from over 1,500 images, with injection simulations and an 8 to 12% spurious fraction (Liu et al., arXiv:1910.12872 [FETCHED]). Extended to about 4,000 images and 2,050 sources in COSMOS and GOODS-S (Adscheid et al., arXiv:2403.03125 [FETCHED]). These use every public project in the field, published or not.
- ARI-L: re-imaged Cycles 2 to 4, more than 150,000 images returned to the archive (Massardi et al., arXiv:2107.11071 [FETCHED]). This exists because archive products for early cycles were not uniform; it is the remedy for the exact weakness the proposal would run into.
- ALMACAL (calibrator fields) and ECOGAL (extragalactic legacy fields) [MEMORY, ids not checked].
- The disks archival summary (arXiv:2605.30023 [FETCHED]) counts 3,933 pointings and invites reuse. It does not measure fluxes.
- ALMA publication statistics come from the observatory itself (Stoehr et al., arXiv:2601.16687 [FETCHED]); the observatory polls non-publishing PIs [file's claim, Messenger 167, not checked].

I know of no paper that takes "publication count = 0" as the selection and classifies outcomes. Not searched.

**Why a specialist expects it to fail.**

- "Flux or 3-sigma limit at the proposed target" is the wrong observable for most ALMA projects. A large fraction are spectral-line programmes (kinematics, chemistry, line surveys, redshift scans), resolved-structure programmes, polarisation, or mosaics. A continuum point-source limit at phase centre says nothing about whether a line programme achieved its goal. Classifying those as "clean non-detection" or "detection never written up" from a continuum image is simply wrong.
- You cannot tell a null from a failure without the proposal's requested sensitivity and science case. The public abstract is short; the technical justification is not public. A non-detection at 3 sigma is a "clean null" only against a prediction.
- The 30% is dominated by things that are not nulls: recent cycles still inside the publication lag (the file's own Q1 median is about two years), partially executed projects (carried-over or timed-out scheduling blocks, QA2 semi-pass), data that missed requested rms or resolution, and filler programmes. The "unusable data" class will absorb most of it, and you cannot distinguish "unusable" from "usable but I lack the expertise" without reducing the data properly.
- Archive product heterogeneity. Pipeline imaging products cover representative spectral windows, with pipeline-chosen continuum ranges and cleaning masks; pre-Cycle 5 products are manual and inconsistent (hence ARI-L). Line contamination of "continuum" is a known issue that A3COSMOS had to handle explicitly. Extended emission, resolved-out flux and primary-beam correction all bite.
- The proposed control is biased in the favourable direction. Published projects are the ones with bright, easy detections. High recovery on them does not validate limits on faint or marginal unpublished data, which is where the entire deliverable lies.
- The link to publication bias does not hold. A publication-bias estimate requires knowing what effect was sought and what a detection would have looked like. The 12% is a VLT self-report, not an ALMA number, and "inconclusive" is not "clean null".
- Sociology: an outsider table labelled "detection never written up" attached to named PIs' projects will be read as an accusation, and the bibliography misses papers (the telbib linkage is imperfect), so some of the "unpublished" list will be false.

**Version that would make a specialist sit up.** One science category, continuum-only by design, where a predicted flux exists and the answer feeds a population statistic. Best candidate: continuum disk surveys in nearby star-forming regions, where non-detections are upper limits on dust mass and the detected-only literature biases the disk-mass distribution. arXiv:2605.30023 has already assembled the pointing list. Deliverable: the disk-mass distribution in one region with and without the unpublished pointings, as survival-analysis upper limits. That is a result about disks, not about astronomers, and the community has explicitly invited it.

**Decisive control.** Injection-recovery in the visibility data or, at minimum, in the image plane at the actual noise, for the unpublished fields themselves (A3COSMOS did this). Plus blind recovery on published non-detections and marginal detections, not on published detections.

**Verdict: NAIVE as an archive-wide census; WORTH A PILOT as a single-category continuum upper-limit study.** First week: restrict to one region and band in the disks category; pull the pointing list from the 2605.30023 tables; cross-match to published fluxes; for the unpublished remainder, check how many have usable pipeline continuum images at all. If under roughly half do, stop: the project then needs CASA re-imaging, which is not a laptop job and not outsider-safe.

---

## I3. Identity audit of literature tables (ranked 3)

**Already done?** As a field-wide rate, I know of none (not searched). As practice, constantly, catalogue by catalogue:

- Gaia's own cross-matches with external catalogues, with algorithms for dense and sparse surveys (Marrese et al., arXiv:1808.09151 [FETCHED]).
- Gliese catalogue: accurate coordinates and 2MASS identifications for 4,251 stars, written because the original positions were too poor to identify the stars (Stauffer et al., arXiv:1006.2441 [FETCHED]).
- HD identifications for Tycho-2 stars (Fabricius et al. 2002), NLTT revisions by Salim and Gould (2003), GCVS position revisions by Samus and collaborators, the Gaia Catalogue of Nearby Stars (arXiv:2012.02061 [FETCHED for existence only]), and decades of identification work by B. Skiff [all MEMORY].
- CDS documentalists check positions at ingestion and maintain SIMBAD; this is their job and they have internal tooling [MEMORY].

**Why a specialist expects it to fail.**

- **Circularity, and this is fatal to the naive version.** A large share of coordinates in VizieR tables were not measured by the authors. Either the authors copied them from SIMBAD at the time, or CDS added them at ingestion by resolving the name (VizieR marks many position columns as computed by CDS, not part of the original data) [MEMORY, but any VizieR ReadMe shows it]. Resolving the name through SIMBAD and comparing to those coordinates compares SIMBAD with SIMBAD. Agreement proves nothing, and disagreement mostly measures how SIMBAD's position for that object changed between years.
- A mismatch does not say who is wrong. The table, SIMBAD's current identification, and the Gaia association SIMBAD adopted are three separate failure points. The audit as designed attributes every flag to the table.
- "Stated precision" is rarely stated. Coordinates are truncated to arcminutes or to 0.1 minute of time; equinox is B1900, B1950 or J2000 and often unlabelled; epoch is almost never given. The false-alarm rate from equinox and truncation alone will swamp real errors unless handled table by table, which is the hand labour the proposal claims to avoid.
- Multiplicity. Gaia resolves pairs that every older catalogue treated as one object. "HD 12345" resolving to component A while the table measured the blend or B is not an error, and it will be the dominant flag class for bright stars. Gaia is also incomplete for the brightest stars (G below about 3) and for close pairs [MEMORY].
- The high-proper-motion class is acknowledged in the proposal, but it is where real misidentifications are both most likely and hardest to separate from epoch error.
- The deliverable "an error rate per thousand rows by year" has no reader. No science result changes with it. CDS will not ingest a machine-generated correction list without checking each row by hand, which moves the labour to them.

**Version that would make a specialist sit up.** Audit only identities that carry physics: tables where a wrong identification changes a published measurement. Restrict to tables with author-measured quantities that Gaia can independently predict (a magnitude, a proper motion, a radial velocity, a parallax), and flag rows where the named star's Gaia properties are inconsistent with the table's own measured values while a neighbour within the positional error is consistent. That finds cases where the paper measured the wrong star, each of which is a concrete correction to a concrete number. Benchmark samples, exoplanet host lists and spectroscopic standard lists are where this pays.

**Decisive control.** Exclude, by provenance, every table whose coordinates came from SIMBAD or CDS. Run only on tables with independently measured positions with a stated epoch. Then injected swaps, as proposed. And a two-way hand check: 100 flags and 100 non-flags, adjudicated by someone who can read the original paper.

**Verdict: NAIVE as written (circular); WORTH A PILOT in the "wrong star measured" form.** First week: one journal-year of VizieR tables; classify coordinate provenance from the ReadMe files; report what fraction of tables have independent positions with epochs. I expect it to be small. That fraction decides whether there is a project. It is not "the one most certain to produce a sound result"; it is the one most certain to produce a number, and the number as designed is uninterpretable.

---

## I4. Extend Croft and Dailey to 2026

**Already done?** Yes, for H0, repeatedly, by a group the file missed:

- López-Corredoira, "Hubble tensions: a historical statistical analysis": 163 H0 measurements 1976 to 2019, error bars underestimated or systematics mishandled in at least 15 to 20% of cases; a nominal 4.4 sigma tension recalibrates to about 2.1 sigma (arXiv:2210.07078 [FETCHED]).
- Wang, López-Corredoira and Wei, "The Hubble Tension Survey: A Statistical Analysis of the 2012-2022 Measurements": 216 measurements, scatter much larger than quoted errors, 5 sigma recalibrates to about 3 sigma (arXiv:2311.18443 [FETCHED]).
- Faerber and López-Corredoira 2020, chi-squared analysis of H0 and one other parameter over time (Universe 6, 114) [MEMORY, not fetched].
- Bailey, "Not Normal": about 41,000 measurements of 3,200 quantities, heavy near-Cauchy tails (arXiv:1612.00778 [FETCHED]). Physics and medicine, but it is the general result.
- de Grijs, Wicker and Bono: 233 LMC distance moduli, 1990 to 2013; tight clustering attributed to correlated samples and methods and not to publication bias (arXiv:1403.3141 [FETCHED]). This is the direct rebuttal to the confirmation-bias reading the file takes from Croft and Dailey, and the file does not cite it.
- Median-statistics and non-Gaussianity analyses of H0 by Ratra and collaborators (Chen, Gott and Ratra 2003 onward) [MEMORY].

Note the post-2010 finding is the reverse of the file's premise: H0 values are over-dispersed, not clustered.

**Why a specialist expects it to be uninteresting.** Measurements are not independent: shared supernova samples, shared anchors, shared Planck priors, shared calibration. Under-dispersion is the expected outcome of shared data and proves nothing about psychology (de Grijs). Over-dispersion in H0 is the tension itself, restated. Extraction of a thousand values is not the hard part; building the covariance between them is, and nobody has it.

**What would make a specialist sit up.** The blinded-versus-unblinded split is the only new element, and I know of no one who has done it (not searched). But it is badly confounded: blinded analyses are the large collaborations, post-2015, with the best data. The sample of blinded results on any one parameter is a few dozen at most. A convincing version needs within-collaboration pairs: the same team's pre-blinding-era and blinded results, or results where the unblinding log records post-unblinding changes (several DES, KiDS and HSC papers document them). Counting and sizing documented post-unblinding changes is a small, clean, new measurement.

**Decisive control.** A covariance model for shared data, validated by showing the 2003 to 2010 Omega_Lambda clustering does or does not survive it.

**Verdict: ALREADY DONE** for the dispersion test (arXiv:2210.07078, arXiv:2311.18443, arXiv:1403.3141). The blinding split alone is WORTH A PILOT only as a post-unblinding-changes census. The file's blinding citation for DES is wrong (error 1 above).

---

## I5. Out-of-sample re-test of periodic-candidate catalogues

**Already done?** Yes, thoroughly, and the answer is known:

- PTF candidates: Robnik, Bayer, Charisi, Haiman et al. reassessed all 33 Charisi et al. candidates and found "no statistically significant periodic signal detections above the non-periodic background" (arXiv:2407.17565 [FETCHED]). Charisi is a co-author: the original team retracted the significance.
- PS1 Medium Deep: 26 candidates, extended baselines, one survived (Liu et al., arXiv:1906.08315 [FETCHED]).
- ZTF: 184 candidates, 86 significant in ZTF alone, 3 kept periodicity once light curves were extended with other surveys (Chen et al., arXiv:2206.11497 [FETCHED]).
- CRTS and PTF samples as populations: the implied gravitational-wave background is in tension with pulsar-timing limits, so the samples contain false positives (Sesana et al., arXiv:1703.10611 [FETCHED]).
- Method: Witt et al. on the limits of Bayesian periodicity searches in CRTS-like data (arXiv:2110.07465 [FETCHED]); Zhu and Thrane 2020 on PG 1302-102 [MEMORY].
- Gaia DR3 periodic AGN candidates shown to be scan-pattern artefacts [MEMORY, id not recalled, not verified].

The file's "FROM MEMORY I believe this has been attempted" was right and understated.

**Why it is uninteresting.** The expected false-positive rate is near 100%, everyone in the subfield now assumes it, and the remaining argument is about the noise model (damped random walk versus broken power law), which an out-of-sample sinusoid score does not settle. The one gap I can see is a single uniform re-test of the 111 CRTS candidates (Graham et al. 2015) with ZTF and ATLAS; whether that exists I could not check, and the result would surprise no one.

**Verdict: ALREADY DONE** (arXiv:2407.17565, 1906.08315, 2206.11497, 1703.10611). Drop it.

---

## I6. Measure the real completeness of catalogues that state a limit

**Already done?** The method and its flagship applications, yes:

- Castro-Ginard et al., subsample selection functions by comparison with the parent Gaia catalogue (arXiv:2303.17738 [FETCHED]).
- Mateu et al., empirical completeness of the Gaia DR2, PS1 and ASAS-SN RR Lyrae catalogues by joint probabilistic comparison (arXiv:2006.09416 [FETCHED]). This is the proposed experiment, done for one class, six years ago.
- Gaia plus APOGEE joint selection function (arXiv:2401.05023 [FETCHED]).
- Catalogue-specific completeness estimates are routine in white-dwarf, open-cluster and nearby-star papers [MEMORY].

A sweep across VizieR catalogues: I know of none (not searched).

**Why a specialist expects it to fail.** Gaia is truth only where Gaia is complete: roughly G below 20 away from crowded fields. Catalogues whose claimed limit matters are deeper or in crowded regions, exactly where Gaia fails. "Claimed completeness magnitude" lives in prose, in a different passband, and usually for a specific object class; for class catalogues (variables, clusters, white dwarfs) completeness is set by classification efficiency and not by detection. The stated controls do not test the method (error 5 above).

**What would make a specialist sit up.** Pick one object class where a population rate depends on the completeness and where two or more independent catalogues exist, and do capture-recapture as Mateu et al. did. Useful only if it changes a rate someone cares about (for example an occurrence rate or a luminosity function).

**Decisive control.** Recover Mateu et al.'s published RR Lyrae completeness maps, which are the right benchmark, before touching anything else.

**Verdict: NAIVE as a sweep; ALREADY DONE per class where it matters (arXiv:2006.09416, arXiv:2303.17738).**

---

## I7. Characterise the 344 million position-only Gaia sources

**Already done?** The exercise has been done at every Gaia release where it was needed:

- Gaia DR1 had positions only for about 1.1 billion sources, and the community immediately built hybrid proper-motion catalogues: HSOY, 583 million stars from DR1 plus PPMXL, described by its authors as a stopgap until DR2 (Altmann et al., arXiv:1701.02629 [FETCHED]); also GPS1, UCAC5, PMA [MEMORY].
- GPS1+ combined Gaia DR2, PS1, SDSS and 2MASS to r about 22.5 for about 400 million sources, explicitly including sources lacking Gaia proper motions; precision 2 to 5 mas/yr for the primary sample and worse than 15 mas/yr for the PS1-only sample (Tian et al., arXiv:2004.12641 [FETCHED]).
- Why the sources are position-only is documented: Lindegren et al. report 344 million with positions only (arXiv:2012.03380 [FETCHED]); the cause is too few visibility periods or a five-parameter solution too poor to accept, concentrated at G above about 21 and in crowded fields, plus partially resolved doubles and spurious sources [MEMORY of the paper body].
- NOIRLab Source Catalog DR2 and CatWISE2020 provide independent proper motions at these depths [MEMORY].

**Why it fails.** The physics of the measurement: these sources are faint or crowded. Ground-based single-epoch astrometry at r of 21 is tens of mas; over a PS1-to-Gaia baseline of a few years that gives several mas/yr, as GPS1+ found. That is useless for anything except very nearby faint high-proper-motion objects, which dedicated searches already target. In the crowded plane, where many of the 344 million live, PS1 is confused and the cross-match itself is the problem. And DR4, on 66 months of data, lands on 2 December 2026 [FETCHED]; it will promote a large share of these to full solutions.

**What would make a specialist sit up.** Only the bright tail: position-only sources at G below about 19, where faintness is not the reason. Those are astrometric misfits (close pairs, large orbital wobble, extreme motion). A sealed prediction of which of them receive orbital or five-parameter solutions in DR4 would be graded within days. It is a small, quick, checkable thing; it is also too late to do properly in three days.

**Decisive control.** As the file says: degrade five-parameter sources of matched magnitude and crowding to positions and recover their motions. This will show the precision floor and end the project.

**Verdict: NAIVE**, and superseded on 2 December. The file's question "are these ignored?" has the answer "yes, for good reason".

---

## I8. Shared completeness emulator from public artificial-star tests

**Already done?** Per dataset, yes (Harris and Speagle, arXiv:2405.19135 [FETCHED]). The file's data claim holds up as far as I could check: the PHAT HLSP page at MAST lists photometry catalogues and DOLPHOT parameter files and no artificial-star products [FETCHED, https://archive.stsci.edu/hlsp/phat]; the PHATTER and PHAT legacy abstracts do not announce an AST release (arXiv:2101.01293, arXiv:2307.09681 [FETCHED, abstracts only; the bodies may differ]).

The file missed that the galaxy-survey side does publish injections at scale: DES Balrog injected about 30 million sources into 20% of Y3 images (Everett et al., arXiv:2012.12825 [FETCHED]; public availability of the injection catalogues is my recollection, not confirmed on the abstract page), and HSC SynPipe and DECaLS Obiwan are the equivalents [MEMORY]. Emulators trained on Balrog exist [MEMORY].

**Why it fails.** Completeness in crowded-field photometry is not a property of the sky; it is a property of a specific reduction: PSF model, detection threshold, DOLPHOT parameter file, dither pattern, drizzle and CTE state. An emulator trained on one team's tests does not transfer to another reduction of the same images, let alone another instrument. That is why tests are rerun, and it is physics of the measurement more than convention. The PHAT team's own substitute (model by local density) is the transferable part, and it already exists.

**What would make a specialist sit up.** Nothing an outsider can do without the data. A targeted request to the PHAT / PHATTER teams for their AST tables, followed by a public release with a per-star recovery model, would be a service; it is a data-curation task and not an experiment.

**Verdict: NAIVE / blocked.** The file's own ranking (last) is right.

---

## Overall

| Item | Verdict | One-line reason |
|---|---|---|
| I1 | WORTH A PILOT, only as a registered forecast graded by DR3-to-DR4 (and DR2-to-DR3 retrodiction) | The plain ratio is NAIVE: grid paths are not exchangeable and zero-point systematics are already known |
| I2 | NAIVE as a census; WORTH A PILOT for continuum disk upper limits in one region | Continuum flux at phase centre is the wrong observable for most projects; control is biased toward easy cases |
| I3 | NAIVE as written; WORTH A PILOT as "wrong star measured" | Table coordinates largely come from SIMBAD or CDS, so the test is circular |
| I4 | ALREADY DONE (arXiv:2210.07078, 2311.18443, 1403.3141) | Only a post-unblinding-changes census is new |
| I5 | ALREADY DONE (arXiv:2407.17565, 1906.08315, 2206.11497, 1703.10611) | Candidates are known not to survive |
| I6 | NAIVE as a sweep; done per class (arXiv:2006.09416, 2303.17738) | Gaia is not truth where limits matter; stated controls are category errors |
| I7 | NAIVE | Faint and crowded sources, precision floor of several mas/yr, DR4 in three days |
| I8 | NAIVE / blocked | Completeness is reduction-specific and does not transfer |

None of the eight is STRONG. The common weakness: each inversion assumes the convention exists because careful labour was scarce. In I3, I6, I7 and I8 the convention exists because of the measurement (provenance of coordinates, depth of the truth catalogue, astrometric precision at faint magnitudes, reduction-specific completeness). In I4 and I5 the labour was not scarce; specialists did the work and the file's shallow search missed it. I1 and I2 have a defensible core, and in both the defensible core is narrower, more physical and less about auditing astronomers than what was proposed.

The single time-critical point: Gaia DR4 is dated 2 December 2026. Any sealed DR3-based prediction (I1's forecast form, I7's bright-tail form) has to be registered before then or it cannot be registered at all.

## What I could not verify

- Any absence of prior art. No keyword search ran (see top).
- Faerber and López-Corredoira 2020; Zhu and Thrane 2020; the Gaia periodic-AGN artefact result; ALMACAL and ECOGAL ids; Chae and Hernandez wide-binary papers; Fabricius 2002; Salim and Gould 2003; Lindegren zero-point paper id; mock-catalogue references; public availability of Balrog, SynPipe and Obiwan injection catalogues. All from memory.
- That VizieR position columns are frequently CDS-computed: from memory of VizieR ReadMe conventions, not fetched in this session. This is the load-bearing claim of the I3 verdict and takes ten minutes to check on any dozen tables.
- Body-text claims in arXiv:1207.6042, 1708.02617, 2401.05023, 2512.18101, 1802.03272: only abstracts were read.
- The ALMA archive "publication count = 0" filter and ESO Messenger 167: not opened.
- HST Cycle 33 and ALMA Cycle 12 oversubscription figures in section 0: not re-checked.
