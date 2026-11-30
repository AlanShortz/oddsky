> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a survey of one area of astrophysics. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Galaxies, AGN and cosmology: where the practices come from, and what careful tireless labour would change

Written 2026-11-29. Every factual claim carries an arXiv id or URL that was fetched in this session, or is marked COULD NOT VERIFY. Statements labelled JUDGEMENT are mine. Numbers quoted from abstracts were read from the arXiv API record of the paper (export.arxiv.org), not from memory.

How this was researched, and its limit: about 110 arXiv records were pulled by id, 10 pages were fetched directly, and 12 web searches ran before the session's shared web-search budget ran out. After that, prior-art checks were run only as arXiv catalogue queries, which are strict keyword matches and miss a lot. Every "closest prior art" entry below says which query was run. An empty result from those queries is weak evidence of absence, and is labelled as such.

---

## 1. MAP: the central open questions and their measurement chains

The framing questions are the Astro2020 decadal panel questions, read from the report text:

- Cosmology panel (Appendix C, https://www.nationalacademies.org/read/26141/chapter/13): C-Q1 "What set the Hot Big Bang in motion?"; C-Q2 "What are the properties of dark matter and the dark sector?"; C-Q3 "What physics drives the cosmic expansion and large-scale evolution of the universe?"; C-Q4 "How will measurements of gravitational waves reshape our cosmological view?"; discovery area "The Dark Ages as a cosmological probe".
- Galaxies panel (Appendix D, https://www.nationalacademies.org/read/26141/chapter/14): D-Q1 "How did the intergalactic medium and the first sources of radiation evolve from cosmic dawn through the epoch of reionization?"; D-Q2 "How do gas, metals, and dust flow into, through, and out of galaxies?"; D-Q3 "How do supermassive black holes form, and how is their growth coupled to the evolution of their host galaxies?"; D-Q4 "How do the histories of galaxies and their dark matter halos shape their observable properties?"; discovery area "Mapping the circumgalactic medium and the intergalactic medium in emission".
- Compact objects panel (Appendix B, https://www.nationalacademies.org/read/26141/chapter/12): B-Q4 "What seeds supermassive black holes and how do they grow?"

Nine working questions, as practitioners currently pose them, with the chain from photons to conclusion:

**Q1. Is dark energy a cosmological constant? (C-Q3)**
State: DESI DR2 BAO plus CMB prefer evolving dark energy at 3.1 sigma; with supernovae the preference is 2.8 to 4.2 sigma "depending on which SNe sample is used" (arXiv:2503.14738). The DES recalibration of its own supernova sample lowered its number from 4.2 to 3.2 sigma (arXiv:2511.07517). DES all-probe result: 3.0 to 3.2 sigma with CMB (arXiv:2605.27221).
Chain (BAO): imaging (Legacy Surveys, arXiv:1804.08657) -> colour-cut target selection -> fibre spectra -> pipeline redshifts -> large-scale-structure catalogues that are "weighted subsamples of the observed data, each matched to a weighted random catalog" (arXiv:2405.16593) -> catalogue-level blinding (arXiv:2404.07282) -> two-point statistics -> BAO fit -> combination with CMB and SN likelihoods.
Chain (SN Ia): light curves compiled "across 18 different surveys" (Pantheon+, arXiv:2112.03863) or 24 datasets (Union3, arXiv:2311.12098) -> cross-calibration of 25 photometric systems and 105 filters against Pan-STARRS stars (arXiv:2112.03864) -> light-curve model training -> simulation-based bias corrections -> Hubble diagram -> w0, wa.

**Q2. What is H0, and is the local/CMB difference physical? (C-Q3)**
State: SH0ES 73 with 1 km/s/Mpc uncertainty (arXiv:2112.04510); CCHP JWST TRGB/JAGB 70.39 +/- 1.22 (stat) +/- 1.33 (sys) (arXiv:2408.06153); SH0ES reply that the difference "is entirely consistent with differences in sample selection" (arXiv:2408.11770); a community distance-network report claims 1.1% (arXiv:2510.23823); the CosmoVerse white paper treats the tensions as either systematics or new physics (arXiv:2504.01669).
Chain: geometric anchors (parallax, masers, eclipsing binaries) -> crowded-field HST/JWST photometry of Cepheids, TRGB, JAGB in SN host galaxies -> period-luminosity or tip calibration with a colour/extinction law -> SN Ia absolute magnitude from a few tens of calibrator hosts -> Hubble-flow SNe -> H0. Independent chain: lensed-quasar time delays -> lens mass model -> stellar kinematics to break the mass-sheet degeneracy -> H0 = 71.6 +3.9/-3.3 from 8 lenses (arXiv:2506.03023).

**Q3. Is structure growth consistent with the CMB (S8), and what does it say about the dark sector? (C-Q2, C-Q3)**
State: DES Y6 3x2pt S8 = 0.789 +/- 0.012, 2.6 sigma from CMB in S8 (arXiv:2601.14559); KiDS-Legacy S8 = 0.815, 0.73 sigma from Planck (arXiv:2503.19441); DES Y3 + KiDS-1000 joint 0.790, 1.7 sigma (arXiv:2305.17173); lensing-versus-clustering amplitude mismatch on small scales (arXiv:1611.08606, arXiv:2202.07440).
Chain: images -> PSF model -> galaxy shapes -> multiplicative shear bias calibrated on image simulations (arXiv:2012.08567) -> tomographic redshift distributions from self-organising maps, clustering redshifts and shear ratios (arXiv:2012.08566) -> two-point functions and covariance -> scale cuts, intrinsic-alignment model, baryon-feedback model -> blinded inference (arXiv:1911.05929) -> S8.

**Q4. What set the initial conditions? (C-Q1)**
Chain: CMB time streams -> maps -> foreground modelling -> power spectra -> likelihood -> parameters (ACT DR6, arXiv:2503.14452; Planck PR4, arXiv:2309.10034). Future: spectroscopy at 2 < z < 5 for primordial non-Gaussianity (arXiv:1903.09208).

**Q5. When and how did the first galaxies form, and did they reionise the universe? (D-Q1)**
State: bright galaxies at z ~ 9 to 14 are "more abundant than predicted by most theoretical models" (arXiv:2311.04279). A community white paper of November 2026 argues that "the current portfolio of smaller, heterogeneous programs cannot provide" the "uniform, statistically controlled legacy dataset" needed (arXiv:2611.07027).
Chain: NIRCam imaging -> source extraction and PSF-matched photometry -> photometric redshift -> dropout selection -> visual vetting -> completeness from source-injection simulations -> UV luminosity function -> comparison with models; NIRSpec follow-up for a subset (JADES DR3: 4,000 targets, 2,375 redshifts, arXiv:2404.06531).

**Q6. What seeded supermassive black holes; what are the "little red dots"? (D-Q3, B-Q4)**
State: abundant compact red broad-line sources at z ~ 5 (arXiv:2306.05448, arXiv:2404.03576); a December 2025 review concludes AGN activity is the plausible origin and that the black holes are "enshrouded by dense gas with a high covering fraction" (arXiv:2512.03130); demographic trends "are strongly driven by selection biases" (arXiv:2604.07138).
Chain: NIRCam colours and compactness -> visual inspection -> NIRSpec or grism broad lines -> single-epoch virial black-hole mass (itself uncertain at ~0.5 dex with sample biases of a factor of several, arXiv:1302.2643) -> number densities -> seeding models.

**Q7. How does accretion actually vary: changing-look AGN and stochastic variability? (D-Q3)**
State: changing-look AGN "challenge our basic ideas about the physics of accretion flows" (arXiv:2401.01933; review arXiv:2211.05132). Variability is modelled as a damped random walk (arXiv:1004.0276) whose timescale may scale with black-hole mass (67 AGN, arXiv:2108.05389).
Chain: two or more spectra of the same object years apart -> flux matching -> line measurement -> visual inspection -> candidate list -> follow-up spectrum. For variability: single-survey light curves -> stochastic-process fit -> correlation with mass and luminosity.

**Q8. How do galaxies build stellar mass and stop forming stars? (D-Q4, D-Q2)**
State: stellar mass function measured from z = 7.5 to 0.2 over 1.27 deg^2 (arXiv:2212.02512).
Chain: multi-band photometry -> photometric redshift -> SED fit under an assumed IMF, star-formation-history form and dust law -> stellar mass, SFR -> mass-completeness limit -> mass function -> quenched fraction. Fourteen codes on the same photometry disagree by ~0.1 dex in mass, 0.3 dex in SFR, 0.3 mag in dust (arXiv:2212.01915).

**Q9. What is dark matter on small scales; strong lensing as a tool? (C-Q2)**
Chain: wide imaging -> neural-network ranking -> human grading -> spectroscopic confirmation of lens and source redshifts -> lens modelling -> substructure, mass profiles, time-delay cosmography. Euclid Q1 found 497 candidates in 63 deg^2 and forecasts about 7,000 from DR1 and over 100,000 from the full survey (arXiv:2503.15324).

---

## 2. WHERE THE TIME GOES

### 2a. Limited by human attention (evidence)

- **Visual vetting of high-redshift candidates.** CEERS: an initial sample of 185 z > 8.5 candidates; "We visually inspected all objects ... We removed 91 objects through this screening process." A lower-redshift comparison sample of "> 2000 sources was visually inspected" (arXiv:2311.04279, section 3; read from the paper text). Half the candidates were removed by eye.
- **Visual vetting of little red dots.** "enforcing stringent compactness and visual inspection" for 412 sources (arXiv:2604.07138); Euclid Q1 "perform a careful visual inspection to remove any imaging artefacts" for 3,341 candidates (arXiv:2503.15323).
- **Visual grading of lens candidates.** "we visually inspect and rank images with probabilities above a threshold" (arXiv:2005.04730, 1,210 candidates; arXiv:2206.02764, 1,895 more, 3,057 in total across the series). Euclid Q1 used deep learning, then citizen science, then "expert vetting" (arXiv:2503.15324). A controlled study with 55 experts and 1,489 images found "substantial variation in the performance of individual classifiers" that does "not appear to depend on the classifier's experience, confidence or academic position", mitigated only "with a team of 6 or more independent classifiers" (arXiv:2301.03670). Three ML lens searches on the same DES data recover 31%, 52% and 70% of the visually graded good candidates, 82% combined (arXiv:2510.23782).
- **Visual inspection of survey spectra.** DESI validated its pipeline by eye on roughly 2,500 bright galaxies, 3,500 LRGs and 10,000 ELGs (arXiv:2208.08516) and on quasar targets, where the standard pipeline recovered about 86% of visually confirmed quasars and a modified one about 94% (arXiv:2208.08517). At DR2 scale, an unsupervised method flagged 1,095,816 outlier spectra among 58,291,334; the authors visually inspected 391 of them; 66.8% showed real reduction or calibration anomalies and "only 4.1 percent carry a non-zero quality flag from the standard reduction pipeline" (arXiv:2606.21035). So about a million possibly anomalous spectra have had 391 looked at.
- **Changing-look AGN.** "We present 130 CL AGN based on visual inspection and three selection criteria" (arXiv:2307.08289).

### 2b. Limited by follow-up capacity (instruments) with labour as a second-order term

- Lens candidates versus confirmations: 3,057 new candidates from one series (arXiv:2206.02764); the DESI follow-up catalogue from the Early Data Release covers 73 systems, 20 confirmed, 4 rejected (arXiv:2509.18089). "the thousands of strong-lens candidates now routinely discovered in wide-field imaging surveys make one-by-one follow-up observations impractical"; DESI DR1 had already "serendipitously observed putative lenses and/or lensed images in approximately 50% of these [HSC] candidates", yet from about 500 matched candidates both redshifts came out for 27 (arXiv:2505.16158). That last step was archival labour that nobody had done until 2025.
- Photometric high-z samples: CEERS reports 13 of its 88 candidates spectroscopically confirmed with one interloper (arXiv:2311.04279).
- Photo-z calibration: DESI's dedicated programme spans "56% of the color space visible to Euclid and LSST with high confidence spectroscopic redshifts" (arXiv:2309.13109); training spectra are "substantially non-representative in both magnitude and color" (arXiv:1906.05876); the problem was posed in these terms in 2015 (arXiv:1509.03318).

### 2c. Limited by compute

- Injection simulations are rationed. DES Balrog injected about 30 million sources into "a random 20% subset of the DES footprint" (arXiv:2012.12825). DESI Obiwan simulated 15 million galaxies for one tracer (arXiv:2405.16299). CEERS built 500,000 simulated sources, of which 343,196 were recovered (arXiv:2311.04279, section 4.1).
- Shear calibration needs "an extensive suite of tailored image simulations"; blending alone gives a mean multiplicative bias of about -2% (arXiv:2012.08567).

### 2d. Limited by analysis choices made inside collaborations (attention plus convention)

- KiDS-450: an approximation in the analytic covariance, once corrected by an outside team, raised the large-scale shape noise by more than a factor of three, cut chi^2 from 161 to 121 for 118 degrees of freedom, and moved the result toward DES and Planck (arXiv:1804.10663).
- DES Y3 and KiDS-1000 needed "a Hybrid analysis pipeline, defined from a mock survey study quantifying the impact of the different analysis choices originally adopted by each survey team" (arXiv:2305.17173). DES Y6 cosmic shear reports S8 = 0.798 with one intrinsic-alignment model and 0.783 with another (arXiv:2602.10065). KiDS-Legacy moved up to 0.815 from earlier KiDS analyses with new redshift calibration (arXiv:2503.19441).
- Supernovae: a single author comparing objects common to two public compilations found a ~0.04 mag offset (arXiv:2408.07175); the collaboration reproduced it and attributed 43% to modelling updates and 38% to differing selection functions (arXiv:2501.06664); a later full recalibration, which included "fixing a numerical approximation in the host galaxy colour law", cut the evidence for evolving dark energy from 4.2 to 3.2 sigma (arXiv:2511.07517).
- Planck: a different likelihood on the PR4 maps moves the lensing-amplitude anomaly to A_L = 1.039 +/- 0.052 and curvature to consistency with flat (arXiv:2309.10034); see also the independent CamSpec reanalysis (arXiv:1910.00483).
- H0: allowing each host its own colour-luminosity relation yields anchor-by-anchor values from 68.1 to 76.7 (arXiv:2105.11461).
- Cluster counts: DES Y1 clusters gave S8 = 0.65 +/- 0.04, 5.6 sigma from Planck, and the collaboration itself concluded this "suggests the presence of systematic errors in the data or an incomplete modeling" (arXiv:2002.11124).

### 2e. Survey-to-science lag (data exist long before results)

- DESI: DR1 spectra were taken May 2021 to June 2022; the cosmology paper appeared April 2024 (arXiv:2404.03002); the public release was 19 March 2025 (https://data.desi.lbl.gov/doc/releases/). DR2 cosmology appeared March 2025 (arXiv:2503.14738); the same page lists no DR2 data release as of this session, and a search-engine summary of a DESI paper gave "by early 2027" (secondary; see section 7).
- DES: the public image/catalogue release covering all six years is dated January 2021 (arXiv:2101.05765); the six-year weak-lensing and clustering cosmology is dated January 2026 (arXiv:2601.14559). Five years from public pixels to the collaboration's answer.
- Euclid: Q1 in March 2025 (arXiv:2503.15302); DR1 slipped from 21 October 2026 to a two-stage release, with a first stage on 12 November 2026 and full DR1 in mid-2027 (https://www.cosmos.esa.int/web/euclid/dr1-timeline as reported by search; I did not fetch the page itself, see section 7).

### 2f. Limited by incentives and allocation

- JWST Cycle 5: 2,930 proposals; 99,782 hours requested for about 8,000; 254 accepted, "8.9% (1 in 11.2 by proposal, 1 in 12.5 by hours)". Archival proposals: 231 submitted, 24 accepted. Generative-AI issues were among the reasons for disqualifications; "the PIs with the most submissions had no accepted proposals" (https://www.stsci.edu/contents/newsletters/2026-volume-43-issue-01/jwst-cycle-5-proposal-selection). Cycle 4 was about 9:1 (https://www.stsci.edu/contents/newsletters/2025-volume-42-issue-01/jwst-cycle-4-tac-results, via search summary).
- The ranking is noisy: at ESO, over about 15,000 proposals, "about one third of the proposals ranked in the top quartile by one referee are ranked in the same quartile by any other referee"; in the middle quartiles agreement is "very marginally above the value expected for a fully aleatory process" (arXiv:1805.06981).
- The astronomer's "1 in 13" figure therefore holds for JWST extragalactic time (1 in 11 to 12.5), and the archival route is no easier (about 1 in 10).

### How the astronomer's six complaints map onto this area (JUDGEMENT, built on the evidence above)

| Complaint | Holds here? | Area-specific form |
|---|---|---|
| Reduction and completeness by hand, by students | Partly. Wide surveys industrialised it (Balrog, Obiwan). JWST deep-field papers still do it per paper. | Per-paper injection simulations; per-paper visual vetting |
| Artificial-star tests never shared | Holds for JWST deep fields (CEERS ran its own 500,000; the DJA page lists no completeness products). Does not hold inside DES/DESI, but Balrog covers 20% of the footprint. | "Selection function" is private to each luminosity-function paper |
| Objects with only two measurements ignored | Holds in a different form: two-epoch spectra are mined for discoveries, never for rates. | Changing-look AGN lists without completeness |
| Automatic archive photometry unused | Partly. Forced WISE photometry and X-ray upper limits exist as public products (arXiv:1804.08657, arXiv:2401.17305). Usage share COULD NOT VERIFY. | Non-detections dropped from AGN demographics |
| Heterogeneous data avoided | Holds for variability and for cosmic shear. The SN field is the counter-example: it embraced heterogeneity and pays for it in calibration disputes. | Single-survey light curves; single-survey shear |
| Committee allocation ~1 in 13 | Holds (1 in 11.2 JWST Cycle 5). | Same |

---

## 3. CONVENTIONS THAT LOOK LIKE SCARCITY

**C1. The human eye is the last filter, and its decisions are not treated as a measurement.**
Done: candidates (high-z galaxies, lenses, LRDs, changing-look AGN) pass a visual inspection by a few team members; rejected objects leave the sample. Why: no cheaper way to catch artefacts. Standard: arXiv:2311.04279 (91 of 185 removed), arXiv:2206.02764, arXiv:2604.07138, arXiv:2503.15323, arXiv:2307.08289. Cost: the selection function now contains an uncalibrated human step. Experts differ from each other regardless of seniority (arXiv:2301.03670). Completeness simulations usually cannot include the visual step, so luminosity functions are corrected for the automated cuts only. (JUDGEMENT on the last sentence; CEERS describes its simulations as end-to-end through the catalogue pipeline, and I did not find a statement that the visual step was simulated.)

**C2. Completeness simulations are rebuilt privately for each paper.**
Done: each JWST luminosity-function paper injects its own mock sources into its own reduction. Why: the simulation must match that team's detection and selection code. Standard: arXiv:2311.04279 section 4.1; the community archive of uniformly reduced JWST data lists mosaics, catalogues and spectra but no completeness products (https://dawn-cph.github.io/dja/). Cost: when two teams disagree on a number density in the same field, nobody can tell whether the sky or the selection function differs; the November 2026 community white paper names heterogeneity as the obstacle (arXiv:2611.07027).

**C3. Photometric candidates become a catalogue and wait for a telescope.**
Done: thousands of lens candidates are published with grades; confirmation is by targeted proposals. Why: spectroscopy is scarce and competitive. Standard: arXiv:2206.02764; arXiv:2509.18089 (20 confirmed of 73 in the first DESI follow-up catalogue). Cost: purity of the finders is unknown as a function of grade; archival spectra that already contain the answer sit unused until someone does the cross-match (arXiv:2505.16158).

**C4. Two-epoch spectroscopy is used to make discovery lists, not to measure rates.**
Done: pairs of spectra are searched for dramatic changes; the paper reports N new objects. Why: a rate needs a selection function for the pair, which is tedious. Standard: reported incidences span 6 of 24,782 objects (arXiv:2104.14225), ~0.4% of ~29,000 (arXiv:2401.01933), 1.7% turn-on and 9.6% turn-off "lower limits" (arXiv:2410.22671), and 3.6% of 98,139 with the explicit warning that it "should not be interpreted as an intrinsic CLAGN occurrence rate" (arXiv:2609.03232). Cost: the incidence of the phenomenon, the one number accretion theory needs, is unknown to within two orders of magnitude; the low-Eddington-ratio preference (arXiv:2401.01933) cannot be separated from the ease of seeing a line vanish against a faint continuum.

**C5. Quality flags are hard rejections; failed measurements are thrown away.**
Done: spectra without a confident redshift are removed and the survivors reweighted (arXiv:2405.16593; redshift-failure weights, arXiv:2405.16657). Why: the cosmology only needs the good ones. Standard: same. Cost: failures are not random in colour and magnitude, which is exactly the part of colour space photo-z calibration lacks (arXiv:2309.13109, arXiv:1906.05876). Conversely the flags miss most real problems: only 4.1% of visually confirmed anomalous DESI spectra had a non-zero flag (arXiv:2606.21035).

**C6. Variability is analysed one survey at a time.**
Done: stochastic-variability parameters are fitted to a single survey's light curves. Why: cross-calibrating bandpasses for a variable, redshifted, emission-line source is fiddly. Standard: arXiv:1004.0276 (SDSS only). Cost: timescales are biased by short baselines. Adding one survey changed the mass and luminosity dependences (arXiv:2012.12907); with 20-year light curves "the average damping timescale continues to rise with increased baseline", and that study has 190 quasars (arXiv:2201.02762). Periodicity claims from short baselines do not persist: none of three candidates survived an extended baseline (arXiv:1609.09503); the best-known candidate is better fitted by a stochastic process (arXiv:1606.02620).

**C7. One SED code, one IMF, one star-formation-history form, one dust law.**
Done: physical parameters come from a single code with standard assumptions. Why: fitting is expensive and exploring assumptions multiplies the cost. Standard: the 14-code comparison exists because this is the norm (arXiv:2212.01915). Cost: 0.3 dex in SFR between codes (arXiv:2212.01915); for non-parametric histories "the primary determinant of the size and shape of the posterior ... is the choice of prior, rather than the photometric noise", with 0.8 dex inter-prior scatter in recent SFR (arXiv:1811.03637); the IMF itself is unsettled (arXiv:1807.09949). Red sources have photo-z outlier rates three times higher and their diversity "is not apparent from the photometric SEDs" (arXiv:2409.05948).

**C8. Each collaboration analyses its own survey with its own choices; unified reanalysis comes years later, if at all.**
Done: priors, scale cuts, alignment models, samplers differ by team. Why: each pipeline is a multi-year human investment. Standard: unified reanalyses are separate papers (arXiv:1808.07335 for four surveys; arXiv:2208.07179 for three; arXiv:2305.17173 jointly by two teams). Cost: years in which a "tension" may be partly a choice (section 2d).

**C9. Published parameter constraints are trusted because the likelihood is public; almost nobody re-runs them.**
Done: tables are cited. Why: re-running is unrewarded labour. Standard: the corrections that did happen came from individuals (arXiv:1804.10663, arXiv:2408.07175, arXiv:1910.00483) or the same team years later (arXiv:2511.07517). Cost: unknown, which is the point. On a benchmark of 20 astrophysics papers, the best AI agents reproduced under 20% of tasks (arXiv:2510.24591), so this is not yet a solved capability either.

**C10. Non-detections are dropped.**
Done: AGN demographics use sources detected in the band of interest. Why: upper limits need forced measurement and survival statistics. Standard: the eROSITA team had to publish a dedicated upper-limit product, "crucial for studying ... non-detected sources" (arXiv:2401.17305). Cost: wavelength-specific selection hides populations. Of 137 mid-infrared outbursts in SDSS galaxies, "only a small fraction (10.9%) has corresponding optical flares" (arXiv:2012.06806); obscured AGN are missed differently by every band (arXiv:1806.04680). LRDs were missed before JWST for the same structural reason (arXiv:2512.03130).

**C11. Cross-calibration is re-derived privately for each supernova compilation.**
Done: Pantheon+ recalibrated 25 systems (arXiv:2112.03864); Union3 did its own for 24 datasets (arXiv:2311.12098); DES redid its own in 2025 (arXiv:2511.07517). Why: calibration is entangled with each team's light-curve model. Cost: a net distance change of "0.04 mag over the redshift range 0 < z < 1" from one recalibration (arXiv:2112.03864), which is the size of the effect that moves the dark-energy evidence by a sigma (arXiv:2408.07175, arXiv:2511.07517).

**C12. Telescope time by committee on polished prose.**
Done and standard: section 2f. Cost: referee agreement barely above chance in the middle of the distribution (arXiv:1805.06981); large uniform programmes are disfavoured, as the 2026 white paper argues from Hubble's history (arXiv:2611.07027).

---

## 4. INVERSIONS

Scores are JUDGEMENT: V = value to specialists if it works (1 to 5), N = chance it is not already done (1 to 5), F = feasibility in weeks (1 to 5). Rank is by V x N x F. Access paths marked (path from memory) were not fetched this session.

### Ranked list

| Rank | Inversion | V | N | F | Score |
|---|---|---|---|---|---|
| 1 | I4 Changing-look rate with a measured selection function, plus a sealed forecast for DESI DR2 | 4 | 4 | 4 | 64 |
| 2 | I6 Twenty-five-year quasar light curves across six surveys, timed to Gaia DR4 | 4 | 3 | 4 | 48 |
| 3 | I2 Shared injection-recovery for public JWST mosaics | 5 | 3 | 3 | 45 |
| 4 | I9 Reproduction ledger for published cosmological constraints | 3 | 4 | 4 | 48 (tied; placed fourth because a clean pass is a dull result) |
| 5 | I7 Photometry-only predictions sealed, then graded by spectra | 4 | 3 | 3 | 36 |
| 6 | I5 Atlas of failed redshifts | 3 | 3 | 3 | 27 |
| 7 | I1 Audit of the visual-vetting step against later spectroscopy | 3 | 3 | 5 | 45 on paper, but small-number statistics cap its value; treat as a one-week warm-up |
| 8 | I3 All published lens candidates against all public spectra | 4 | 2 | 4 | 32 |
| 9 | I10 AGN demographics with upper limits | 3 | 2 | 4 | 24 |
| 10 | I8 Standing multiverse of analysis choices for S8 and w0wa | 3 | 1 | 2 | 6 |
| 11 | I11 Object-level supernova reconciliation | 4 | 1 | 3 | 12 (listed below I8 only because three groups have just done it) |

### I4 (from C4). Changing-look AGN: a rate, not a list

- Data: SDSS spectra (DR17 and later; https://www.sdss.org, path from memory), DESI DR1 spectra (https://data.desi.lbl.gov/public/dr1, verified), public light curves from ZTF and WISE (paths from memory).
- Measurement: for every object with two or more spectra, an automated decomposition of continuum, host and broad lines at both epochs; then a selection function by injection: take real unchanged pairs, synthetically scale the broad component and AGN continuum of one epoch, re-run the pipeline, and record recovery as a function of S/N, redshift, host fraction and time gap. Output: incidence of line disappearance and appearance per AGN per rest-frame year, as a function of Eddington ratio, with completeness applied.
- Control that could embarrass it: (a) pairs separated by less than a month must return a rate consistent with zero; any excess measures the false-positive rate from flux calibration. (b) SDSS and DESI use different fibre apertures, so host dilution differs between epochs and can fake a turn-off in extended low-z hosts; the test is that the apparent rate must not depend on host angular size at fixed physical properties. (c) The pipeline must recover the published samples (130 in arXiv:2307.08289; 116 in arXiv:2401.01933) at the rate its own selection function predicts.
- Result that would matter: whether the low-Eddington-ratio preference (median 0.025 versus 0.043, arXiv:2401.01933) survives completeness correction; and whether the turn-on to turn-off ratio, reported as 95:35 in one survey (arXiv:2307.08289) and 33%:67% in another (arXiv:2401.01933), is a selection artefact of which parent sample had first-epoch spectra.
- Sealed-prediction form: before DESI DR2 spectra are public, seal a ranked list of SDSS AGN predicted to have changed, from light curves alone.
- Compute: < $100 cloud.
- Closest prior art, and the searches: arXiv catalogue queries `ti:"changing-look" AND abs:DESI` (8 hits, all discovery lists or follow-on physics: arXiv:2307.08289, arXiv:2411.01949, arXiv:2511.15275, arXiv:2605.24429, arXiv:2607.28735, arXiv:2609.03232 among them) and `ti:"changing-look" AND abs:"completeness"` (8 hits; none reports an injection-based selection function in its abstract; arXiv:2410.22671 uses a complete parent sample and states its rates are lower limits). Difference spectra at scale were tried on SDSS-II (arXiv:2104.14225). A planned web search for "completeness / selection function" work in 2025-26 could not run (budget), so N = 4 is provisional.

### I6 (from C6). Long-baseline quasar variability from every survey at once

- Data: SDSS Stripe 82, Pan-STARRS1, DES DR2 (arXiv:2101.05765), ZTF, and Gaia DR4, due 2 December 2026 with 66 months of data (25 July 2014 to 20 January 2020), an `epoch_photometry` table of about 121.8 billion rows in G, BP and RP, a `vari_agn` table of about 1.97 million AGN and a `qso_candidates` table of about 5.37 million (https://www.cosmos.esa.int/web/gaia/dr4; https://www.cosmos.esa.int/web/gaia/release).
- Measurement: per-object cross-calibration between bandpasses using synthetic photometry of that quasar's own spectrum plus non-variable stars of matched colour in the same field; then damped-random-walk and broken-power-law fits on 20 to 25 year baselines for the 9,248 Stripe 82 quasars of arXiv:2012.12907 rather than the 190 of arXiv:2201.02762.
- Control that could embarrass it: inject simulated light curves with known timescales through the real sampling and the fitted inter-survey offsets; if recovered timescales still scale with baseline, the timescale-mass relation is not measurable yet and the honest result is a null. Second control: non-variable stars must show no inter-survey structure-function signal.
- Result that would matter: whether the timescale-mass relation claimed from 67 AGN (arXiv:2108.05389) holds in a sample a hundred times larger once only objects with timescale below 10 to 20% of the baseline are kept; and how many published periodic candidates survive (context: arXiv:1609.09503, arXiv:1606.02620).
- Compute: laptop to < $100.
- Closest prior art, and the searches: arXiv:2012.12907 (two surveys), arXiv:2201.02762 (four surveys, 190 objects). Catalogue query `ti:quasar AND abs:"damped random walk" AND abs:ZTF AND abs:baseline` returned only arXiv:2012.12907. Gaia epoch photometry for all sources does not exist publicly until DR4, so that ingredient cannot have been used. Risk: the Gaia variability unit will publish its own AGN analysis with the release; that is single-survey by construction.

### I2 (from C2). A shared selection function for public JWST deep fields

- Data: uniformly reduced NIRCam mosaics and photometric catalogues, and the merged NIRSpec table, from the DAWN JWST Archive (https://dawn-cph.github.io/dja/; mosaics v7, NIRSpec merged table v4).
- Measurement: one injection-recovery campaign per field on the public mosaics, with a public table of recovery probability as a function of magnitude, size, redshift and colour for a set of named, versioned selections (including the published ones). Then the z ~ 9 to 14 luminosity function recomputed in every field under each published selection.
- Control that could embarrass it: first reproduce a published internal number without tuning, for instance the CEERS recovery fraction (343,196 of 500,000, arXiv:2311.04279); then check that the selection function predicts the observed spectroscopic confirmation and interloper rates in the merged NIRSpec table. If the uniform reduction cannot reproduce a team's own completeness within stated tolerance, the result is a documented reduction difference, which is itself the finding.
- Result that would matter: a statement of the form "field-to-field and team-to-team differences in bright z > 10 number densities are (or are not) explained by selection functions and cosmic variance". This is the question the 2026 white paper says heterogeneous programmes cannot answer (arXiv:2611.07027).
- Compute: < $1000 cloud (JUDGEMENT; dominated by re-running detection and photometry on injected mosaics).
- Closest prior art, and the searches: per-team simulations (arXiv:2311.04279). Catalogue queries `ti:"luminosity function" AND abs:JWST AND abs:"completeness simulations"` (one unrelated hit, arXiv:2407.19023), `abs:"selection function" AND abs:"luminosity function" AND abs:JWST AND abs:injection` (none), `ti:"selection function" AND abs:JWST AND abs:galaxies AND abs:"high-redshift"` (none). The planned web search on cross-team luminosity-function comparisons could not run. N = 3 is provisional.

### I9 (from C9). A reproduction ledger for headline cosmological numbers

- Data: public likelihoods and chains. Verified this session: DESI states that DR2 cosmology chains and supporting data are under https://data.desi.lbl.gov/public/papers; Pantheon+ and SH0ES data with "Chains, cosmology inputs, and CosmoSIS likelihoods" at https://github.com/PantheonPlusSH0ES/DataRelease; ACT DR6 likelihoods (arXiv:2503.14452). Frameworks: Cobaya (arXiv:2005.05290), CosmoSIS (arXiv:1409.3409).
- Measurement: take about 30 published constraints, register the expected value from the paper, re-derive from the public likelihood, and report the difference in units of the published uncertainty, with every sampler setting recorded.
- Control: reproduce each number first from the collaboration's own released chain (tests reading and conventions), then from a fresh run (tests the likelihood); a deliberately wrong prior must move the answer by the amount theory predicts.
- Result that would matter: any constraint that does not reproduce within 0.2 sigma, or whose significance depends on an undocumented choice. The base rate of outside checks finding something is not negligible (arXiv:1804.10663, arXiv:2408.07175).
- Compute: < $1000 cloud for BAO, SN and compressed CMB; full CMB plus 3x2pt nested sampling runs would exceed that.
- Closest prior art, and the searches: ReplicationBench (20 papers across astrophysics, agents under 20%, arXiv:2510.24591); cmbagent (one ACT lensing likelihood, arXiv:2412.00431; one supernova task, arXiv:2507.07257). Catalogue query `ti:reproducibility AND cat:astro-ph.CO` returned nothing relevant; `abs:"large language model" AND abs:"cosmological" AND abs:"reanalysis"` returned nothing.

### I7 (from C7). Seal the photometry-only inference, then open the spectrum

- Data: DJA photometry and NIRSpec spectra (https://dawn-cph.github.io/dja/); JADES DR3 (arXiv:2404.06531); RUBIES, which has a "well-quantified selection function" (arXiv:2409.05948).
- Measurement: for each source with photometry and a spectrum, fit photometry alone under K assumption sets (history form, dust law, nebular treatment, AGN component); seal predicted redshift, line equivalent widths and break strength; grade against the spectrum.
- Control: a label-shuffle test, and a comparison of grades for spectra public before and after sealing (to detect leakage through the literature).
- Result that would matter: a map of where in colour space each standard assumption fails, replacing code-versus-code scatter (arXiv:2212.01915) with assumption-versus-truth error.
- Compute: < $1000 cloud. Prior art: arXiv:2212.01915 (no spectroscopic truth), arXiv:2409.05948 (reports the outlier excess). Query `ti:"blind prediction" AND abs:NIRSpec` returned nothing.

### I5 (from C5). What are the failed redshifts?

- Data: DESI DR1 (https://data.desi.lbl.gov/public/dr1), including the reprocessed survey-validation deep coadds with visual-inspection truth (arXiv:2208.08516, arXiv:2208.08517).
- Measurement: for spectra failing the standard quality cut, joint inference with a photometric prior, and stacking in cells of colour and magnitude, to recover the redshift distribution of failures.
- Control: degrade deep, visually verified spectra to single-exposure depth and check recovery.
- Result that would matter: whether failures fill part of the 44% of colour space without confident redshifts (arXiv:2309.13109).
- Compute: < $1000 cloud. Prior art: arXiv:2405.16657 treats failures as a systematic to weight away; arXiv:2606.21035 finds unflagged anomalies. Query `abs:"redshift failures" AND abs:DESI AND abs:"emission line galaxies"` returned only arXiv:2405.16657.

### I1 (from C1). Grade the graders

- Data: the published table and cutouts of objects "Removed from the Sample During Visual Inspection" in arXiv:2311.04279 (Appendix B), against the DJA merged NIRSpec table.
- Measurement: how many visually rejected objects now have spectroscopic redshifts above 8.5, and how many retained ones are interlopers.
- Control: random positions; the paper's own 13-confirmed, 1-interloper tally must be recovered.
- Compute: laptop. Limitation: tens of objects. Prior art: none searched for specifically (budget).

### I3 (from C3). Every published lens candidate against every public spectrum

- Data: candidate lists (arXiv:2206.02764, arXiv:2503.15324, arXiv:2505.05032 and the 1,651-system DES sample of arXiv:2510.23782); DESI DR1 spectra.
- Measurement: cross-match, then search residual spectra for a second redshift, the method that built the SLACS sample (arXiv:astro-ph/0511453). Seal a predicted source redshift from colours before reading the spectrum.
- Control: random early-type galaxies matched in redshift and magnitude give the false second-redshift rate.
- Result that would matter: finder purity by grade, ahead of Euclid's forecast 100,000 (arXiv:2503.15324).
- Compute: < $100. Prior art is close: arXiv:2505.16158 did this for HSC candidates and says applying it elsewhere "will yield many more confirmations"; the DESI team is doing its own candidates (arXiv:2509.18089). N = 2.

### I10 (from C10). AGN demographics with the non-detections kept

- Data: eROSITA-DE upper limits (arXiv:2401.17305); DESI DR1 quasars; Legacy Surveys forced WISE photometry (arXiv:1804.08657); Euclid Q1 LRD candidates at z < 4 (arXiv:2503.15323).
- Measurement: X-ray-to-optical relation with survival statistics for all spectroscopic AGN in the eROSITA-DE sky; X-ray weak fraction against Eddington ratio; test whether low-z LRD candidates are X-ray weak.
- Control: random sky positions and stars through the same aperture.
- Compute: laptop. Prior art: not searched adequately (the one catalogue query returned nothing); likely partly done by the eROSITA team. N = 2.

### I8 (from C8) and I11 (from C11). Honest low ranks

- I8: running every public shear data vector under every published choice set is well trodden (arXiv:1808.07335, arXiv:2208.07179, arXiv:2305.17173) and expensive (> $1000). Its value would be as standing infrastructure, not a finding.
- I11: per-object reconciliation of supernova compilations has just been done three times (arXiv:2408.07175, arXiv:2501.06664, arXiv:2511.07517). The remaining question is the low-redshift anchor sample, which needs new data (section 5).

### C12 has no clean inversion on public data

TAC rankings are not public. A partial experiment: for accepted JWST programmes with public abstracts, test whether the stated measurement was already possible from archival data at proposal time. I have not designed a control that would make this more than anecdote. JUDGEMENT: leave it.

---

## 5. WHERE AI WOULD NOT HELP

- **H0 from the distance ladder.** The limiting quantities are the number of SN Ia calibrator hosts within reach and the anchors. JWST subsamples are about a quarter of the HST sample and "produce large sampling differences" (arXiv:2408.11770); CCHP states "Future JWST data will be required" (arXiv:2408.06153). The published data have already been re-cut many ways (arXiv:2007.10716, arXiv:2105.11461, arXiv:2510.23823). More analysis labour on the same photons has low expected yield. JUDGEMENT.
- **Time-delay cosmography.** Eight lenses; the uncertainty is dominated by the mass-sheet degeneracy and is reduced by new stellar kinematics from JWST, Keck and VLT (arXiv:2506.03023).
- **BAO.** Precision is set by volume and number of redshifts (14 million in DR2, arXiv:2503.14738). The analysis is blinded and tested on mocks (arXiv:2404.07282). Outsiders cannot touch DR2 spectra yet in any case.
- **Small-scale lensing and S8.** Data are discarded for theory reasons: DES Y6 must "discard measurements on small angular scales to mitigate baryon feedback" (arXiv:2602.10065); small-scale use "is hindered by uncertainty in the impact of baryon feedback and assembly bias" (arXiv:2202.07440). That is a physics-modelling limit.
- **Photo-z calibration at the faint end.** Needs spectra of faint galaxies in unsampled colour cells (arXiv:1509.03318, arXiv:2309.13109). Analysis can map the hole (I5) but cannot fill it.
- **SED-derived star-formation histories.** With broadband photometry the posterior is set by the prior (arXiv:1811.03637). Trying more priors documents the problem; only spectra constrain it.
- **The physical nature of LRDs.** The review points to future observations to "distinguish between competing scenarios" (arXiv:2512.03130). Demographics can be cleaned up from public data (arXiv:2604.07138 has done much of this); the physics needs deep spectroscopy and theory.
- **Source redshifts for lenses.** Many sources need near-infrared spectra; Keck targeted eight and got six (search summary of arXiv:2509.18086; I did not fetch the record).
- **Supernova low-redshift anchor.** The recalibrated DES sample still rests on "~200 low-redshift SNe from other surveys" (arXiv:2511.07517). A homogeneous low-z sample is a data problem.
- **Inflation and the Dark Ages.** C-Q1 and the cosmology discovery area are instrument-limited (https://www.nationalacademies.org/read/26141/chapter/13).
- **Shear calibration.** Already industrialised and blinded by large teams (arXiv:2012.08567, arXiv:2012.12825). An outside agent re-deriving it from pixels would need more than $1000 of compute and would be redoing the best-staffed step in the field. JUDGEMENT.
- **Telescope allocation.** A social process; AI is already entering as a nuisance (generative-AI disqualifications in JWST Cycle 5, STScI newsletter cited above).

---

## 6. THE TOP THREE

**1. A changing-look AGN rate with a measured selection function (I4).**
Published incidences range from 6 in 24,782 to 9.6% because every search is a discovery list built by eye with no completeness (arXiv:2104.14225, arXiv:2410.22671, arXiv:2609.03232). Build an automated two-epoch pipeline over all SDSS x DESI DR1 pairs; calibrate it by injecting synthetic broad-line fading into real unchanged pairs; publish incidence per AGN per rest-frame year against Eddington ratio. The embarrassing controls are short-gap pairs (rate must be zero) and the fibre-aperture effect (rate must not depend on host angular size). The pipeline must recover the 130 and 116 known objects at its predicted completeness (arXiv:2307.08289, arXiv:2401.01933). Then seal a forecast list for DESI DR2. Specialists would care whether the low-Eddington preference survives. Start tomorrow: download the DR1 redshift catalogue from https://data.desi.lbl.gov/public/dr1 and position-match it to the SDSS spectroscopic object table for objects classed as QSO or broad-line in either.

**2. Quasar variability on 25-year baselines, timed to Gaia DR4 (I6).**
Damping timescales keep rising as baselines lengthen, and the only 20-year study has 190 quasars (arXiv:2201.02762); the timescale-mass relation rests on 67 AGN (arXiv:2108.05389). Gaia DR4 on 2 December 2026 adds per-transit photometry for 2014 to 2020 (https://www.cosmos.esa.int/web/gaia/dr4). Stitch SDSS, PS1, DES, ZTF and Gaia for the 9,248 Stripe 82 quasars (arXiv:2012.12907), cross-calibrating each object through its own spectrum and matched-colour stars. The control is injection of known timescales through the real sampling and offsets; if recovery still tracks baseline, report the null. A sealed forecast is possible: predict each quasar's Gaia-epoch magnitudes from the other surveys before downloading them. Start tomorrow: on release day, cross-match the Stripe 82 quasar list to `gaiadr4.gaia_source` in the Gaia archive and request `epoch_photometry` for the matches.

**3. A shared selection function for public JWST deep fields (I2).**
Each luminosity-function paper rebuilds its own injection simulation (500,000 sources in CEERS, arXiv:2311.04279) and applies a visual cut that removed half its candidates; the uniform public reduction ships no completeness products (https://dawn-cph.github.io/dja/). Run one injection-recovery campaign on the public mosaics and publish recovery tables for named selections, then recompute bright z > 10 number densities field by field. It must first reproduce a team's published recovery fraction and predict the observed spectroscopic interloper rate, or it has failed. Specialists would care whether cross-field differences are sky or selection, which the 2026 community white paper says current programmes cannot settle (arXiv:2611.07027). This is the most valuable of the three and the least certain to finish in weeks. Start tomorrow: download the CEERS NIRCam v7 mosaics and photometric catalogue from the DJA and reproduce the published candidate list's catalogue-stage selection.

---

## 7. WHAT I COULD NOT VERIFY

Search limit. The session's web-search budget ran out after 12 searches. Eight planned searches did not run: changing-look completeness work in 2025-26; DESI DR1 single-fibre lens searches; cross-team JWST luminosity-function comparisons; long-baseline quasar variability beyond the two papers cited; re-tests of periodic quasar candidates with ZTF; Gaia DR4 extragalactic content (replaced by a direct page fetch); Legacy Surveys light-curve documentation; and one on human-inspection studies (replaced by a catalogue query that found arXiv:2301.03670). Prior-art conclusions for I2, I4, I6 and I10 rest on arXiv catalogue keyword queries only and should be re-checked before any work is committed.

Pages that could not be reached (not "nothing found"):
- https://www.legacysurvey.org/dr10/description/ and /dr10/catalogs/ failed DNS resolution twice. The existence and format of per-epoch WISE light-curve columns in Legacy Surveys DR10, and the DR10 mask-bit definitions, are therefore COULD NOT VERIFY. Only the forced WISE photometry described in arXiv:1804.08657 is verified.
- https://des.ncsa.illinois.edu/releases returned only a page title. Whether DES Y6 shape catalogues, Balrog outputs and data vectors are public is COULD NOT VERIFY.

Claims resting on a search-engine summary only, page not fetched by me:
- Euclid DR1 two-stage plan, DR1-Foundation on 12 November 2026 covering about 1,900 deg^2, full DR1 mid-2027.
- DESI DR2 public release "by early 2027".
- JWST Cycle 4 figures (2,377 proposals, 75,138 hours, 8,500 available).
- Rubin: Early Data Preview 2 released 27 July 2026, full DP2 expected October to December 2026, survey start 29 June 2026.
- HST archival-paper share (about half of papers in 2019 per ESA; 2024 share not found).
- The August 2026 Nature paper on a "black hole star" interpretation of LRDs.
- Keck NIRES numbers attributed to arXiv:2509.18086.

Numbers read through the fetch tool's summary of an abstract, not the raw record: the DESI visual-inspection counts in arXiv:2208.08516 and percentages in arXiv:2208.08517; the Euclid Q1 lens numbers in arXiv:2503.15324; the 14-code scatter values in arXiv:2212.01915.

From memory, not checked this session:
- Access URLs for SDSS, ZTF, Pan-STARRS, WISE/NEOWISE, eROSITA-DE, KiDS, HSC and Planck archives.
- That DES observations ended in January 2019 (I cite only the January 2021 DR2 date).
- Which SED code and IMF the COSMOS2020 mass function used.
- Whether any JWST luminosity-function paper simulates its visual-inspection step.
- The fraction of DESI ELG targets that fail to yield a redshift (I believe it is tens of percent; no number was verified, so none is quoted above).
- The claim that automatically produced archive photometry "goes unused" in this area: I found the products but no usage statistics.

Not attempted: galaxy morphology (Galaxy Zoo DESI, arXiv:2309.11425, was fetched but not used), circumgalactic and intergalactic medium (the Galaxies panel's discovery area), cluster cosmology beyond one example, 21 cm, gravitational-wave cosmology (C-Q4), and radio AGN. The map in section 1 is therefore incomplete for D-Q2 and C-Q4.
