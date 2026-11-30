> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a hostile review of the survey beside it. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Critique of `extragalactic.md` sections 4 and 6: the eight ranked "inversions"

Reviewer stance: skeptical specialist. Written 2026-11-29.

## 0. How this review was researched, and its limits

- **Web search was not available.** All six of my first WebSearch calls were refused: the session-wide search budget was already exhausted. No ADS query was run at all.
- **What I did instead:** arXiv catalogue queries (export.arxiv.org API, abstract-keyword matches, sorted by date) and arXiv record fetches by id, plus two ESA Gaia pages. These are strict keyword matches. They are good at finding prior art (and found a lot the original file missed), but an empty result is weak evidence of absence.
- **Reading caveat:** every abstract was read through a fetch tool that summarises the feed; numbers below are as that tool quoted them from the abstract. I did not read any full paper text.
- **Exact queries run** are listed in section 4. Three queries failed with HTTP 429 and are listed there as not run.
- Claims marked **(from memory)** were not checked this session and must be verified before anyone relies on them.

## 1. Verdicts at a glance

| Rank in file | Experiment | Verdict |
|---|---|---|
| 1 | I4 Changing-look AGN rate with selection function | WORTH A PILOT, but only after reframing; the novelty score (N = 4) is too high |
| 2 | I6 25-year quasar light curves, Gaia DR4 | ALREADY DONE (arXiv:2508.12076, arXiv:2511.16615); the file's prior-art claim is wrong |
| 3 | I2 Shared injection-recovery for JWST mosaics | WORTH A PILOT; the control as written is meaningless and must be replaced |
| 4 | I9 Reproduction ledger for cosmological constraints | NAIVE as posed; a version one level below the likelihood is worth a pilot |
| 5 | I7 Sealed photometry-only predictions vs spectra | ALREADY DONE for redshifts; NAIVE on "sealing"; a prospective version is worth a pilot |
| 6 | I5 Atlas of failed DESI redshifts | NAIVE as posed (method cannot deliver the stated result); partly done (arXiv:2605.12503) |
| 7 | I1 Grade the visual vetters | NAIVE as science (selection-biased, a handful of objects); fine as a two-day exercise |
| 8 | I3 Lens candidates against public spectra | ALREADY DONE (arXiv:2505.16158, 2509.03858, 2512.04275, 2509.09798, 2604.02726) |

The file's top three should not stand as written. I6 has been done twice in the last 16 months. I4 and I2 survive only in modified form.

---

## 2. Experiment by experiment

### I4. Changing-look AGN: "a rate, not a list" (file rank 1)

**Prior art found.**
- The exact data set proposed (SDSS x DESI DR1 pairs) has already been mined by the DESI team: Guo et al., arXiv:2408.00402, 561 CL-AGN, turn-on:turn-off 283:278, critical Eddington ratio about 0.01, with [O III]-based flux recalibration, pseudo-photometry and visual inspection. **The file cites only the 130-object early-data paper (arXiv:2307.08289) and builds its "95:35 versus 33%:67%" puzzle on it. The same team's DR1 sample is four times larger and is essentially balanced.** That removes half of the stated "result that would matter".
- Rates do exist from defined parent samples: Temple et al., arXiv:2211.04478, "a CL rate of 0.7-6.2 per cent on 10-25 year time-scales" in hard-X-ray-selected BAT AGN; Wang et al., arXiv:2402.18131, about 0.3% over 5 to 20 years with 17 of 21 turn-on candidates confirmed; Zeltyn et al., arXiv:2401.01933, about 0.4% of about 29,000; Chen et al., arXiv:2511.15359, 0.042% for high-ionisation lines; Dong et al., arXiv:2510.18445, about 7% of 299 CL-AGN repeat.
- Selection-corrected incidence has been done for the photometric analogue: Rumbaugh et al., arXiv:1706.07875, "intrinsic EVQ fraction of ~30-50%" among g < 22 quasars over 15 years after selection effects.
- Light-curve-based forecasting followed by spectroscopy (the "sealed forecast") is the standard discovery route: MacLeod et al., arXiv:1810.00087 (confirmation rate above 20%); arXiv:2402.18131; Amrutha et al., arXiv:2410.22671.
- I did not find an injection-based spectroscopic selection function that also models targeting. That absence rests on keyword queries only.

**Why a specialist expects the naive version to fail.**
1. **"Changing-look" is a threshold on a continuum, so "the rate" is not a physical number.** Ren et al., arXiv:2312.10869: CLQs are "a biased (due to its definition) sub-population of EVQs, rather than a distinct population"; Liu et al., arXiv:2103.11935: the "high-amplitude tail of the continuous distribution". The two-orders-of-magnitude spread the file complains about is mostly different definitions, lines, S/N floors and time gaps, not missing completeness. A completeness-corrected rate for one arbitrary threshold is one more number in the list.
2. **The selection function is dominated by targeting, not by spectral recovery.** Whether DESI re-observed an SDSS object depends on what the object looked like in Legacy Surveys imaging (taken at a third epoch): a quasar that stayed bright enters through the QSO colour/WISE selection; one that turned off enters, if at all, as a bright extended galaxy at low z. So the probability of having a second spectrum depends on the outcome being measured. Scaling the broad component in existing pairs, as proposed, cannot see this. The injection has to pass through DESI target selection, on photometry at the imaging epoch. (SDSS-V deliberately re-observes known quasars regardless of current state, which is why arXiv:2401.01933 is the cleaner parent sample. Characterisation of SDSS-V targeting is from memory.)
3. **Regression to the mean.** A flux-limited AGN sample selected at epoch 1 is caught preferentially bright; dimming then dominates (67% in arXiv:2401.01933) with no physics. The same effect biases Eddington ratios, which are computed from a single-epoch virial mass and a luminosity at whichever epoch was chosen.
4. **Aperture and calibration.** SDSS 3 arcsec, BOSS 2 arcsec, DESI 1.5 arcsec fibres; DESI flux calibration assumes point sources. Host dilution differs between epochs, and [O III] recalibration is itself aperture-dependent for resolved narrow-line regions at low z. The file names this (control b), which is to its credit.
5. **Two epochs do not give "per rest-frame year".** They give P(state differs | time gap). With about 7% repeaters (arXiv:2510.18445) and transitions on timescales of a few years (arXiv:2411.08676), converting that to a rate requires a transition model.
6. **Control (a) is weak.** Short-gap pairs are same-instrument pairs; they do not test SDSS-versus-DESI systematics, which is where the false positives are.

**Version that would make a specialist sit up.**
Drop the word "rate". Measure the conditional distribution of broad-line luminosity change given continuum change, time gap, mass and Eddington ratio (a structure function for broad lines), with a forward-modelled selection function that includes DESI targeting. The headline is then testable: is the CL population exactly what the continuous variability distribution plus the selection function predicts, or is there an excess tail at low Eddington ratio?

**Decisive control.** Cross-instrument null sample: inactive galaxies and narrow-line-only objects with SDSS and DESI spectra, matched in redshift, magnitude and angular size, run through the identical pipeline. Their apparent "broad-line change" distribution is the false-positive kernel. Second: the forward model must predict the observed turn-on:turn-off ratio in both parent samples (283:278 in DESI DR1, 33:67 in SDSS-V) from one intrinsic distribution.

**Verdict: WORTH A PILOT.** First week: (1) read arXiv:2408.00402 in full, since it may already contain much of this; (2) build the SDSS x DESI DR1 pair table and compute, for SDSS quasars, the probability of receiving a DESI fibre as a function of Legacy Surveys magnitude, colour and morphology; if that probability depends strongly on current state, the targeting model is the project; (3) run the null sample. No spectral decomposition until those two numbers exist. Set N to 2, not 4.

---

### I6. Long-baseline quasar variability, timed to Gaia DR4 (file rank 2)

**Prior art found. This has been done.**
- Yu, Richards, Ruan et al., arXiv:2508.12076: "22-year-long light curves of 21,767 quasars" from SDSS, PS1 and ZTF; damped harmonic oscillator preferred over the damped random walk; parameters correlated with wavelength, Eddington ratio and mass.
- Petrecca, Papadakis, Paolillo et al., arXiv:2511.16615: Stripe 82 quasars, SDSS + PS1 + ZTF + **Gaia**, "matched and cross-calibrated to reach ~20 years in the r-band for 4037 quasars"; bending power law fits significantly better than a DRW; bend frequency scales as M_BH^(-0.6 +/- 0.1), independent of accretion rate.
- Hélias et al., arXiv:2512.17811: Gaia DR3 + SDSS + ZTF; Gaia light curves too sparse for reliable timescales outside 50 to 100 days.
- Baseline bias is a recognised, modelled problem: Hu et al., arXiv:2310.16223 (baseline of about 10 times the timescale needed); Xia et al., arXiv:2509.21855 (population-level correction, "BADDAT"); Ning et al., arXiv:2610.27806 (timescale proportional to M^0.50 mdot^0.27 from compiled samples with baselines up to 20 years).
- Periodicity in Gaia: Huijse et al., arXiv:2505.16884, 377,128 Gaia DR3 AGN, no reliable binary candidates.

**Why a specialist expects it to be uninteresting.**
1. **Gaia DR4 does not lengthen the baseline.** Its data run from July 2014 to January 2020, which sits inside the span already covered by SDSS (from 1998) and ZTF (2018 onward). It fills the gap after PS1. The "25-year" baseline comes from SDSS and ZTF and is already exploited. "Timed to Gaia DR4" is a calendar hook, not a physics gain.
2. **Depth.** Stripe 82 quasars are mostly fainter than G of about 19.5; Gaia per-transit photometry is poor there and stops near G of 20.7 (from memory). A large fraction of the 9,248 will have no usable Gaia epochs.
3. **Band transformation is not a constant.** G is a very broad band containing variable broad lines; quasars are bluer when brighter. A static per-object colour term from one spectrum leaves a variability-correlated residual that is exactly the low-frequency signal being measured.
4. **The DRW timescale is the wrong target.** Two large studies now find the DRW is not the right model. Fitting it more carefully on more objects answers a question the field has moved past.
5. **More objects do not beat dynamic range.** The 67-AGN relation (arXiv:2108.05389) matters because it spans many decades in mass with good masses. Stripe 82 quasars span about 1.5 dex in single-epoch virial mass with roughly 0.4 dex errors, in a flux-limited sample where mass, luminosity and redshift are degenerate. After requiring timescale below 10 to 20% of a rest-frame baseline of about 10 years, the surviving sample is the low-mass, low-redshift corner.
6. **The sealed forecast is trivial.** Predicting Gaia-epoch magnitudes from bracketing surveys is conditional interpolation of a red-noise process; success tests nothing about physics and failure indicates a calibration error.

**Version that would make a specialist sit up.** Not the DRW refit. Possibly: a preregistered phase-coherence test of every published periodic candidate (the CRTS and PTF lists, from memory; context arXiv:1609.09503, arXiv:1606.02620) using Gaia DR4 plus ZTF through 2026, with predicted magnitudes sealed before 2 December. I could not check whether this has been done with ZTF (query returned HTTP 429), and Gaia DR3 already gave a null (arXiv:2505.16884), so expect a confirmation of what people already believe.

**Decisive control (for any version).** Non-variable stars of matched colour and magnitude must show a flat inter-survey structure function, and injected signals must be recovered through the per-object calibration, not after it.

**Verdict: ALREADY DONE** (arXiv:2508.12076; arXiv:2511.16615). Remove from the top three.

---

### I2. Shared selection function for public JWST deep fields (file rank 3)

**Prior art found.**
- Uniform multi-field reductions with luminosity functions exist: Adams et al., arXiv:2304.13721 (EPOCHS, 180 arcmin^2, consistently processed, and already attributes earlier high densities to cosmic variance); McLeod et al., arXiv:2304.14469 (thirteen public programmes, more than 250 arcmin^2); Austin et al., arXiv:2609.24987 (EPOCHS-DR2, public catalogues and empirical PSFs over about 700 arcmin^2, 293 spectroscopically confirmed, 4.3% outliers, and "about 85%" of the z > 10.5 gold sample without NIRSpec follow-up). Whether EPOCHS-DR2 ships completeness products or injection code: **could not verify** (the abstract does not say; its `galfind` software may; check before starting).
- Field-to-field scatter has been stated: Asada et al., arXiv:2507.03124, about 0.6 dex scatter across the literature attributed to field-to-field variance.
- I did not find a public, versioned injection-recovery product for the DJA mosaics. Keyword queries only. Major multi-field papers I know of but did not fetch (Donnan et al. 2024 PRIMER; Finkelstein et al. 2024; Harikane et al.; Willott et al. 2024) are from memory and should be read first.

**Why a specialist expects the naive version to fail.**
1. **A selection function belongs to a pipeline, not to a mosaic.** Completeness depends on detection image, deblending, apertures, PSF matching, noise model, photo-z templates and cuts. A table computed with DJA photometry describes DJA-based selections. It does not describe the CEERS team's selection, so it cannot adjudicate "team-to-team" differences unless each team's pipeline is re-implemented, which is the multi-year human investment the file hopes to skip.
2. **The proposed first control is meaningless.** "343,196 of 500,000 recovered" is the integral of completeness over the input magnitude, size and redshift distribution CEERS chose to simulate. Matching that fraction proves nothing; missing it proves nothing.
3. **At z > 10 the dominant uncertainty is contamination and scatter, not completeness.** Injecting high-z sources measures how many true sources are kept. It does not measure how many z of about 3 to 5 dusty or strong-line galaxies scatter in (the arXiv:2303.15431 case, z = 4.9 posing as z of about 16; arXiv:2608.12708). That requires injecting a realistic low-z population with realistic colours, which needs a trusted mock.
4. **Assumed sizes drive the answer.** Recovery at fixed magnitude depends steeply on assumed size and profile; the size distribution at z > 10 is itself what is being learned.
5. **Low statistical power.** Bright z > 10 counts are a few per field. Poisson plus cosmic variance already cover factor-of-several differences (arXiv:2304.13721 and arXiv:2507.03124 say so). "Differences are explained by selection plus cosmic variance" is the expected and nearly unfalsifiable outcome.
6. **Mosaic-level injection** misses exposure-level effects and needs position-dependent PSFs and correlated-noise treatment; solvable, but it is where naive attempts go wrong.

**Version that would make a specialist sit up.** A per-source selection-probability service for the DJA catalogues themselves (many papers now select directly from DJA), which includes (a) a low-z contaminant population, (b) explicit size dependence, and (c) the spectroscopic targeting function for programmes with documented selection (RUBIES, arXiv:2409.05948). Its claim: "given this selection, here are the predicted confirmed and interloper counts in the DJA NIRSpec table", checked against the 85% of the EPOCHS gold sample that still lacks spectra as those spectra arrive.

**Decisive control.** Reproduce a published completeness curve (as a function of magnitude at fixed size), not a single fraction; and run the identical injection on both the DJA mosaic and the team's own released mosaic of the same field, which separates reduction differences from selection differences. If the two mosaics disagree, stop and report that.

**Verdict: WORTH A PILOT.** First week: CEERS only, one named selection; digitise the published completeness curve from arXiv:2311.04279; inject on DJA v7 and on the CEERS team mosaic; compare curves; then predict the NIRSpec outcomes for that field. Check `galfind`/EPOCHS-DR2 for existing completeness machinery on day one. V = 5 is generous; I would say 3 to 4, because the likely answer is the one already believed.

---

### I9. Reproduction ledger for headline cosmological numbers (file rank 4)

**Prior art found.** ReplicationBench, arXiv:2510.24591 (agents under 20%); cmbagent, arXiv:2412.00431 (one ACT lensing likelihood, work in progress); Borrett et al., arXiv:2604.09621 (autonomous run below expert level on a weak-lensing challenge). No ledger of about 30 constraints found. Keyword queries only.

**Why a specialist expects it to be uninteresting.**
1. **The premise (C9, "almost nobody re-runs them") is wrong.** Every extended-model paper begins by re-running the public likelihood in the baseline model and checking that it recovers the collaboration's table; this happens hundreds of times a year for Planck, ACT, DESI and Pantheon+ (statement of community practice, from memory; no citation fetched). Public likelihoods are among the most re-executed objects in the field.
2. **The file's own examples contradict the design.** None of the cited corrections came from re-running a public likelihood. arXiv:1804.10663 re-derived a covariance; arXiv:2408.07175 compared individual supernovae between compilations; arXiv:2511.07517 redid a calibration; arXiv:1910.00483 built a new likelihood from maps. Errors live below the likelihood. A ledger at the likelihood level is structurally unable to find them.
3. **The 0.2 sigma threshold measures sampler noise.** Differences of that size come from convergence, prior ranges, neutrino conventions, nonlinear-model versions, and projection effects. The output would be configuration archaeology.
4. Reproducing from a released chain reproduces by construction.

**Version that would make a specialist sit up.** Go one level down for a small number of results: rebuild a data vector and covariance from the public catalogues (for example a cosmic-shear two-point vector from a public shape catalogue, or supernova distances from public light curves and the released configuration) and compare element by element with the released vector. That is where the historical finds were made. It costs more, and whether the needed DES Y6 products are public is unverified in the file itself.

**Decisive control.** Plant a known error (for example the arXiv:1804.10663 covariance approximation) in a copy of the inputs and show the pipeline detects it blind. A ledger that cannot find a planted historical bug has no power.

**Verdict: NAIVE as posed.** Useful as an internal capability test for the agents (a clean pass shows they can drive Cobaya), not as a result. N = 4 is wrong; set V = 1 to 2 for the likelihood-level version.

---

### I7. Seal the photometry-only inference, then open the spectrum (file rank 5)

**Prior art found.** Photometric-versus-spectroscopic redshift comparison is a standard table in every JWST catalogue paper: arXiv:2609.24987 (293 spectra, sigma_NMAD 0.017, 4.3% outliers); Hainline et al., arXiv:2306.02468 (42 spectra, no catastrophic outliers, mean offset 0.26); arXiv:2303.15431; arXiv:2409.05948 (red sources, with a known selection function). Photometric emission-line strengths tested against spectra: Martis et al., arXiv:2608.08203 ("no systematic offset, 0.23 dex scatter"); Navarro-Carrera et al., arXiv:2410.23249. Assumption sets tested with spectroscopic selection reweighted: Stoffers et al., arXiv:2610.37643 (1,365 JADES spectra, three history priors, two dust components). My two keyword queries were narrow and returned few hits; dedicated photo-z-versus-NIRSpec validation papers that I recall but did not retrieve are not cited here.

**Why a specialist expects it to fail.**
1. **The seal is hollow.** The spectra are already public and already discussed in the literature the agents were trained on. Sealing a prediction of a published number is not a blind test, and the proposed leakage control (before/after public date) is confounded with depth and target type.
2. **Spectroscopic samples are selected by the photometry.** Targets are chosen by photo-z and brightness and confirmed by strong lines. Outlier rates on such a sample are not population outlier rates; RUBIES is the exception because its selection is quantified.
3. **Circular calibration.** Prism spectra need slit-loss corrections and are commonly rescaled to the same photometry (DJA practice, from memory; verify). Continuum-dependent "truth" such as break strength and equivalent width is then partly the photometry again.
4. **The interesting quantities have no spectroscopic truth.** Stellar mass and star-formation history are not observed in a spectrum either; the file's own section 5 says priors dominate. What is gradeable (redshift, line fluxes) is what has been graded.

**Version that would make a specialist sit up.** A genuinely prospective test: publish hashed predictions for every catalogue source in the footprint of programmes whose NIRSpec data are still in their exclusive-access period, and grade when the data become public. Restrict claims to samples with a documented selection function, and report results as a map in colour space after reweighting by that selection.

**Decisive control.** Grade only on quantities that do not pass through photometric rescaling (redshift, line ratios within one grating), and include a deliberately misspecified assumption set that must lose.

**Verdict: ALREADY DONE** for redshifts (cited above); **NAIVE** in its sealing; the prospective version is **WORTH A PILOT** (first week: list programmes with unexpired exclusive periods and overlapping DJA photometry; if there are none of useful size, drop it).

---

### I5. What are the failed redshifts? (file rank 6)

**Prior art found.** Chan et al., arXiv:2605.12503: mined about 2 x 10^6 DESI DR1 ELG-targeted spectra and found 19,685 Lyman-alpha emitters that the pipeline "is not designed to detect", which "mostly have incorrect redshift estimations". That is a direct partial answer to "what are the failures". Anand et al., arXiv:2405.19288 (archetype method cuts catastrophic failures 10 to 30%); Yu et al., arXiv:2405.16657 (catastrophics 0.26%); Krolewski et al., arXiv:2405.17208; Dey et al., arXiv:2604.06143 (DESI-Deep pilot for photo-z training, the collaboration's own route to filling colour space). No clustering-redshift treatment of failures found (the one query was truncated after 6 of 60 hits; effectively not searched).

**Why a specialist expects it to fail.**
1. **The headline result is impossible by construction.** The unsampled 44% of colour space (arXiv:2309.13109) is faint galaxies DESI never targets. Failed DESI spectra come from inside DESI's narrow colour boxes. They cannot fill cells that received no fibres.
2. **The method is circular for its stated purpose.** A redshift inferred with a photometric prior cannot calibrate photometric redshifts.
3. **Stacking does not give a redshift distribution.** Co-adding spectra of unknown redshift in the observed frame smears every feature; it reveals instrument systematics, not N(z).
4. **The mundane answer is largely known.** For ELGs, failures are dominated by objects where [O II] is too weak or has left the spectrograph (z above about 1.6), plus the high-z emitters of arXiv:2605.12503 (the [O II] statement is from memory; the file itself could not verify the ELG failure fraction).

**Version that would make a specialist sit up.** Clustering redshifts: cross-correlate the positions of failed targets, in bins of colour and magnitude, with the successful spectroscopic samples to get N(z) of the failures with no spectral information at all. This matters for DESI's redshift-failure weights and for photometric ELG samples.

**Decisive control.** Run the identical clustering-redshift estimator on a random subset of successful targets with their redshifts hidden; it must recover their known N(z).

**Verdict: NAIVE as posed.** The clustering-redshift variant is a possible pilot after a proper search for DESI-internal work on it.

---

### I1. Grade the graders (file rank 7)

**Prior art found.** None specific to the fate of visually rejected candidates. The query returned one paper (arXiv:2306.02468: seven reviewers, no statement about rejected sources). For lenses, the controlled experiment exists (arXiv:2301.03670). Weak search.

**Why a specialist expects it to be uninteresting.**
1. **Rejected objects do not get slits.** NIRSpec masks were built from surviving candidate lists. The rejected set has spectra only by accident, so the comparison is biased toward finding nothing, and "nothing" is uninformative.
2. **Most of the 91 are artefacts** (spikes, edges, bad pixels) with no astrophysical redshift to measure.
3. **Numbers.** 13 confirmed of 88 retained; expect a handful, possibly zero, of the 91 with any spectrum. No rate can be quoted.
4. The "random positions" control does not address any of this.

**Version that would make a specialist sit up.** Treat vetting as a measurable step: inject synthetic high-z sources and real artefact cutouts into the vetting queue and measure the completeness and false-rejection rate of the visual step, for human graders or for an automated vetter trained to reproduce the published 91-of-185 decisions. A calibrated, reproducible replacement for the visual cut would be adopted. That is I2's missing ingredient, and belongs inside I2.

**Decisive control.** The automated vetter must reproduce the published accept/reject table on held-out objects and must have measured completeness on injected sources that it has never seen.

**Verdict: NAIVE as a standalone result.** Harmless as a two-day exercise in reading the DJA tables. Fold the useful version into I2.

---

### I3. Every published lens candidate against every public spectrum (file rank 8)

**Prior art found. This is being done from several directions.**
- Shu et al., arXiv:2505.16158: HSC candidates x DESI DR1, both redshifts for 27 of about 500.
- He et al., arXiv:2509.03858: 1,724 KiDS, HSC and DESI-LS lensed-quasar candidates x DESI DR1; 937 spectra of 677 systems; 2 confirmed, 12 likely, 8 new lenses.
- Karp et al., arXiv:2512.04275: the residual-spectrum method on 5,837,154 DESI LRG spectra, 4,110 candidates (3,887 new), 53% expected purity. This is the SLACS technique at DESI scale, i.e. exactly the proposed measurement, done.
- McArthur et al., arXiv:2511.02009: same for 812,118 quasar spectra.
- Alves de Oliveira et al., arXiv:2509.09798: more than 30,000 candidates consolidated and cross-matched with photometric and spectroscopic catalogues.
- Tata et al., arXiv:2604.02726: 473 of 579 Euclid Q1 candidates with grism redshifts, 57 DESI DR1 matches.
- DESI Strong Lens Foundry: arXiv:2509.18089, 2509.18086, 2509.18078.

**Why the stated result is unobtainable anyway.** A DESI fibre is 1.5 arcsec across and centred on the deflector. Imaging-selected lenses have Einstein radii of one to several arcsec, so the arcs fall outside the fibre. A missing second redshift is the expected outcome for a real lens. "Finder purity by grade" therefore cannot be measured this way: the test has high false-negative rate that depends on Einstein radius and seeing. That is why arXiv:2505.16158 got 27 from about 500. Spectroscopic selection works for SLACS-type systems because it selects Einstein radii comparable to the fibre.

**Version that would make a specialist sit up.** None from archival fibre spectra. Grism spectra (Euclid NISP) are the route, and arXiv:2604.02726 has started it.

**Verdict: ALREADY DONE.** N = 2 was right; V = 4 is too high because purity cannot be extracted.

---

## 3. Factual errors and unsupported statements in `extragalactic.md`

1. **I6, section 4 and section 6: "the only 20-year study has 190 quasars (arXiv:2201.02762)".** Wrong. arXiv:2508.12076 has 22-year light curves of 21,767 quasars; arXiv:2511.16615 has about 20 years for 4,037 Stripe 82 quasars.
2. **I6: "Gaia epoch photometry for all sources does not exist publicly until DR4, so that ingredient cannot have been used."** The inference is wrong. Gaia DR3 released light curves for AGN (arXiv:2512.17811 uses 872,228 of them; arXiv:2505.16884 uses 377,128), and arXiv:2511.16615 already combines Gaia with SDSS, PS1 and ZTF in Stripe 82.
3. **I6: "Catalogue query ... returned only arXiv:2012.12907"** was taken as near-absence of prior art. A slightly broader query (section 4, Q3) returns more than 34 papers including the two that pre-empt the idea.
4. **I4 and section 6: "every search is a discovery list built by eye with no completeness".** Overstated. arXiv:2402.18131 and arXiv:2609.03232 are automated; arXiv:2211.04478 quotes a rate from a defined hard-X-ray parent sample; arXiv:1706.07875 corrects for selection.
5. **I4: turn-on:turn-off "95:35 in one survey".** Correct for arXiv:2307.08289, but superseded by the same team's DR1 paper arXiv:2408.00402 (283:278), which the file's query hit list omits although it is the direct predecessor on the proposed data.
6. **C9: "almost nobody re-runs them".** Not supported by any citation in the file and contrary to routine practice (see I9). The file's examples are all sub-likelihood re-derivations.
7. **I5: "whether failures fill part of the 44% of colour space".** Not an error of citation but of logic: failures lie in targeted colour boxes; the unsampled cells are untargeted.
8. **I2 control: "reproduce ... 343,196 of 500,000".** Not a reproducible target without the input distribution; see I2.
9. **Section 1, Q3: "DES Y6 3x2pt ... 2.6 sigma from CMB in S8 (arXiv:2601.14559)".** The abstract sentences I retrieved give a 1.8 sigma full-parameter-space difference for 3x2pt and 2.8 sigma for the all-probe combination. A "2.6 sigma in S8" figure may be elsewhere in the abstract; **could not confirm**. Likewise **Q1: "3.0 to 3.2 sigma" for arXiv:2605.27221**: I retrieved 2.2 sigma and 3.0 sigma; the 3.2 **could not be confirmed**. Both should be re-read from the raw abstract.
10. **Gaia DR4 facts check out:** release 2 December 2026, 66 months (https://www.cosmos.esa.int/web/gaia/release); 25 July 2014 to 20 January 2020, `epoch_photometry` 121,845,163,512 rows, `vari_agn` 1,966,371, `qso_candidates` 5,370,820 (https://www.cosmos.esa.int/web/gaia/dr4). One oddity: the release page text returned to me also contained a sentence that individual epoch observations come "only with the final catalogue"; the DR4 content page lists the epoch table, so I take that sentence as stale, but it is unresolved.
11. Verified as cited: arXiv:2401.01933 (116; about 0.4%; 67/33; 0.025 vs 0.043), 2104.14225 (6 of 24,782), 2410.22671 (1.7% and 9.6%, lower limits), 2609.03232 (3.6% of 98,139 with the stated caveat), 2201.02762 (190), 2108.05389 (67), 2012.12907 (9,248; 15 years), 2505.16158, 2509.18089, 2606.21035, 2611.07027, 2510.24591, 2503.14738, 2511.07517, 2503.19441, 2602.10065, 2408.06153, 1804.10663, 2301.03670, 2604.07138.
12. **Not checked by me:** everything in sections 2e and 2f (release dates, JWST Cycle 5 statistics), the CEERS in-text numbers, and all section 5 claims.

## 4. Searches run

WebSearch (all refused, budget exhausted): six queries on changing-look completeness, DESI changing-look, long-baseline DRW, JWST UV luminosity function uniform reanalysis, DESI single-fibre lens search, Gaia DR4 date.

arXiv API (`export.arxiv.org/api/query`, sorted by submission date):
- Q1 `abs:"changing-look" AND (abs:"occurrence rate" OR abs:completeness OR abs:"selection function" OR abs:"selection effects" OR abs:"intrinsic rate")` : 28 hits, all read.
- Q2 `ti:"changing-look" AND (abs:DESI OR abs:"SDSS-V")` : 15 hits, all read.
- Q3 `(abs:quasar OR abs:quasars OR abs:AGN) AND abs:"damped random walk" AND (abs:baseline OR abs:"long-term" OR abs:Gaia)` : first 34 hits read, remainder truncated.
- Q4 `abs:JWST AND ti:"luminosity function" AND (public/homogeneous/uniform/"cosmic variance") AND (high-redshift terms)` : 8 hits.
- Q5 `abs:JWST AND ("UV luminosity function" OR "number densities") AND (completeness OR "selection function") AND (discrepancy/field-to-field/cosmic variance/homogeneous terms)` : 22 hits.
- Q6 `abs:DESI AND ("strong lens" variants) AND (spectroscopic OR spectra)` : first 17 of 27 read.
- Q7 `abs:NIRSpec AND "photometric redshift(s)" AND (outlier/confirmation/interloper/SED fitting) AND (accuracy/test/comparison/performance)` : 3 hits.
- Q8 `abs:JWST AND (photo-z / SED fitting terms in title) AND spectroscop* AND (reliab*/robust*/accura*/bias*)` : 12 hits.
- Q9 a third photometry-versus-spectroscopy query with "photometry alone"/"validate"/"recover" : 3 hits.
- Q10 `abs:DESI AND ("redshift failure(s)" OR "redshift success rate" OR "failed redshifts" ...)` : 9 hits.
- Q11 `(abs:DESI OR abs:eBOSS) AND "emission line galaxies" AND ("target selection" OR "visual inspection") AND (success/reliable/fraction)` : 5 hits.
- Q12 `abs:DESI AND (clustering redshifts / stacking terms) AND (fail*/no redshift/...)` : only 6 of 60 visible; effectively not searched.
- Q13 `abs:JWST AND "visual inspection" AND high-redshift AND spectroscopic AND (contamination/purity/...)` : 1 hit.
- Q14 `(changing-look OR changing-state) AND (BASS / extreme variability / tail / aperture / seeing)` : first 34 of 42 read.
- Q15 reproducibility + public likelihood + agent terms : 2 irrelevant hits.
- Q16 `abs:cosmological AND (agent terms) AND (reproduce/replicate/reanalysis/likelihood)` : 9 hits.
- Id fetches: three batches (30 ids) for verification.
- **Failed with HTTP 429, not run:** re-tests of periodic quasar candidates with ZTF/Gaia (two attempts; an earlier variant with wildcards returned zero hits and is not evidence).

Not done: ADS; full-text reading of any paper; citation-tree searches from the key papers (the most reliable way to find prior art, and the first thing to do before committing to I4 or I2).
