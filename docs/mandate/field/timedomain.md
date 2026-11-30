> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a survey of one area of astrophysics. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Time domain, transients and compact objects: where labour, not photons, sets the limits

Research date: 2026-11-29. Method: web search and page fetches in this session only.

Evidence tags used throughout:

- **[V]** read in this session (arXiv abstract/full text, official page, or a search-result extract quoting the source). Where only a search extract was seen, not the full paper, it says "(extract)".
- **[J]** my judgement, not an established result.
- **[NV]** stated from background knowledge and not verified this session; also collected in section 7.

Short verdict on the astronomer's six patterns, for this area:

| Pattern claimed | Holds here? | Evidence |
|---|---|---|
| Completeness simulations redone by hand, never shared | Partly. The big collaborations do injections once and (increasingly) publish them (CHIME, LVK). Optical transient samples mostly do not: selection includes human scanning that cannot be simulated. | CHIME injection system arXiv:2206.14079 [V]; ZTF microlensing arXiv:2311.18627 [V]; BTS arXiv:2401.15167 [V] |
| Sparse/low-count objects ignored | Yes, strongly. ~90% or more of reported transients never get a spectrum and drop out of population work. | arXiv:2004.03511 [V]; arXiv:2609.28951 [V] |
| Automatically produced archive products go unused | Mixed. X-ray archives are heavily used (XMM ~60% fully archival papers). Upper-limit servers and forced-photometry services exist but are used object by object, not at population scale. | arXiv:2402.12818 (extract) [V]; arXiv:2401.17305 [V] |
| Heterogeneous data avoided | Yes. Single-survey samples are the norm; cross-calibration is the known weak point and a recalibration moved a headline cosmology result. | arXiv:2511.07517 [V] |
| Time by committee at ~1 in 13 | Not the main bottleneck here. Swift accepts ~99% of ToO requests. The scarce resource is classification spectroscopy and human vetting time. | arXiv:2608.04220 (extract) [V] |
| Everything takes years | Yes. Survey-end to catalogue lags of 1.5 to 8 years are routine (section 2). | several, section 2 |

---

## 1. MAP: central open questions and their measurement chains

The Astro2020 decadal survey named "New Windows on the Dynamic Universe" the priority area under "New Messengers and New Physics", and a space time-domain and multi-messenger programme the top sustaining activity in space ([NASA PhysCOS TDAMM page](https://pcos.gsfc.nasa.gov/sigs/tdamm-sig.php), [arXiv:2402.06743](https://arxiv.org/abs/2402.06743)) [V, extracts]. Its Panel on Compact Objects and Energetic Phenomena organised around four questions: B-Q1 mass and spin distributions of neutron stars and stellar black holes; B-Q2 what powers the diversity of explosive phenomena; B-Q3 jets; B-Q4 seeding and growth of supermassive black holes ([Astro2020 Appendix B](https://www.nationalacademies.org/read/26141/chapter/12)) [V for Q1, Q2 wording from extracts; Q3, Q4 paraphrased by a secondary source]. I use those four plus the questions the area's own recent papers pose.

**Q1. What are the mass and spin distributions of stellar black holes and neutron stars, and which formation channels make them?** (B-Q1)
Chain A (GW): strain h(t) -> calibration and noise subtraction -> matched-filter searches (several pipelines) -> p_astro and false-alarm rate -> glitch mitigation -> Bayesian parameter estimation per event -> hierarchical population inference corrected with an injection-measured selection function. GWTC-4.0 added 128 candidates with p_astro >= 0.5 (218 total), 86 with FAR < 1/yr get full parameter estimation ([arXiv:2508.18082](https://arxiv.org/abs/2508.18082)) [V].
Chain B (dormant BHs): Gaia astrometry/RVs -> orbit fit -> spectroscopic confirmation -> exclusion of luminous-companion impostors. Gaia BH3 (33 Msun) came from pre-release DR4 astrometry ([arXiv:2404.10486](https://arxiv.org/abs/2404.10486)) [V].
Chain C (isolated BHs): microlensing light curve -> long-timescale selection -> astrometric deflection (HST, Gaia) -> lens mass.

**Q2. What powers the diversity of explosive transients, and how do the classes map to progenitors?** (B-Q2)
Chain: difference imaging -> alerts -> real/bogus -> broker filters -> human scanning -> spectroscopic classification -> light-curve/spectral modelling -> rates with a survey efficiency correction -> host/environment statistics. BTS is the reference magnitude-limited sample: completeness 97% at <18 mag, 93% at <18.5, 75% at <19 ([arXiv:2009.01242](https://arxiv.org/abs/2009.01242)) [V].

**Q3. How do massive stars behave in their last years (precursors, eruptive mass loss), and which core collapses fail?**
Chain: SN discovery -> forced photometry on pre-explosion images -> binning/stacking -> false-positive control -> precursor rate per class. Reference result: month-long outbursts brighter than -13 mag before 25% (5-69%) of SNe IIn in the last three months, from ~70,000 pre-explosion images of 196 events ([arXiv:2010.11196](https://arxiv.org/abs/2010.11196)) [V, extract].

**Q4. What are the rate, luminosity function and emission mechanism of tidal disruption events, and what do they say about the black hole mass function?** (B-Q4 adjacent)
Chain: nuclear transient filter -> visual vetting -> spectrum -> UV/X-ray follow-up (Swift) -> rate via effective volume. Yao et al.: 890,266 sources after basic cuts -> 1,390 -> 174 -> 90 (with visual exclusion) -> 55 -> 33 TDEs ([arXiv:2303.06523](https://arxiv.org/abs/2303.06523), section 2.2) [V].

**Q5. Where are the r-process elements made; what is the kilonova rate and diversity; what is the neutron star equation of state?**
Chain: GW alert + sky map -> tiling by wide-field telescopes -> candidate vetting -> spectroscopy -> kilonova modelling. O3 and O4a produced no confirmed counterpart to a BNS or NSBH merger ([arXiv:2506.22626](https://arxiv.org/abs/2506.22626)) [V, extract].

**Q6. What are fast radio bursts, are repeaters and one-off sources the same population, and can FRBs be used as cosmological probes?**
Chain: beamformed intensity -> dedispersion search -> RFI rejection -> burst fitting -> localisation -> host association -> population inference using injections. CHIME/FRB Catalog 2: 4,539 bursts, 3,641 sources, 83 repeaters, O(10 arcmin) localisations ([arXiv:2601.09399](https://arxiv.org/abs/2601.09399)) [V].

**Q7. Are multi-messenger coincidences real (neutrino-TDE, GW-AGN flare, GW-FRB, GW-GRB)?**
Chain: two catalogues with very different localisation -> spatial/temporal coincidence -> chance probability with trials factor -> physical plausibility check. This chain is short on photons and long on statistics; see section 3, convention 8.

**Q8. Is dark energy evolving (SN Ia Hubble diagram)?**
Chain: light curves from several surveys -> cross-calibration to a common photometric system -> light-curve standardisation -> photometric classification -> bias correction by simulation -> cosmology. DES-SN5YR: 1,635 DES photometric SNe + 194 low-z from CfA3/CfA4/CSP/Foundation ([arXiv:2401.02945](https://arxiv.org/abs/2401.02945)) [V, extract].

**Q9. What are the unidentified high-energy sources and the new periodic radio transients?**
About one third of 4FGL-DR4 gamma-ray sources are unassociated ([arXiv:2307.12546](https://arxiv.org/abs/2307.12546); Ballet slides) [V, extract]. About 12-13 long-period radio transients are known and no model explains them ([arXiv:2601.10393](https://arxiv.org/abs/2601.10393)) [V].
Chain: catalogue source -> multiwavelength counterpart search inside a large error region -> timing/spectroscopy -> identification.

**Q10. What is the Galactic rate of novae, microlensing events and rare stellar dimming events?**
Chain: all-sky photometry -> candidate selection -> visual vetting -> efficiency model with dust. Nova rate estimates disagree by method: 26 +/- 5 /yr (ASAS-SN + Gaia, [arXiv:2206.14132](https://arxiv.org/abs/2206.14132)) versus 43.7 (+19.5, -8.7) /yr (Palomar Gattini-IR, [arXiv:2101.04045](https://arxiv.org/abs/2101.04045)) [V, extracts].

---

## 2. WHERE THE TIME GOES

### 2.1 Classification spectroscopy (instrument-limited, then attention-limited)

- Only about a tenth of transients reported to TNS in 2019 were spectrally classified; Kulkarni expected the gap to worsen by a factor of 20 or more with LSST ([arXiv:2004.03511](https://arxiv.org/abs/2004.03511)) [V].
- A September 2026 paper puts it at "only a few per cent" having spectra, and finds a DESI spectroscopic host for 15% of ~1.2e5 TNS reports from 2020-2024 ([arXiv:2609.28951](https://arxiv.org/abs/2609.28951)) [V].
- Even inside 100 Mpc, ATLAS100 has ~87% spectroscopic classification of 1,729 transients, so roughly 13% of the nearest events are unclassified (the 13% is my subtraction) ([arXiv:2603.03069](https://arxiv.org/abs/2603.03069)) [V].
- Rubin issued ~800,000 alerts on its first alert night (24 Feb 2026) with a design target near 7 million per night; LSST survey operations began 29 June 2026 ([Rubin first alerts](https://rubinobservatory.org/news/first-alerts), [Rubin community update](https://community.lsst.org/t/2026-07-10-early-operations-update-start-of-lsst/12280)) [V, extracts].

Limit type: photons (spectrograph time on faint targets) for the faint end; convention and attention for the bright end, where spectra exist but are classified once, by one group, with one tool.

### 2.2 Human scanning inside the selection function (attention-limited)

- BTS: "a few hundred" alerts pass the filter per night and human scanners save 5-15 per night; BTSbot was built because Rubin's rate will exceed human scanning capacity ([arXiv:1910.12973](https://arxiv.org/abs/1910.12973), [arXiv:2401.15167](https://arxiv.org/abs/2401.15167)) [V, extracts].
- TDEs: light curves "visually examined" and 8 objects excluded at step 6 of the Yao et al. funnel ([arXiv:2303.06523](https://arxiv.org/abs/2303.06523)) [V].
- ZTF kilonova search: >11,200 candidates -> 24 pass cuts -> zero after "thorough vetting" ([arXiv:2008.00008](https://arxiv.org/abs/2008.00008)) [V, extract].
- ZTF microlensing (five years): 124 high-confidence events; the authors note visual inspection was part of building the sample, "which requires some caution in the rate calculations" ([arXiv:2311.18627](https://arxiv.org/abs/2311.18627)) [V, extract].
- ASAS-SN dippers: 5.1 million light curves searched, visual inspection to reject false positives, 4 new dippers and 15 eclipsing-binary candidates ([arXiv:2507.19594](https://arxiv.org/abs/2507.19594)) [V, extract].
- Microlensing planets: KMTNet's algorithmic AnomalyFinder found 45 planets hidden in data already searched by eye, about a third of all microlensing planets from 2016-2022; for the lowest mass ratios, by-eye searches found 4 of 11 ([arXiv:2106.06686](https://arxiv.org/abs/2106.06686), [arXiv:2504.20155](https://arxiv.org/abs/2504.20155)) [V, extracts]. This is the cleanest measurement I found of what human attention misses in time-domain data.

### 2.3 Survey-end to public catalogue lags (labour and collaboration process)

| Product | Data end | Public | Lag | Source |
|---|---|---|---|---|
| GWTC-4.0 (O4a) | Jan 2024 | Aug 2025 | ~19 months | [arXiv:2508.18082](https://arxiv.org/abs/2508.18082) [V] |
| CHIME/FRB Catalog 2 | Sep 2023 | Jan 2026 | ~28 months | [arXiv:2601.09399](https://arxiv.org/abs/2601.09399) [V] |
| eROSITA-DE DR2 (eRASS1-3) | Jun 2021 | 31 Jul 2026 | ~5 years | [eROSITA DR2](https://erosita.mpe.mpg.de/dr2/) [V] |
| ZTF SN Ia DR2 | Dec 2020 | Feb 2025 (A&A) | ~4 years, and explicitly not yet usable for cosmology | [A&A 694, A1](https://www.aanda.org/10.1051/0004-6361/202450388) [V, extract] |
| KMTNet 2016 subprime planet sample | 2016 season | Jan 2024 | ~7-8 years | [arXiv:2401.04256](https://arxiv.org/abs/2401.04256) [V] |
| Gaia DR4 | Jan 2020 | 2 Dec 2026 | ~7 years | [Gaia DR4 content](https://www.cosmos.esa.int/web/gaia/dr4), [Gaia news](https://www.cosmos.esa.int/web/gaia/news-2026) [V] |

DR2 of eROSITA-DE shipped catalogues and the upper-limit server but no event lists or processing software, unlike DR1 ([eROSITA DR2](https://erosita.mpe.mpg.de/dr2/)) [V, extract]. [J] Some of these lags are deliberate proprietary periods and validation, not pure labour shortage; an outside analyst cannot shorten them, only use the products faster once out.

### 2.4 Things that are NOT the bottleneck here

- X-ray ToO access: Swift received 1,825 ToO requests in 2024 and 2,141 in 2025 with ~99% acceptance over the mission ([arXiv:2608.04220](https://arxiv.org/abs/2608.04220)) [V from search extract; the abstract page alone does not carry the numbers].
- Archive use: fully archival papers reach ~60% of XMM-Newton output and archival-or-partly-archival exceeds 80% ([arXiv:2402.12818](https://arxiv.org/abs/2402.12818)); purely archival Chandra papers passed 0.5 in 2018 ([CXC newsletter](https://cxc.harvard.edu/newsletters/news_35/article13.html)) [V, extracts]. The "archives go unused" claim does not transfer to X-ray astronomy.
- Selection functions in the large collaborations: CHIME injected ~85,000 synthetic bursts for Catalog 1 ([arXiv:2206.14079](https://arxiv.org/abs/2206.14079)) and an injection-based four-dimensional selection function exists for Catalog 2 ([arXiv:2606.26334](https://arxiv.org/abs/2606.26334)) [V, extracts].

### 2.5 Data-quality triage in GW (attention + compute)

Of the 86 O4a events that got parameter estimation, 44 had non-Gaussian transient artefacts nearby, handled case by case with BayesWave subtraction or a raised low-frequency cutoff ([arXiv:2508.18081](https://arxiv.org/abs/2508.18081) and a follow-up cited in the search extract) [V, extract]. Offline analysis recovered 77 of the significant online candidates and added 8, only one with FAR < 1/yr ([arXiv:2508.18082](https://arxiv.org/abs/2508.18082)) [V, extract]. [J] This is a field where the collaboration's labour is already large and well organised; marginal outside labour buys less.

---

## 3. CONVENTIONS THAT LOOK LIKE SCARCITY

**C1. A transient without a spectrum is dropped from population science.**
What: rates, luminosity functions and host studies use the spectroscopically classified subset; the rest are "AT" entries.
Why: classifying by light curve plus host plus archival context takes per-object care.
Standard: BTS statistical samples are defined by spectroscopic completeness cuts ([arXiv:2009.01242](https://arxiv.org/abs/2009.01242)) [V]; ~90%+ unclassified overall ([arXiv:2004.03511](https://arxiv.org/abs/2004.03511)) [V].
Cost: everything fainter than ~18.5-19 mag is selected by what observers chose to follow. Two photometric classifiers agree on 82% of spectroscopically labelled light curves but only 72% of unlabelled ones, a direct sign that the labelled set is not representative ([arXiv:2403.07975](https://arxiv.org/abs/2403.07975)) [V, extract].

**C2. A classification spectrum is classified once and the label is treated as truth.**
What: TNS types are assigned by the reporting group, usually by template matching, and reused downstream.
Standard: ATLAS100 states "a full re-analysis of all available classification spectra was not performed" yet still changed the type of 67 objects (4.5%) ([arXiv:2603.03069](https://arxiv.org/abs/2603.03069)) [V, extract]. A targeted re-examination of 115 nearby SNe IIn found 25 misclassified and TNS and the Open Supernova Catalog disagreeing on 51 ([arXiv:2107.02179](https://arxiv.org/abs/2107.02179)) [V, extract]; a 2025 re-evaluation flagged 34 potential II/IIb misclassifications in SEDM spectra ([arXiv:2507.08731](https://arxiv.org/abs/2507.08731)) [V, extract].
Cost: subtype rates (IIn, IIb, Ibn, 91bg-like) carry an unquantified label-noise term; rare-class training sets inherit it.

**C3. Human vetting sits inside the selection function, so the selection function cannot be simulated.**
Standard: section 2.2 (BTS, TDE, kilonova, microlensing, dippers).
Cost: rates quote an "efficiency-corrected" volume that corrects cadence and depth but not the scanner. KMTNet shows the scanner term can be of order tens of percent for the hardest cases.

**C4. Non-detections are used per object, not per population.**
What: upper-limit servers exist for eROSITA (3-sigma limits at every sky pixel, [arXiv:2401.17305](https://arxiv.org/abs/2401.17305)), Swift (LSXPS upper-limit server, [arXiv:2208.14478](https://arxiv.org/abs/2208.14478)) and a multi-mission tool (HILIGT, cited in [arXiv:2508.08389](https://arxiv.org/abs/2508.08389)) [V, extracts]. They are typically queried for the handful of objects in a paper.
Standard: the systematic X-ray study of optical TDEs used the first three years of ZTF and stacked Swift/XRT for non-detections, concluding that at least 40% reach L_X >= 1e42 erg/s ([arXiv:2308.13019](https://arxiv.org/abs/2308.13019)) [V, extract]. That is one sample, one instrument, pointed data that exist only because someone triggered Swift.
Cost: the "at least" is a censoring statement; the X-ray luminosity function of optically selected nuclear transients below the Swift trigger threshold is unknown.

**C5. Single-survey samples; cross-survey photometry is avoided or becomes the dominant systematic.**
Standard: the DES "Dovekie" recalibration changed Omega_m by -0.022 and reduced the combined-probe preference for evolving dark energy to "only a weak preference" (odds about 5:1) ([arXiv:2511.07517](https://arxiv.org/abs/2511.07517)) [V, extract]. The DEBASS paper notes that the selection effects of older low-z samples "are especially difficult to model" ([arXiv:2508.10877](https://arxiv.org/abs/2508.10877)) [V, extract]. ZTF SN Ia DR2 was released as "not yet suited for cosmological parameter inference" pending recalibration ([A&A 694, A1](https://www.aanda.org/10.1051/0004-6361/202450388)) [V, extract]. Two Galactic nova rates from two surveys differ by ~1.7x ([arXiv:2206.14132](https://arxiv.org/abs/2206.14132), [arXiv:2101.04045](https://arxiv.org/abs/2101.04045)) [V].
Cost: light curves of the same object from ZTF, ATLAS, ASAS-SN and Gaia are rarely fit jointly, so cadence gaps that another survey filled stay gaps.

**C6. Pre-discovery and post-fading images are examined only for the interesting class.**
What: forced photometry before explosion has been done systematically for interaction-powered SNe (196 objects, [arXiv:2010.11196](https://arxiv.org/abs/2010.11196)) and for famous single events (SN 2023ixf, [arXiv:2307.02539](https://arxiv.org/abs/2307.02539); SN 2024cld, [arXiv:2510.27631](https://arxiv.org/abs/2510.27631)) [V, extracts].
Why: careful forced photometry needs per-object baseline correction and false-positive control (see ATClean, [ApJ 979, 114](https://ipac.caltech.edu/publication/2025ApJ...979..114R)) [V, extract].
Cost: there is no per-class precursor rate (or limit) for ordinary SNe II, IIb, Ib/c from a uniform multi-survey analysis; I searched and did not find one (section 4).

**C7. Archival searches are run once, with one algorithm, on one mission.**
Standard: Chandra fast X-ray transients were searched by Yang et al. (13 candidates in ~19 Ms, [arXiv:1906.02793](https://arxiv.org/abs/1906.02793)), Quirola-Vasquez et al. (14 candidates from 214,701 sources, pre-2015, |b|>10, [arXiv:2201.07773](https://arxiv.org/abs/2201.07773)) and Saathoff & Larsson (20,212 observations, 765 transients, [arXiv:2603.21791](https://arxiv.org/abs/2603.21791)) [V, extracts]. Each new algorithm finds things the last missed. GLEAM-X J1627 was found in 2020 in archival 2018 MWA data, all detections archival ([Wikipedia summary of Hurley-Walker et al. 2022](https://en.wikipedia.org/wiki/GLEAM-X_J162759.5%E2%88%92523504.3), [arXiv:2503.08033](https://arxiv.org/abs/2503.08033)) [V, extracts].
Cost: unknown classes sit in archives until someone writes the specific search.

**C8. Multi-messenger coincidence claims are published at 2-3 sigma and tested later, if at all, by someone else.**
Standard: FRB 20190425A / GW190425 was proposed at ~2.8 sigma; a later GW-side analysis disfavoured it (viewing angle excludes on-axis at >99.99%) while a baseband localisation paper supported it ([arXiv:2212.00201](https://arxiv.org/abs/2212.00201), [arXiv:2404.02496](https://arxiv.org/abs/2404.02496)) [V, extracts]. Nine AGN flares were matched to O3 BBH mergers at p = 1.9e-3 ([arXiv:2209.13004](https://arxiv.org/abs/2209.13004)); with GWTC-4.0 and ZTF DR23 the flare-associated fraction is 0.07 (+0.24, -0.05), consistent with zero once GW190412 is removed ([arXiv:2601.08286](https://arxiv.org/abs/2601.08286)) [V]; an independent analysis gives <3% ([arXiv:2510.20767](https://arxiv.org/abs/2510.20767)) [V, extract]. Three TDE-neutrino associations reportedly fall outside the revised IceCat-2 90% regions ([arXiv:2411.06440](https://arxiv.org/abs/2411.06440), preliminary, secondary report) [V, extract; primary NV].
Why: the trials factor (how many catalogues, windows, cuts were tried) is not recorded; nothing is sealed in advance.
Cost: years of theory papers built on associations that later weaken.

**C9. Free-text reporting.** Follow-up results live in GCN Circulars, ATels and TNS AstroNotes as prose. Two 2025-2026 efforts used LLMs to structure them: Sharma et al. recovered 96.8% of redshift circulars ([arXiv:2511.14858](https://arxiv.org/abs/2511.14858)); Schussler et al. turned 26,811 reports into 68,393 observation records ([ACL WASP 2026](https://aclanthology.org/2026.wasp-1.3/)) [V, extracts]. Cost before these: non-detections reported in circulars were effectively unusable for population work. [J] This inversion is already under way; do not repeat it, build on it.

**C10. Catalogue thresholds as hard walls.** GW catalogues list p_astro >= 0.5 and give full parameter estimation only for FAR < 1/yr (86 of 128) ([arXiv:2508.18082](https://arxiv.org/abs/2508.18082)) [V]; 5,136 low-significance public alerts were issued in O4 against 254 non-retracted significant ones ([GraceDB](https://gracedb.ligo.org/superevents/public/O4/)) [V, extract; snapshot date unknown]. One third of 4FGL sources stay "unassociated" because association requires a catalogued counterpart class ([arXiv:2307.12546](https://arxiv.org/abs/2307.12546)) [V, extract].
Cost: a subthreshold BNS candidate in O4a was only pointed out by an external group ([arXiv:2509.09741](https://arxiv.org/abs/2509.09741)) [V, extract].

---

## 4. INVERSIONS (ranked)

Ranking is [J]: (value if it works) x (chance it is not already done) x (feasible in weeks). Scores 1-5 each.

### I1. Re-read every public classification spectrum, uniformly, and seal a photometric call on every unclassified transient (inverts C1, C2). Score 4 x 4 x 4 = 64

- Data: TNS object and classification tables plus attached spectra ([wis-tns.org](https://www.wis-tns.org/), API needs a free account and bot user-agent; site returned 200 for the home page but 403 for the statistics page to an anonymous fetch); WISeREP ([wiserep.org](https://www.wiserep.org/)); ZTF light curves via ALeRCE/Lasair ([alerce.science](https://alerce.science/), [lasair-ztf.lsst.ac.uk](https://lasair-ztf.lsst.ac.uk/)); ATLAS forced photometry ([fallingstar-data.com/forcedphot](https://fallingstar-data.com/forcedphot/)); DESI host redshifts as in [arXiv:2609.28951](https://arxiv.org/abs/2609.28951).
- Measurement: (a) run at least three independent classifiers (template matching plus the public deep-learning tools SNIascore [arXiv:2104.12980](https://arxiv.org/abs/2104.12980) and CCSNscore [arXiv:2412.08601](https://arxiv.org/abs/2412.08601)) on every public spectrum and publish the disagreement matrix against the reported type; (b) for each still-unclassified AT, seal a class probability and redshift before any spectrum is posted, then grade on those that later get one.
- Control that could embarrass it: the 25 IIn that Ransome et al. reclassified and the 67 ATLAS100 changes are a held-out answer key; if the pipeline does not recover most of them it is not better than the status quo. For (b), reliability diagrams on sealed forecasts; spectroscopic follow-up is not random, so calibration must be reported separately for bright and faint events.
- What would matter: a measured label-noise rate per subtype, and a quantified bias between the classified and unclassified populations.
- Compute: laptop to <$100.
- Prior art and searches run: "misclassified supernovae TNS classification reports reclassification rate uniform re-analysis" and "automated uniform classification of all TNS public spectra deep learning reclassify" returned only targeted studies (IIn, II/IIb, 91bg-like) and classifier papers, no archive-wide audit. Superphot+ assigned photometric classes to 3,558 (later +6,283) unclassified ZTF SN-like transients ([arXiv:2403.07975](https://arxiv.org/abs/2403.07975), [arXiv:2509.08874](https://arxiv.org/abs/2509.08874)) but retrospectively, not sealed and graded. Brokers classify in real time; I found no public prospective scorecard against later TNS labels (search: "broker photometric classifier performance prospective evaluation against TNS").

### I2. Population-scale X-ray non-detection census of optical nuclear transients (inverts C4). Score 4 x 3 x 5 = 60

- Data: eROSITA-DE upper-limit server, DR1 and DR2 (eRASS1-3, Dec 2019 to Jun 2021, western Galactic half; [DR2](https://erosita.mpe.mpg.de/dr2/), [DR1 server](https://erosita.mpe.mpg.de/dr1/AllSkySurveyData_dr1/UpperLimitServer_dr1/)); LSXPS upper limits ([swift.ac.uk/LSXPS](https://www.swift.ac.uk/LSXPS/)); Chandra Source Catalog ([cxc.cfa.harvard.edu/csc](https://cxc.cfa.harvard.edu/csc/)); XMM upper limits via HILIGT [access path NV].
- Measurement: for every TNS-classified TDE and every BTS nuclear transient with a redshift, the X-ray flux or 3-sigma limit at each eRASS epoch and every serendipitous Swift/XMM/Chandra pointing, then a censored (survival-analysis) X-ray luminosity function versus time since optical peak.
- Control: the same query at positions of matched inactive galaxies and of ordinary SNe (should give the background detection rate); recover the published detections and the >=40% figure of [arXiv:2308.13019](https://arxiv.org/abs/2308.13019) on the same subsample.
- What would matter: whether the X-ray-loud fraction and the late-time brightening rate hold in data that were not triggered by the transient, which removes the "we pointed Swift because it looked interesting" bias.
- Compute: laptop.
- Prior art and searches: "systematic X-ray upper limits optical tidal disruption events eROSITA DR2 upper limit server all TNS TDEs HILIGT" and "X-ray detection fraction of optically selected TDEs eROSITA ZTF census" found Guolo et al. (Swift-based, ZTF first three years), X-ray-selected eROSITA samples ([arXiv:2108.02449](https://arxiv.org/abs/2108.02449), [arXiv:2501.04208](https://arxiv.org/abs/2501.04208), [arXiv:2512.12480](https://arxiv.org/abs/2512.12480)), and no optical-sample census on the DR2 limits. DR2 is four months old. [J] The eROSITA-DE team could have this in preparation with deeper proprietary eRASS4-5 data; that is the main risk.

### I3. Uniform multi-survey precursor search for every nearby supernova, all types (inverts C5, C6). Score 4 x 3 x 4 = 48

- Data: ATLAS100 sample of 1,729 transients within 100 Mpc ([arXiv:2603.03069](https://arxiv.org/abs/2603.03069)); ATLAS forced photometry server; ZTF forced photometry/data releases at IRSA ([irsa.ipac.caltech.edu](https://irsa.ipac.caltech.edu/Missions/ztf.html)); ASAS-SN Sky Patrol v2 [site did not respond to my check, NV]; Gaia DR4 epoch photometry after 2 Dec.
- Measurement: binned pre-explosion flux at each SN position in every survey, joint detection statistic, per-class precursor rate or upper limit as a function of luminosity and look-back time, with injection-recovery in the real light curves.
- Control: SNe Ia (no precursor expected) and offset positions in the same hosts must return the false-positive rate predicted by injections; recover the 19 known ZTF precursors of [arXiv:2010.11196](https://arxiv.org/abs/2010.11196).
- What would matter: a rate (or a tight limit) for ordinary SNe II; LSST forecasts assume 40-130 detectable IIP/IIL precursors per year ([arXiv:2408.13314](https://arxiv.org/abs/2408.13314), extract) [V] with little empirical basis.
- Compute: laptop to <$100; the constraint is server rate limits, not CPU.
- Prior art and searches: "supernova precursor search forced photometry ZTF ATLAS systematic all core-collapse" and "precursor emission sample study hundreds of supernovae ZTF forced photometry all types" returned class-specific (IIn, Ia-CSM, SLSN) and single-object studies; no all-type, multi-survey rate found. [J] A ZTF-internal all-type study is plausible and may exist unpublished.

### I4. Sealed event-level astrometric-microlensing forecasts before Gaia DR4 (inverts C3, C8). Score 3 x 3 x 5 = 45, time-critical

- Data: Gaia DR4 on 2 December 2026 releases `epoch_astrometry` (129.6 billion rows), epoch photometry, a `vari_microlensing` table of ~1,360 events and 10,856 science alerts ([Gaia DR4 content](https://www.cosmos.esa.int/web/gaia/dr4)) [V; table is marked draft]. Inputs available now: OGLE EWS ([ogle.astrouw.edu.pl](https://ogle.astrouw.edu.pl/ogle4/ews/ews.html)), KMTNet ([kmtnet.kasi.re.kr/ulens](https://kmtnet.kasi.re.kr/ulens/)), Gaia DR3 microlensing table and Gaia alerts, ZTF event lists ([arXiv:2311.18627](https://arxiv.org/abs/2311.18627)).
- Measurement: for each known event with baseline inside 2014-07 to 2020-01, a sealed posterior on the astrometric deflection amplitude and direction and on dark-lens probability; graded against DR4 epoch astrometry.
- Control: events with short timescales and bright blends must show null deflection; predicted-null events are as informative as predicted-signal ones.
- Prior art: a September 2026 paper gives a population forecast (322 +/- 70 events with detectable astrometric signal, 82 +/- 9 with remnant lenses) from a mock survey, not event-level predictions for real events ([arXiv:2609.10705](https://arxiv.org/abs/2609.10705)) [V]; a DPAC DR4 paper on microlensing with astrometry and lens masses is listed ([Gaia DR4 papers](https://www.cosmos.esa.int/web/gaia/dr4-papers)) [V, extract]. [J] The measurement will be done by specialists within weeks of release; the only thing that cannot be scooped is a forecast sealed before 2 December.
- Compute: laptop.

### I5. Pre-registered re-test of multi-messenger coincidence claims on catalogues released after the claim (inverts C8). Score 3 x 3 x 4 = 36

- Data: GWTC-4.0 sky maps and posterior samples ([gwosc.org](https://gwosc.org/)); CHIME/FRB Catalog 2 ([chime-frb.ca/catalog](https://www.chime-frb.ca/catalog)); O4 public alerts ([GraceDB](https://gracedb.ligo.org/superevents/public/O4/)); ZTF data releases.
- Measurement: fix the statistic, windows and cuts in a sealed document using only pre-O4 data, then evaluate once on O4a GW x CHIME bursts through Sep 2023.
- Control: time-shifted catalogues (standard) and a planted-signal test.
- Prior art: GWTC-2 x CHIME Catalog 1 ([arXiv:2203.17222](https://arxiv.org/abs/2203.17222)); AGN-flare tests already redone on GWTC-4.0 ([arXiv:2601.08286](https://arxiv.org/abs/2601.08286), [arXiv:2510.20767](https://arxiv.org/abs/2510.20767)). I found no published O4a x Catalog 2 search (search: "CHIME FRB gravitational wave coincidence search O4"); [J] an LVK-CHIME joint paper is likely in preparation, and overlap is only May-Sep 2023.
- Compute: laptop.

### I6. Agnostic counterpart work for unassociated Fermi sources with eROSITA DR2 (inverts C10). Score 3 x 2 x 4 = 24

- Data: 4FGL-DR4 ([Fermi SSC](https://fermi.gsfc.nasa.gov/ssc/data/access/lat/14yr_catalog/)); eROSITA DR2 catalogues with multiwavelength counterparts ([arXiv:2607.27772](https://arxiv.org/abs/2607.27772)); Gaia DR4 variability and orbits.
- Control: shifted-position false-match rate; recover known associations blind.
- Prior art is close: eRASS:4 internal cross-match for pulsar candidates ([arXiv:2401.17295](https://arxiv.org/abs/2401.17295)); eRASS1 class-agnostic match, 16% of high-latitude and 5% of low-latitude unassociated sources matched ([arXiv:2606.14244](https://arxiv.org/abs/2606.14244)) [V, extracts]. The DR2-depth version was not found but is an obvious next paper for those authors.

### I7. Remove the human from one selection function and measure what the human cost (inverts C3). Score 3 x 2 x 3 = 18

- Re-run a published search (ASAS-SN big dippers or ZTF microlensing) with a fully scripted vetting stage and injection-recovery, and report the difference from the published by-eye sample, as KMTNet did for planets. Data: ASAS-SN Sky Patrol v2, ZTF DR. Control: must recover the published sample. Prior art: KMTNet AnomalyFinder (planets); BTSbot (bright transients). <$100 to <$1000 depending on light-curve volume.

### I8. Independent compact-binary search of O4a strain. Score 3 x 1 x 1 = 3

- Listed for completeness. Public strain exists, external groups have a track record (4-OGC is the catalogue used in [arXiv:2203.17222](https://arxiv.org/abs/2203.17222)) and a subthreshold O4a BNS candidate was already flagged externally ([arXiv:2509.09741](https://arxiv.org/abs/2509.09741)). Compute is well above $1000 and expert groups are active. [J] Not a good first target.

---

## 5. WHERE AI WOULD NOT HELP

1. **Kilonova counterparts and the r-process budget.** One event (GW170817) still anchors the field. For S250206dm, the best O4 neutron-star candidate, the 90% region was 547 deg2, ZTF covered 68%, and the combined community had roughly a 50% chance of seeing a counterpart had one existed ([arXiv:2506.22626](https://arxiv.org/abs/2506.22626), [arXiv:2507.00357](https://arxiv.org/abs/2507.00357), [LMU summary](https://www.physik.lmu.de/observatory/en/news-and-events/news-overview/news/neutron-star-merger-event-s250206dm-no-needle-in-this-haystack.html)) [V, extracts]. Limits: merger rate, GW localisation, telescope depth. O4 ended 18 November 2025 and O5 is not expected before late 2027-2028 ([LIGO news](https://www.ligo.caltech.edu/news/ligo20251118), [EGO update](https://www.ego-gw.it/?p=38837)) [V, extracts]. No analysis changes that.
2. **Spectra of faint transients.** A 22-24 mag Rubin transient needs hours on a large telescope. Labour can choose targets better and classify photometrically; it cannot make the spectrum.
3. **FRB hosts.** Catalog 2 positions are O(10 arcmin) ([arXiv:2601.09399](https://arxiv.org/abs/2601.09399)) [V]; host association needs interferometric baselines. Instrument-limited.
4. **Isolated black-hole masses.** Photometry alone cannot break the mass-distance degeneracy; astrometric deflection is required and one such black hole has been measured ([arXiv:2311.18627](https://arxiv.org/abs/2311.18627) introduction, extract) [V]. Limited by astrometric instruments (HST, Gaia, later Roman).
5. **GW population at the edges** (mass gaps, spins, high-z): limited by detector sensitivity and by waveform-model systematics. The collaboration already uses several pipelines and public injections; more reanalysis of the same strain gives diminishing returns [J].
6. **SN Ia cosmology calibration.** The Dovekie episode shows the result hinges on ~0.01 mag relative calibration ([arXiv:2511.07517](https://arxiv.org/abs/2511.07517)) [V, extract]. That is set by standard stars, filter throughput measurements and detector physics. Labour can audit the chain; it cannot manufacture a better flux standard.
7. **Nova rate.** Half of Galactic novae are hidden by dust from optical surveys ([arXiv:2105.13893](https://arxiv.org/abs/2105.13893)) [V, extract]. Needs infrared time-domain data, not more optical analysis.
8. **Explosion physics** (which stars fail, engine of FBOTs, LPT emission mechanism): theory- and simulation-limited; [arXiv:2601.10393](https://arxiv.org/abs/2601.10393) states no scenario explains LPT emission [V].
9. **Proprietary depth.** eROSITA-DE DR2 has no event files; eRASS4-5 and the Russian half are not public ([eROSITA DR2](https://erosita.mpe.mpg.de/dr2/)) [V]. Einstein Probe had ~140 fast X-ray transients by January 2026 and a "first batch" of public science data whose contents I could not establish ([EP Newsletter 6](https://nadc.china-vo.org/ep/cms/files/EPNEWSLETTER/EP_Newsletter_Issue_6.pdf)) [V, extract]. An outside analyst is always one release behind the teams.
10. **Rubin alerts today.** Early templates existed mainly in the deep drilling fields ([prompt-products.lsst.io](https://prompt-products.lsst.io/observations/index.html)) [V, extract]. Seven full-stream brokers already process the stream. More classification labour on the same alerts is the most crowded place to work in this area [J].

---

## 6. THE TOP THREE

**1. The classification audit with sealed forecasts (I1).** Every transient population result rests on labels that were assigned once by whoever took the spectrum, and on the assumption that the unclassified ~90% resemble the classified few. Both are testable with public data. Run three independent classifiers on every public TNS/WISeREP classification spectrum and publish the disagreement matrix; published targeted audits (25 of 115 SNe IIn wrong; 4.5% changed in ATLAS100 without a full re-analysis) are the answer key the pipeline must reproduce. Then seal a class and redshift forecast for each new unclassified AT and grade it as spectra arrive, reporting calibration separately for bright and faint events. Failure looks like not recovering known reclassifications. Start: register a TNS bot, then download `tns_public_objects.csv.zip` from the TNS public-objects endpoint [exact path NV] and the spectra list for 2018-2026.

**2. The X-ray silence census (I2).** The claim that at least 40% of optical TDEs become X-ray loud comes from Swift pointings that were triggered because the objects looked interesting. eROSITA scanned the whole sky every six months regardless, and its upper-limit server (DR1, and DR2 since July 2026) returns a 3-sigma limit at any position. Query it, plus LSXPS and the Chandra catalogue, for every classified TDE and BTS nuclear transient, and fit a censored luminosity function against time since peak. Controls: matched quiescent galaxies and ordinary supernova positions; reproduce the Guolo et al. subsample first. A result either way matters: it tests the unification picture on untriggered data. Start: one request to the eROSITA DR2 upper-limit server for the coordinates of the 33 Yao et al. TDEs (those in the western Galactic half).

**3. The all-type precursor rate (I3).** Pre-explosion outbursts are established for interacting supernovae and argued over for ordinary ones, because careful forced photometry has been done class by class and star by star. ATLAS100 gives a volume-limited list of 1,729 nearby transients; ATLAS and ZTF forced photometry and ASAS-SN light curves cover most of them for years before explosion. Stack them jointly, inject fake precursors into the real light curves, and report a rate or limit per class. Controls: SNe Ia and offset host positions must come back empty; the 19 published ZTF precursors must be recovered. A firm limit for SNe II constrains late-stage mass-loss models and Rubin forecasts. Start: submit the ATLAS100 coordinate list to the ATLAS forced-photometry server at fallingstar-data.com/forcedphot (free account, queued).

Time-critical alternate: I4 only has unique value if the forecasts are sealed before Gaia DR4 opens on 2 December 2026.

---

## 7. WHAT I COULD NOT VERIFY

- **TNS statistics page** (https://www.wis-tns.org/stats-maps) returned HTTP 403. I have no current TNS-wide count of reported versus classified objects. The "about a tenth" figure is for 2019 (arXiv:2004.03511); "a few per cent" is from the abstract of arXiv:2609.28951. No per-year series was obtained. The exact TNS bulk-download path and API terms were not checked.
- **"1 in 13" time allocation**: I did not find or check HST/JWST/ESO oversubscription for time-domain or ToO proposals. The only allocation statistic verified is Swift's (~99% ToO acceptance), and that came from a search extract of arXiv:2608.04220, not from the abstract page, which lacks the numbers.
- **Astro2020 text**: the National Academies chapter was not fetched directly. B-Q1 and B-Q2 wording come from extracts; B-Q3 and B-Q4 are paraphrases by a secondary source; the discovery-area wording was not retrieved.
- **IceCat-2 and TDE-neutrino associations**: only a secondary, preliminary statement in arXiv:2411.06440. No IceCube primary source read.
- **Yao et al. TDE paper**: only the first ~100,000 characters were read. Whether the efficiency correction includes simulated injections, and how X-ray non-detections were treated, is unverified. The PDF exceeded the fetch size limit.
- **GWTC-4.0**: the count "44 of 86 with nearby glitches" comes from a paper cited in a search extract, not from the methods paper itself. Public availability of O4a sensitivity injections, parameter-estimation compute cost, and any independent (IAS, OGC/PyCBC) O4a binary-black-hole catalogue: not found; absence is not established.
- **GraceDB O4 totals** (254 significant non-retracted, 29 retracted, 5,136 low-significance): snapshot of unknown date; mirrors disagreed on the low-significance count.
- **Access paths not checked**: HILIGT/XMM upper-limit service; ZTF forced-photometry service terms; ASAS-SN Sky Patrol v2 (the host did not respond to my request, which says nothing about whether the service exists).
- **Gaia DR4**: the content table is labelled draft and "changes can be expected"; whether epoch photometry covers every source is not stated. I did not confirm the release is still on schedule beyond the 7 May 2026 announcement.
- **Dormant black-hole false positives** (LB-1, "Unicorn", NGC 1850 BH1): my search returned nothing on these; not used as evidence.
- **Einstein Probe public data**: existence of a first public batch seen in a newsletter headline only; contents and access unknown. Fraction of EP transients without follow-up: not found.
- **Rubin status after July 2026**: no source on current alert volume, template coverage, DP2 or DR1 dates.
- **ZTF SN Ia DR2.5**, **eROSITA DR2 variability catalogue**, **CHIME/FRB Catalog 2 injection count and baseband release**: not found.
- **GLEAM-X J1627 discovered by an undergraduate**: not confirmed; only "found in 2020 in archival 2018 data" is supported, partly via Wikipedia.
- **Prior-art searches are single-pass web searches.** "Not found" for I1, I2, I3 and I5 means not found by the queries quoted in section 4, not shown to be absent. Unpublished collaboration-internal work is likely for I2, I3 and I5.
- Several claims marked "(extract)" rest on search-engine extracts of the cited paper, not on my reading the paper. Any of them going into an Oddsky claim needs the primary text read first.
