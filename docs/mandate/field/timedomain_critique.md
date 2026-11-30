> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a hostile review of the survey beside it. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Critique of `timedomain.md` sections 4 and 6 (inversions I1-I8)

Review date: 2026-11-29. Reviewer stance: skeptical specialist.

## 0. What this review could and could not do (read first)

**No literature search was executed.** The web-search tool returned "search budget used up" on every call in this session. The six queries I attempted, none of which ran:

1. `eROSITA X-ray properties of optically selected tidal disruption events ZTF sample upper limits eRASS detection fraction`
2. `systematic search for precursor emission before Type II supernovae ZTF forced photometry sample all core-collapse precursor rate upper limit`
3. `uniform reclassification of supernova spectra Transient Name Server WISeREP misclassification rate automated classifier audit`
4. `predicted astrometric microlensing signal Gaia epoch astrometry OGLE black hole candidate events event-by-event prediction DR4`
5. `search for gravitational waves associated with fast radio bursts CHIME O4 LVK coincidence GWTC-4 FRB`
6. `unassociated Fermi 4FGL sources eROSITA counterparts cross-match arXiv 2026`

I did not work around the limit (no ADS/arXiv listing search, no search engines through other tools). What I did instead: direct fetches of specific arXiv abstract pages and two official pages, to check the file's citations and the prior art I already knew by identifier. So the "already done?" answers below are a specialist's memory plus about 40 abstract checks, **not** a search. A real ADS pass on I1, I2 and I3 is still owed before any of them is called novel.

Tags: **[F]** fetched and read in this session (abstract page or official page, via a summarising fetch tool that paraphrases; numbers were returned by the tool, not read by eye in the PDF). **[M]** from memory, not verified this session; identifiers given with [M] may be wrong. **[J]** judgement.

Pages fetched [F]: arXiv 2308.13019, 2010.11196, 2107.02179, 2310.10018, 2404.02496, 2203.12038 (title/authors only; abstract truncated), 2203.17222, 2509.09741, 2606.14244, 2609.10705, 2603.03069, 2609.28951, 2601.09399, 2401.17295, 2408.13314, 2311.18627, 1712.03957, 2203.01461, 1710.06758, 2206.06121, 2109.12136, 2008.04921, 1609.02922, 2601.08286, 2106.06686, 2507.19594, 2009.01242, 2401.17305, 2501.04208, 2512.12480, 2111.08337, 2212.00201, 2303.06523, 2403.07975, 2510.20767, 2603.21791; https://erosita.mpe.mpg.de/dr2/ ; https://www.cosmos.esa.int/web/gaia/dr4 .

---

## 1. Factual errors and unsupported statements in the file

| # | Where | File says | What the source says | Status |
|---|---|---|---|---|
| E1 | C2, I1, section 6 | Ransome et al. found "25 misclassified" of 115 SNe IIn | Abstract: 28 misclassified, 87 retained as IIn (115 - 87 = 28). https://arxiv.org/abs/2107.02179 | Error [F] |
| E2 | C4, I2, section 6 | Guolo et al. "used the first three years of ZTF" | Abstract: 17 optically selected, X-ray-detected TDEs "discovered between 2014 and 2021", i.e. not ZTF-only and conditioned on X-ray detection; the >=40% is an estimate for the optical population, derivation not in the abstract. https://arxiv.org/abs/2308.13019 | Error in description [F] |
| E3 | 2.3, C4, I2, section 6 | eROSITA-DE DR2 "shipped catalogues and the upper-limit server"; "upper-limit server (DR1, and DR2 since July 2026)" | The DR2 landing page describes a "catalogue-only release" (eRASS:3 cumulative catalogues, 12 Dec 2019 to 16 Jun 2021, released 2026-07-31) and does not mention upper limits, sensitivity maps or light curves anywhere. The published upper-limit product is eRASS1 only (arXiv:2401.17305). https://erosita.mpe.mpg.de/dr2/ | Unsupported; probably wrong. A DR2 upper-limit server may exist on a sub-page I did not reach, but the file's own "start" step for I2 depends on it and it is not confirmed [F] |
| E4 | I6 | arXiv:2606.14244 is an "eRASS1 class-agnostic match, 16% of high-latitude and 5% of low-latitude unassociated sources matched" | 2606.14244 is the Fermi-LAT Collaboration paper "Exploring the nature of Galactic unassociated sources detected by the Fermi-LAT": unassociated sources at \|b\|<10 deg are 16% of 4FGL-DR4; soft Galactic unassociated sources may be a new class. No eROSITA cross-match in the abstract. https://arxiv.org/abs/2606.14244 | Error (wrong paper or misread extract) [F] |
| E5 | C10 | "a subthreshold BNS candidate in O4a was only pointed out by an external group" | arXiv:2509.09741 is by Niu, Haster, Creighton, Hanna, Sachdev, Magee, Messick, Tsukada et al., i.e. the GstLAL pipeline team, LVK members. The abstract calls GW231109_235456 a "previously sub-threshold candidate": it was already in the collaboration's candidate list. https://arxiv.org/abs/2509.09741 | Error [F for authors and abstract; LVK membership M] |
| E6 | C8 | "a baseband localisation paper supported" the FRB 20190425A / GW190425 association | The CHIME baseband host paper (Bhardwaj et al., arXiv:2310.10018) states it searched for GW counterparts for its four FRBs, including 20190425A, "and find[s] none". The file gives no citation for the supporting paper. https://arxiv.org/abs/2310.10018 | Unsupported; the paper I can identify says the opposite [F] |
| E7 | I5 prior art | "GWTC-2 x CHIME Catalog 1 (arXiv:2203.17222)" | 2203.17222 (Wang & Nitz) is 4-OGC x CHIME Catalog 1, 1 Apr to 1 Jul 2019. The file's own I8 describes it correctly. The collaboration search (LVK + CHIME/FRB, O3a, arXiv:2203.12038) is missing from the file altogether. | Minor error and an omission [F] |
| E8 | 2.2 | KMTNet AnomalyFinder cited as arXiv:2106.06686 and described as finding "45 planets hidden" | 2106.06686 is Paper II (Hwang et al.): 11 planets with q<2e-4, six new, five dips "missed in previous by-eye searches"; this supports "by-eye found 4 of 11" only. The 45 / one-third figure must rest on 2504.20155, which I did not fetch. Also, AnomalyFinder candidates are themselves reviewed by an operator [M], so it is not a human-free selection. | Citation imprecise [F]; human-review point [M] |
| E9 | Q2 | BTS "completeness 97% at <18 mag..." | These are spectroscopic classification completeness, not detection completeness. The file gets this right in C1 but not in Q2. https://arxiv.org/abs/2009.01242 | Ambiguity [F] |
| E10 | I4 | "`epoch_astrometry` (129.6 billion rows)" presented as the resource for microlensing events | Row count confirmed, but the DR4 content page says that table covers sources in the main astrometric processing, and crowded-field sources have a separate epoch table. Most microlensing events are in crowded fields. https://www.cosmos.esa.int/web/gaia/dr4 | Omission that matters for I4 [F] |
| E11 | 5.4 | "one such black hole has been measured", cited to the introduction of a ZTF paper | Primary sources are Sahu et al. 2022 and Lam et al. 2022 on OGLE-2011-BLG-0462 [M: arXiv:2201.13296, 2202.01903]. Cite those. | Weak sourcing |
| E12 | I2 rationale vs 2.4 | Swift detections exist only "because someone triggered Swift ... because it looked interesting" | The file's own section 2.4 says Swift accepts ~99% of ToO requests. Hammerstein et al. report Swift UV/X-ray follow-up for a uniformly selected ZTF-I sample of 30 (arXiv:2203.01461) [F]. Early-time Swift coverage of ZTF TDEs is close to complete [M]; the real bias is in how long monitoring continued. | Internal inconsistency |

Confirmed as stated [F]: CHIME Catalog 2 numbers (4,539 / 3,641 / 83; data to 15 Sep 2023); ATLAS100 (1,729; ~87% classified); Strotjohann et al. (196 SNe; 18 IIn + SN Ibn 2019uo); Zhai et al. (124 events; visual-inspection caveat); JoHantgen et al. (5.1M; 4 dippers; 15 EB candidates); Superphot+ (3,558; 82% / 72% inter-classifier agreement); Kaczmarek et al. 2609.10705 (322 +/- 70; 82 +/- 9); Gagliano et al. (40-130 per year); Zhu et al. and Cabrera et al. AGN-flare results; Moroianu et al. (2.8 sigma, 2.5 h delay); Magana Hernandez et al. (disfavoured); Mayer & Becker (eRASS:4, pulsar candidates); DR4 table counts (1,360 microlensing rows; 10,856 alerts; 25 Jul 2014 to 20 Jan 2020); eROSITA DR2 date and "catalogue-only".
Not confirmed by me: the 2 December 2026 DR4 date (the content page I fetched gives none); "only a few per cent" in 2609.28951 (the abstract summary returned only the 15% figure); "~70,000 images" in Strotjohann et al.

---

## 2. The eight experiments

### I1. Classification audit plus sealed photometric forecasts. Verdict: (a) NAIVE as written; (b) WORTH A PILOT

**Already done?** Not archive-wide as far as I know, and I could not search. The known pieces: sample-level re-classification by experts with multi-epoch data, e.g. the LOSS volume-limited sample, all 180 objects re-examined (Shivvers et al., arXiv:1609.02922 [F]); stripped-envelope re-typing (Modjaz et al. 2014; Williamson, Modjaz & Bianco 2019 [M]); SNe IIn (Ransome et al. [F]); ATLAS100 [F]. Retrospective photometric typing of unclassified samples: SuperRAENN on 2,315 PS1-MDS light curves (arXiv:2008.04921 [F]), Superphot+ [F]. Real-time broker classifiers (ALeRCE, Fink, NEEDLE, ParSNIP) exist [M]. I know of no public, pre-sealed, proper-scoring-rule scorecard of any of them against later spectra [M, J].

**Why a specialist expects (a) to fail.**
- There is no ground truth. Three classifiers disagreeing on a low-resolution, low-S/N, host-contaminated single-epoch spectrum measures the information content of the spectrum, not label noise. Calling the disagreement matrix a "label-noise rate" is a category error.
- The classifiers are not independent. SNID, Superfit/NGSF and DASH share template libraries; SNIascore and CCSNscore were trained on BTS labels assigned by the same people with the same template tools [M]. Agreement is partly circular; disagreement is partly resolution and phase coverage.
- The proposed answer key is not recoverable from the input. Ransome et al. reclassified using multi-component H-alpha profile fits across the available spectra [F]; IIb vs Ib, IIn vs flash-ionised II, Ic vs late-phase Ia are phase-dependent calls that changed because later epochs arrived. A pipeline run on the single classification spectrum should not recover them, and failing to do so says nothing about the pipeline.
- Data hygiene: many TNS classifications have no usable public spectrum attached; WISeREP spectra are heterogeneous in flux calibration, telluric and host subtraction [M].

**Why (b) is easy to do badly.** A magnitude-limited sample is roughly 70% SNe Ia [M]. "Ia for everything, redshift from the host" is a strong baseline; a forecast that does not beat it, and the existing broker outputs, on a proper scoring rule is worthless. Graded objects are the ones somebody chose to observe, so calibration on them does not transfer to the unobserved majority. The file acknowledges this but offers only a bright/faint split, which does not fix it.

**Version that would make a specialist sit up.**
- For (a): drop the classifier matrix. Use objects with two or more independent classification spectra from different groups or instruments, and objects re-typed in later literature, to measure empirical inter-observer disagreement per subtype as a function of phase and S/N. Then propagate that confusion matrix into one published number (the IIn or Ibn fraction in BTS or ATLAS100) and show whether it moves outside its quoted error.
- For (b): sealed, timestamped forecasts scored against the base-rate baseline and against the brokers' own archived probabilities, graded only on samples whose spectroscopic selection is known: BTS at m<18.5 (93% spectroscopically complete [F]) and ATLAS100. That turns a biased grading set into an almost complete one.
- Decisive control: the base-rate-plus-host baseline, on the near-complete sample. If the forecast does not beat it for non-Ia classes, stop.

**First week:** pull TNS objects with two or more classification reports; tabulate type agreement by reporting group and phase (no classifier needed). In parallel, score ALeRCE's stored light-curve classifier probabilities for 2024-2025 BTS objects against final BTS types versus the baseline. If brokers already beat the baseline with good calibration, (b) is redundant; if not, that is a publishable negative with one week of work.

### I2. X-ray non-detection census of optical nuclear transients. Verdict: NAIVE as written (a narrow late-time pilot survives)

**Already done?** Not searched. Known: Guolo et al. (17 X-ray-detected optical TDEs, 2014-2021 [F]); Hammerstein et al. (30 ZTF-I TDEs with Swift, X-ray bright/faint split [F]); X-ray-selected eROSITA samples, e.g. eRO-ExTra (304 transients, eRASS1-2 [F]) and the eROSITA-RU sample (52 TDEs, eRASS1-5, ~93% of gold objects X-ray brighter than optical, delayed X-ray peaks common [F]). I do not know of a published eROSITA census at optical-TDE positions, and could not check. Both eROSITA consortia hold eRASS1-5 and have the optical lists; assume it exists internally.

**Why it fails as written.**
- The data are probably not there (E3). DR2 is catalogue-only and cumulative: no per-epoch limits for eRASS2-3, no event files to make them. The public untriggered X-ray epoch at arbitrary positions is eRASS1 (Dec 2019 to Jun 2020), one snapshot, half the sky.
- Depth. eRASS1 point-source sensitivity is of order 5e-14 erg/cm2/s in 0.2-2.3 keV [M]. At z = 0.1 that is L ~ 1e42 erg/s, exactly the threshold of the claim being tested, and the median ZTF TDE is near z ~ 0.1 [M]. Half the sample gets limits that cannot distinguish loud from quiet.
- Spectral model. The served limits assume an absorbed power law, Gamma = 2, N_H = 3e20 [F]. TDE X-ray spectra are thermal with kT ~ 50-100 eV [M]; the counts-to-flux conversion and the absorption correction then depend steeply on Galactic N_H and differ from the served numbers by factors of several. Limits must be rebuilt from the counts/background/exposure tables (the paper says these are provided [F]). A census that uses the served fluxes is wrong by construction.
- Sample size. Optical TDEs that peaked before mid-2020 in the western Galactic half: a few tens [M, J], each with one epoch at a random phase. A censored luminosity function against time since peak from that is noise.
- The premise is weak (E12). Early Swift coverage of ZTF TDEs is nearly complete; LSXPS limits exist only where Swift pointed, which is the triggered data the proposal claims to avoid.
- "BTS nuclear transients" are dominated by AGN flares and nuclear SNe; X-ray detections there measure AGN contamination.

**Version that would make a specialist sit up.** Late-time, untriggered: for optical TDEs that peaked before about 2018 (ASAS-SN, PTF/iPTF, PS1, early ZTF), eRASS1 gives a blind snapshot at 2-10 years post-peak, when Swift had long stopped looking. The live questions are delayed X-ray brightening (seen in X-ray-selected samples [F]) and late-time disk emission [M]. A detection fraction at >2 yr from untriggered data, with limits recomputed for a 50-100 eV blackbody at each line of sight, compared with the same measurement on control galaxies, is a real if small result.
**Decisive control:** inactive galaxies matched in redshift, stellar mass and host type (including post-starburst hosts), queried identically; without it any detection is an AGN.

**First week (pilot only):** list pre-2019 optical TDEs at l = 180-360 deg; pull eRASS1 counts tables; recompute limits with a thermal model; count detections against the matched control set. If fewer than ~15 objects have L limits below 1e42 erg/s, stop.

### I3. All-type, multi-survey precursor rate for nearby SNe. Verdict: WORTH A PILOT (restricted to D < ~40 Mpc)

**Already done?** Not searched. Known: interacting SNe in ZTF (Strotjohann et al. [F]); LBT monitoring of four SN II-P/L progenitors, extended outbursts after oxygen ignition in <37% at 90% confidence (Johnson, Kochanek & Adams, arXiv:1712.03957 [F]); SN 2020tlf, a ~130 day precursor before an SN II (arXiv:2109.12136 [F]); deep single-object limits for SN 2023ixf [M]; an LSST forecast paper that explicitly models template contamination (arXiv:2408.13314 [F]). A ZTF all-type version from the Weizmann group is the obvious follow-up to Strotjohann et al.; I do not know that it is published and could not check.

**Why the naive version is uninteresting.**
- Depth versus physics. The one well-observed red-supergiant precursor (2020tlf) was about M ~ -11.5 at ~37 Mpc [M]; 2023ixf showed nothing to much fainter limits [M]. ATLAS reaches ~19.5 mag per night and perhaps 21 in monthly bins [M]; at 100 Mpc (distance modulus 35) that is M ~ -14. ZTF stacks to ~22 give M ~ -13 at 100 Mpc. A "limit" for SNe II at M = -13 to -14 is an answer nobody doubted: nobody expects red supergiants to have IIn-class outbursts. Most of the 1,729 ATLAS100 objects sit near the outer edge of the volume and contribute nothing at the luminosities where the question lives.
- Systematics dominate stacked forced photometry on galaxies: reference images containing SN or precursor light, baseline offsets that change with reference rebuilds, host-nucleus subtraction residuals, correlated errors across nights, chip-edge and gap effects. Strotjohann et al. and ATClean spend most of their length on this. Gagliano et al. show template contamination alone changes yields [F].
- "Joint detection statistic across surveys" hides different filters, pixel scales (ATLAS ~1.9 arcsec, ASAS-SN ~8 arcsec [M]) and reference epochs. ASAS-SN is useless for this beyond ~10 Mpc.
- Explosion epochs are uncertain by days to weeks for many objects, which smears "the last three months".

**Version that would make a specialist sit up.** Restrict to SNe II within ~40 Mpc with ZTF plus ATLAS plus Pan-STARRS coverage (order 100 objects [J]). Report the fraction with precursors brighter than M = -11 (and -12) lasting >30 days in the final year, with image- or light-curve-level injection. Then set that against the fraction of SNe II showing early flash-ionisation or dense confined CSM (several tens of per cent [M]). If 2020tlf-like precursors occur in <5% while dense CSM is seen in >30%, the CSM is not built by luminous outbursts, which is a direct constraint on wave-heating models. That comparison, not "a rate for all types", is the paper.
**Decisive control:** injections into the same light curves, plus forced photometry at positions in the same hosts at matched surface brightness and galactocentric radius, plus SNe Ia treated identically. The false-positive rate must match the injection prediction before any SN II number is quoted. Recovering the 19 Strotjohann precursors is necessary, not sufficient.

**First week:** take ATLAS100 SNe II with D < 40 Mpc; request ZTF and ATLAS forced photometry for 20 of them and 20 SNe Ia; build the baseline-correction and binning pipeline; reproduce three published precursors (e.g. 2019uo and two IIn) and the 2020tlf detection if PS1/YSE data are obtainable; measure the 50% recovery magnitude as a function of distance. If the 50% depth at 40 Mpc is brighter than M = -12, the project cannot answer the interesting question and should stop.

### I4. Sealed astrometric-microlensing forecasts before Gaia DR4. Verdict: WORTH A PILOT only as a 48-hour, 10-20 event exercise; scientifically thin

**Already done?** The population forecast exists (Kaczmarek, Sweeney, Wyrzykowski & Bastian, arXiv:2609.10705: mock DR4 survey, 322 +/- 70 events above precision thresholds, public mock data and toolkit [F]). The same group has published per-event photometric lens-mass posteriors for Gaia alerts (e.g. Gaia18cbf, t_E ~ 490 d, most probable mass 2.65 Msun from Galactic priors, arXiv:2111.08337 [F]) and, from memory, per-event astrometric expectations for a few bright events (Rybicki et al. 2018 on Gaia plus OGLE mass accuracy; Gaia19bld; Jablonska et al. on OGLE dark-lens candidates) [M, identifiers not verified]. Those authors are in DPAC, have seen the astrometry, and a DPAC DR4 microlensing paper is listed. Event-level sealed forecasts by an outsider: I know of none.

**Why a specialist shrugs.**
- The Einstein radius is not observable from a light curve. A forecast of deflection amplitude is t_E times a Galactic-model prior on relative proper motion; grading it grades the Galactic model, which Kaczmarek et al. already did at population level.
- Signal versus noise. Peak centroid shift is theta_E / sqrt(8), about 0.35 theta_E; for typical bulge events that is 0.1-0.3 mas [M]. Gaia per-transit along-scan precision is roughly 0.2-0.3 mas at G ~ 15 and worse than 1 mas at G ~ 18 [M]. Nearly every event forecasts "null", and "predicted nulls are as informative" is not true when the null is forced by noise.
- Crowding (E10). Crowded-field sources are in a separate epoch table with their own processing; blending by neighbours is the dominant astrometric systematic, as the OGLE-2011-BLG-0462 mass dispute showed with HST [M].
- Baseline. Events must peak inside Jul 2014 to Jan 2020; KMTNet and OGLE-IV bulge events are mostly too faint. The usable list is the long, bright, mostly disk events from Gaia alerts, i.e. the ones the DPAC group already modelled.
- Calendar. It is 29 November. A forecast pipeline built in three days will have errors, and a sealed wrong forecast caused by a bug is not informative.

**Version that would make a specialist sit up.** Forecast what the photometry does determine: the direction of the lens-source relative motion from the microlensing-parallax vector, and which of the degenerate parallax solutions (sign of u0, ecliptic degeneracy) is correct. Astrometry breaks that degeneracy; a sealed statement "solution A, shift along position angle X +/- Y" for each of the 10-20 brightest long events with measured parallax is prior-light and checkable. Add theta_E posteriors as a secondary, explicitly prior-driven forecast.
**Decisive control:** the same forecast for bright long-timescale non-microlensing variables or for events with t_E < 20 d, where the astrometric answer must be zero, graded with the published DR4 epoch uncertainties rather than assumed ones.

**First 48 hours:** pick Gaia DR3 microlensing-table and Gaia-alert events with G_baseline < 16.5 and t_E > 60 d that have published parallax fits; write down both degenerate solutions with probabilities and predicted shift direction and amplitude; hash and timestamp. Do not attempt all OGLE/KMTNet events.

### I5. Pre-registered re-test of GW x FRB coincidence on O4a x CHIME Catalog 2. Verdict: ALREADY DONE in every form that has data; the proposed new test is empty (NAIVE)

**Already done.** Wang & Nitz (arXiv:2203.17222 [F]): 4-OGC x CHIME Catalog 1 over 1 Apr to 1 Jul 2019, the window containing GW190425 itself; most significant coincidence consistent with null; at most ~0.01-1% of FRBs from binary neutron star mergers. LVK + CHIME/FRB O3a search (arXiv:2203.12038 [F, title and authors only]). The specific claim was re-examined on the GW side (arXiv:2404.02496 [F]) and the host paper reports no GW counterpart (arXiv:2310.10018 [F]). The AGN-flare analogue has been redone twice on GWTC-4.0 [F].

**Why the O4a version is uninteresting.** Catalog 2 ends 15 Sep 2023 [F]; O4a began 24 May 2023 [M]. The overlap is under four months. The claim under test is a neutron-star merger followed by an FRB; GWTC-4.0 has no confident binary neutron star in that window (the one O4a candidate under discussion, GW231109_235456, is in November 2023, after Catalog 2 ends [F]). Running a BBH x FRB coincidence on four months is a null with no power; pre-registering it does not help. The physics also argues against the original claim (radio propagation through merger ejecta at 2.5 h; GW inclination) [M], so the prior is low.

**What would matter.** A sealed protocol deposited now and run once on the O4b-c catalogue (Apr 2024 to Nov 2025) against the next CHIME catalogue, restricted to neutron-star-bearing events. Neither data set is public. Nothing to do this year except write the protocol. **Decisive control** when it is run: time-slides plus an injected population at the Wang & Nitz upper-limit rate, to show the test has power.

### I6. Counterparts for unassociated Fermi sources with eROSITA DR2. Verdict: ALREADY DONE with deeper data

**Already done.** Mayer & Becker (arXiv:2401.17295 [F]) cross-matched ~2,600 unassociated 4FGL sources with eRASS:4 (four surveys), ~900 candidate X-ray counterparts, 30-40 pulsars predicted among the top 200. Public DR2 is eRASS:3, i.e. shallower than the published internal analysis. The Fermi-LAT Collaboration has just published its own study of the Galactic unassociated population (arXiv:2606.14244 [F]). Swift-XRT campaigns on unassociated sources and machine-learning classification have run for a decade [M]. The paper the file cites as the "class-agnostic eRASS1 match" is not that paper (E4), so the file's nearest-prior-art statement is unverified.

**Why uninteresting.** A 4FGL error ellipse of several arcminutes contains several eROSITA sources at DR2 depth; an X-ray match does not identify anything. Identification requires pulsations (radio or gamma-ray blind search) or an orbital period, which are instrument- and compute-limited.

**What would make a specialist sit up.** Not eROSITA. After Gaia DR4: periodic optical variables with P < 1 d and heated-companion colours, or single-lined binaries with unseen ~1.4 Msun companions, inside unassociated ellipses (redback and black-widow candidates), delivered as ephemerides that make a gamma-ray pulsation search tractable. This space is crowded (TRAPUM, ZTF and Gaia DR3 spider searches [M]) and I could not search it. **Decisive control:** identical search in ellipses shifted by a few degrees at the same Galactic latitude.

### I7. Remove the human from one selection function. Verdict: WORTH A PILOT only if the product is an occurrence rate, not a "what the human missed" count

**Already done?** As a method, long ago and better: Kepler DR25 Robovetter, fully automated vetting with measured completeness and reliability (arXiv:1710.06758 [F]); OGLE-IV microlensing optical depth and rate work with automated selection and image-level injections, including the Galactic plane away from the bulge (Mroz et al. 2017-2020 [M]); KMTNet AnomalyFinder [F]; BTSbot [M]. For the two named targets specifically, I know of no scripted redo; not searched.

**Why uninteresting as framed.** "Humans missed N" is a methods footnote unless a physical number changes. For ASAS-SN at 13 < g < 14 the eye is rejecting saturation, blending in 8-arcsec pixels and camera-change offsets; a script that removes the eye must model those or it drowns in false positives, and the injection must be done into light curves with those artefacts, not into white noise. For ZTF microlensing, OGLE has already measured Galactic-plane optical depth rigorously [M], so a ZTF redo is a cross-check, not a first.

**Version that would make a specialist sit up.** The first occurrence rate, with a selection function, of deep long dimming events (disk and ring occultations, Boyajian-like dips) per FGK dwarf and per giant, from a fully scripted ASAS-SN search with injection-recovery. JoHantgen et al. give a list of 4 + 12 objects [F] and no rate. A rate turns anecdotes into a population.
**Decisive control:** recover the published sample blind, and show the script's false-positive rate on time-reversed or flux-inverted light curves (brightenings of the same shape should not occur).

**First week:** obtain Sky Patrol v2 light curves for a 100,000-star random subset at 13 < g < 14 (check bulk-access terms first; the file could not reach the service); inject dips of 0.3-1 mag and 10-300 d; build cuts until the false-positive rate on inverted light curves is under one per 100,000; confirm the known dippers in the subset are recovered.

### I8. Independent compact-binary search of O4a strain. Verdict: NAIVE for this project (agree with the file)

Independent catalogues are an established activity of expert groups (4-OGC, used in arXiv:2203.17222 [F]; the IAS pipelines; machine-learning searches [M]); the collaboration's own pipeline teams publish targeted sub-threshold re-analyses (arXiv:2509.09741 [F]). Waveform systematics, glitch handling and background estimation are years of accumulated craft, and compute is large. I could not check whether an independent O4a catalogue is already out. The file's stated motivation (an "external group" found what LVK missed) is wrong (E5). No version of this is a sensible first target.

---

## 3. Overall

- The file's ranking formula rewards "not already done" on the strength of single-pass searches, and I could not improve on that here because no search ran. Treat every novelty claim (the file's and mine) as unestablished until an ADS full-text search is done for I1, I2, I3 and I7.
- My order: I3 restricted to < 40 Mpc; I1(b) scored on near-complete samples; I7 as a dipper occurrence rate; I4 as a 48-hour direction/degeneracy forecast; I2 only as the late-time pilot; I6, I5, I8 not worth starting.
- The common weakness of the top three as written is the same: each proposes maximal sample size (every spectrum, every TDE, all 1,729 transients) where the constraint is depth or ground truth. The specialist version of each is a smaller sample where the measurement actually reaches the physics, plus one control that can return "no".
- I2's "start" step should not be run until E3 is resolved by reading the DR2 documentation directly.
