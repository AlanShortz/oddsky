> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a hostile review of the survey beside it. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Referee report on `planets.md` sections 4 and 6

Written 2026-11-29. Reviewer stance: sceptical specialist. Scope: the top three (I1, I2, I12) and the next five ranked (I3/I4, I7, I9, I11/I13, I5).

## 0. What I did and did not do (read this first)

**No web search ran.** All four of my first WebSearch calls were refused: the session-wide search budget (200 calls, shared by every agent) was already spent. I did not work around it with search engines, the arXiv/ADS search interfaces, or proxies. So the literature check below is NOT a proper search. It consists of:

- `[V]` **Verified by direct fetch**: I fetched `https://arxiv.org/abs/<id>` and read title, authors, date and abstract. I did this for all 52 arXiv ids cited in `planets.md` (every one resolves to a real paper) and for 15 prior-art papers I recalled from memory and whose ids I could confirm.
- `[Q]` **Live archive queries I ran today** (NASA Exoplanet Archive TAP, ESO `tap_obs`). Scripts and downloads are scratch files in `/tmp/pc_scripts`, `/tmp/pc_data`; not in the repo.
- `[M]` **From memory, not checked today.** Treat as leads, not citations.

Queries I intended to run and could not (these remain open, not negative):
1. "homogeneous reanalysis archival radial velocities all TESS planet candidates non-detections upper limits mass-radius publication bias"
2. "Homogeneous planet masses II Osborne"
3. "uniform reanalysis JWST transmission spectra many planets multiple pipelines population"
4. "main-belt comet occurrence rate detection efficiency synthetic coma injection DECam ZTF ATLAS Pan-STARRS HSC Rubin"
5. TESS per-star detection-efficiency product / SPOC pixel-level injection release
6. frank/galario injection-recovery of rings into archival ALMA visibilities
7. NSC DR2 / ITF survey-simulator or selection-function papers 2025-2026
8. 2025-2026 follow-ups to each of the above (my memory ends mid-2026)

Consequence: every "nobody has done X" below is weaker than it reads. Every "already done" below rests on a paper I actually opened.

---

## 1. Factual errors and mis-citations in `planets.md`

| # | Where | Claim in file | What the source says | Status |
|---|---|---|---|---|
| E1 | 2.4 bullet 3; C8 | DEBRIS M-dwarf rate 2.1%, "about ten times shallower", cited to arXiv:2106.13847 | arXiv:2106.13847 is Villenave et al., *Probing protoplanetary disk evolution in the Chamaeleon II region*, an ALMA Band 6 survey of 29 protoplanetary disks. No debris disks, no Herschel, no M-dwarf rate. `[V]` The closest paper I could verify is Kennedy et al. 2018, arXiv:1803.02832: DEBRIS M-type control rate **1.2%**, sensitivity "about a factor of **two** lower". `[V]` The 2.1% / ten-times figures are, I believe, Lestrade et al. 2025 (A&A, Herschel DEBRIS M-dwarf paper) `[M]`, id not confirmed. | Wrong citation. Numbers unverified. |
| E2 | Rank 1 data | HARPS-RVBank "252,615 RVs of 5,239 stars ... arXiv:2001.05942" | Trifonov et al. 2020 abstract: "more than 212 000 RVs for about 3000 stars". `[V]` The larger numbers belong to the later update (Perdelwitz et al. 2024, A&A 683, A125 `[M]`). | Numbers attached to the wrong paper. |
| E3 | 2.5; Rank 6 prior art | arXiv:2611.14640 is "a November 2026 comparison of six reddening maps", "median absolute deviations near 11 mmag" | It is Lee & Hensley, a SPHEREx 3.3 um PAH reddening map of one 22x22 deg field at the north ecliptic pole. The 11 mmag is the dispersion of every map relative to uniform galaxy counts, not a between-map MAD; "six" is not in the abstract. `[V]` | Mischaracterised. Not all-sky, not a map referee. |
| E4 | 2.4 bullet 1 | "compact-disk surveys report 44% and 55%", arXiv:2610.20393 | Curone et al.: substructure in 4 of 11 (36%), hints in 3 more (64% combined); "~50%" for disks 3 to 30 au. `[V]` 44% and 55% are not in the abstract. | Could not verify the two numbers. |
| E5 | 2.6 C12; Rank 3; section 6C | "the best limits with measured efficiency date from PTF"; "the last rate with measured efficiency is from PTF in 2013" | Hsieh et al. 2015, arXiv:1410.5084 (Pan-STARRS1): 760,475 observations of 333,026 main-belt objects, discovery efficiency upper limit ~70% from missed-discovery counts, **59 MBCs per 10^6 outer-main-belt asteroids, 95% upper limit 96**. `[V]` Larger sample and later than PTF. Also missing: Chandler et al. 2018 SAFARI, arXiv:1807.00831, a DECam search of 11,703 asteroids in 35,640 images, rate 1 in 11,703. `[V]` | Wrong. The file's own single query missed the two most relevant papers. |
| E6 | 2.2; section 6A | "162 unconfirmed TOIs have 10 or more **public** HARPS+ESPRESSO spectra" | ESO ObsCore lists metadata for proprietary data too. Today 7,746 of the 384,151 rows (5,330 HARPS, 2,416 ESPRESSO) have `obs_release_date` after 2026-11-29. `[Q]` Only 2% overall, but concentrated exactly where it matters: 14 of the 53 small-PC TOIs with >= 20 spectra include proprietary spectra. See section 2.1. | Overstated; needs `obs_release_date` filter. |
| E7 | C2 | "One team, one reduction, one spectrum per JWST dataset" is the standard | Carter et al. 2024, arXiv:2407.13893, is a multi-mode uniform benchmark for WASP-39b `[V]`; the ERS WASP-39b papers each compared several independent reductions `[M]`; COMPASS and BOWIE-ALIGN run more than one pipeline as programme policy `[M]`. The evidence the file offers for "optional" is a single hot-Jupiter paper (arXiv:2510.11479, WASP-178b `[V]`). K2-18b is the outlier, not the norm. | Overstated. |
| E8 | Rank 1 prior art | arXiv:2501.14355 and arXiv:2209.09597 are "scattered single-target archive limits" | 2501.14355 is the NCORES programme summary (Armstrong et al.): 35 planets in 18 systems, **and explicit null results for five TOIs** (510.01 marginal; 271.01, 641.01, 697.01, 745.01 no signal), plus a mass-distribution analysis. `[V]` It is the closest prior art to I1 and is a programme, not a single target. 2209.09597 is the HD 22946 validation paper; its abstract contains no RV mass limit. `[V]` | Mis-described; one is irrelevant on its face. |
| E9 | 2.1; C4 | arXiv:2609.37517 ran injections "with the vetting step skipped" | Abstract: "multi-stage vetting including a visual inspection". `[V]` Whether the injections went through vetting is not in the abstract; the file's `[S]` tag stands. Note the paper is itself an instance of C3 (vetting by eye). | Not an error; unverified, and ambiguous as worded. |
| E10 | Sections 4 vs 5 | I7 (disk substructure incl. compact disks) ranked 5th | Section 5 of the same file says: "Compact-disk substructure. Below the beam there is nothing to analyse." | Internal contradiction. |
| E11 | 2.2 | Teske et al. cited only for "publication bias" | The abstract's conclusion is that with a quantitative selection function "the biases causing previous M-R relations to predict fairly high masses at 1 R_earth have been reduced". `[V]` The direction of the I1 answer is therefore already published. | Omission that changes I1's value. |

Things that checked out: TOI disposition counts (8,175 rows; PC 4,828, CP 822, KP 609, FP 1,322, FA 98, APC 494, plus 2 rows with null disposition the file does not mention) `[Q]`; ESO counts (356,128 HARPS spectra / 9,708 targets; 28,023 ESPRESSO / 1,836) `[Q]`; COUNTESS 115 of 159 `[V]`; TKS 126 / 58 / 9,204 `[V]`; LEO-Vetter quotes `[V]`; Waszczak 66% and 33 per million `[V]`; Active Asteroids 8,300 / 430,000 / 16 `[V]`; Ho & Van Eylen 431 `[V]` (the "1,272" not in abstract); K2-18b and WASP-39b quotes `[V]`; COMPASS 5% / 12% `[V]`; Cerati 36.2% of 931 and "no validated selection function" `[V]`; Pagés Navarrete 28 duo-transits, about two in HZ `[V]`.

Not checked by me: Astro2020 quotations, JWST Cycle 4 and ALMA Cycle 12 statistics, Guerrero et al. numbers, all ISM numbers other than E3, Bae et al. "2% of 256".

---

## 2. The top three

### 2.1 Rank 1 / A. The RV file drawer (I1)

**Already done?** In parts, and the parts cover most of the claimed novelty.
- Publishing every posterior including nulls: Marcy et al. 2014, arXiv:1401.4195 (42 Kepler planets, non-detections included, negative masses reported) `[V]`. Hierarchical M-R fit that uses them: Wolfgang, Rogers & Ford 2016, arXiv:1504.07557 `[V]`.
- Uniform analysis of everything a survey observed, detections or not: TKS, arXiv:2405.14786 (126 planets and candidates, 58 at >= 5 sigma, i.e. 68 that are not) `[V]`; Bonomo et al. 2023, arXiv:2304.05773 (38 Kepler/K2 systems, 3,661 HARPS-N RVs) `[V]`.
- Ex-ante selection function and the resulting shift in M-R: Magellan-TESS, arXiv:2011.11560; result: the high-mass bias at 1 R_earth "reduced" `[V]`.
- Homogeneous refit of public HARPS RVs with K for every model released "for other groups to perform demographics studies": Osborne et al. 2025, arXiv:2411.12723 `[V]`. The title says "I"; I could not search for II.
- Null results from the largest HARPS small-planet programme: NCORES, arXiv:2501.14355 `[V]`.
- Not found by me (and I could not search): an archive-wide census of **unpublished** TOI RV time series. That specific thing may be new.

**Why a specialist expects it to disappoint.** I re-ran the cross-match today (20 arcsec, per-spectrum, `[Q]`). I get 161 / 98 / 53 PC TOIs at N >= 10 / >= 20 / >= 20 and R < 4 R_earth (file: 162 / 103 / 54), so the headline reproduces. Then I opened the 53:

| Cut applied to the 53 small-PC TOIs with >= 20 spectra | Left |
|---|---|
| Start | 53 TOIs, 44 hosts |
| Host already has a confirmed planet in `pscomppars` (the "PC" is a sibling or a stale label) | 19 removed |
| >= 20 spectra taken **after** the TOI alert, and no confirmed planet in system | 27 |
| ... and none of the spectra still proprietary | 17 |
| ... and catalogue period is real (not a 700 to 1,800 d single/duo-transit placeholder: TOI-4353.01, 4191.01) | **15 TOIs, 13 hosts** |

- The 15: TOI-119.01/.02, 210.01, 215.01, 233.01, 279.01, 458.01, 723.01, 1027.01/.02, 2479.01, 2494.02, 2673.01, 3494.01, 4309.01. I could not check the literature for each (no search), so 15 is still an upper bound.
- Eight of the 53 have **zero** spectra after the TOI alert (e.g. TOI-6713.01 = HD 104067, 86 spectra all pre-TESS; 6266.01, 6978.01, 6263.01). These are bright stars from the old HARPS volume-limited programmes (072.C-0488, 183.C-0972) on which TESS later flagged a ~1 R_earth candidate. They are legitimate blind-RV limits but they are not a "file drawer".
- Most of the remaining spectra come from programme ids 1102.C-0249, 1102.C-0923, 106.21TJ, 108.21YY, 110.24xx, 111.254R, 112 to 117.xxxx, i.e. active dedicated TOI follow-up programmes from 2019 to 2026 (the first two are, from memory, NCORES and KESPRINT `[M]`). Data from P110 to P117 are one to three years old. A mass paper normally appears two to four years after the last spectrum. This is a work-in-progress queue owned by named teams, not a drawer.
- **Thirteen systems cannot move a mass-radius relation** that already has more than a hundred small planets with masses. The proposed headline measurement ("M-R with and without the significance cut") has no statistical power at this N.

Physics and systematics the naive version gets wrong:
1. **A null K on an unvalidated candidate is not a low mass.** A PC with no RV signal is either a low-density planet, or a blended eclipsing binary / wrong-star transit (TESS pixels are 21 arcsec) that produces no reflex motion on the target. Putting unvalidated nulls into M-R biases it **low**. Every TOI must pass validation (high-resolution imaging, centroid, statistical validation) before its K enters a population fit.
2. **"Fixed, preregistered activity model" at N = 10 to 20 is not a model.** A GP with four or five hyperparameters on 15 points either absorbs the planet or manufactures one; Osborne et al. show K moves with the GP and with the eccentricity prior even with good data `[V]`. At N < ~30 the honest option is white-noise jitter plus a linear trend, and a statement that K is conditional on that.
3. **Unmodelled companions.** These are mostly multi-planet systems. Fitting one K at one ephemeris while a non-transiting 5 M_earth planet sits at another period (as NCORES found in TOI-510 `[V]`) biases K in either direction.
4. **Instrument offsets.** HARPS 2015 fibre change gives a spectral-type-dependent jump from +14 to -3 m/s `[V, Trifonov 2020]`; ESPRESSO has its own 2019 and 2020 discontinuities `[M]`; DRS CCF RVs use a mask that may not match the star. Each costs a free offset, which at N = 20 is a large fraction of the information.
5. **Optional stopping.** Teams stop when the detection clears threshold or when the target looks hopeless. Posteriors conditional on the data are still valid, but a population built from them inherits the stopping rule. The file states this; it is the dominant residual bias, not a footnote, and it is why MTS fixed the rule in advance.
6. **Control (b), scrambled ephemerides, is weak**: activity and aliases are periodic, so scrambled-phase K is not zero-mean with the white-noise width. Use injection of Keplerians into the real time stamps and residuals instead.

**The version that would make a specialist sit up.**
- Not M-R. **Measure the publication process itself.** For every transiting-planet host with >= N RVs in any public archive, record date of last spectrum, date of mass paper (or none), and the K/sigma obtainable from the public data at the time observing stopped. Fit a time-to-publication survival curve as a function of K/sigma. If low-significance targets take measurably longer or never appear, that is a direct, quantitative measurement of C1 that nobody can dismiss as a modelling choice. It needs no activity model beyond a simple one, and it works with small N per star.
- To have any population power, widen beyond ESO: HARPS-N (TNG archive), HIRES (KOA), NEID, CARMENES DR1, and include Kepler/K2 hosts. The file did not verify access to any of these.
- **Decisive control:** blind recovery, from the same public spectra, of K for ~30 published NCORES/KESPRINT/TKS planets, with the comparison sealed before unblinding; plus injected Keplerians at the published K into real residuals to show the estimator is unbiased at the actual N and sampling. If blind recovery scatters by more than the quoted errors, stop.

**Verdict: WORTH A PILOT, with the headline claim retracted.** "Nobody has counted what sits unpublished" may be true; "the count is 54" is not: it is about 15 TOIs after obvious cuts. First week: (1) literature status for the 15 TOIs and the 19 "sibling" TOIs; (2) pull DRS CCF RVs for 30 published systems and run the blind-recovery control; (3) extend the census to HARPS-N and KOA and report the real N; (4) decide go/no-go on N: below ~40 validated unpublished systems, publish the census and the survival curve only.

### 2.2 Rank 2 / B. The JWST reduction ensemble (I2)

**Already done?** Per planet yes, per mode partly, across the archive not that I could verify.
- Multi-reduction, multi-mode benchmark: Carter et al. 2024, arXiv:2407.13893 (WASP-39b, four modes, uniform) `[V]`.
- Reduction-variance studies: Schmidt et al. 2025, arXiv:2501.18477 (60 treatments, K2-18b) `[V]`; Roy-Perez et al. 2026, arXiv:2602.06722 (six reductions, WASP-39b PRISM) `[V]`; Sarkar et al. 2024, arXiv:2405.06737 `[V]`; Luque et al. 2025, arXiv:2505.13407 (three pipelines, K2-18b) `[V]`.
- Uniform cross-planet noise analysis in one mode: Gordon et al. 2025, arXiv:2511.18196 (seven G395H targets, new trace-PCA systematics model, error bars 5% / 12% above prediction) `[V]`. This is the direct ancestor of the useful version of I2.
- Uniform cross-planet survey with one method: Binet & Madhusudhan 2026, arXiv:2609.05264 (10 MIRI LRS) `[V]`.
- Population-level JWST trend papers and any 2026 archive-wide multi-pipeline reanalysis: `[M]` I believe at least one population paper exists (Fu et al. 2025) but could not confirm; **not searched**.

**Why a specialist expects it to fail.**
1. **The spread of three pipelines is not a covariance.** Eureka!, exoTEDRF, ExoTiC-JEDI and Tiberius are not exchangeable draws from a distribution of valid reductions. They share Stage 1 of the STScI `jwst` pipeline and the same reference files, so their spread misses the common-mode error (non-linearity, charge migration, flat field, wavelength solution) and is inflated by whichever member is misconfigured. Three members times a small grid gives a covariance matrix of rank a few for hundreds of wavelength channels. Calling that "a reusable systematic term" will not survive a referee.
2. **The known sensitive choices are mode-specific and already known.** Group-level 1/f subtraction and saturation for PRISM; NRS1/NRS2 offset for G395H; order overlap and background step for SOSS; early ramp and the shadowed region for MIRI LRS. A grid over them rediscovers the published list unless it yields a number per mode that people will adopt.
3. **"Re-run the published retrieval" is often impossible.** Several of the contested claims use retrieval codes that are not public, and "significance" is a property of the model set compared, not of the spectrum. The proposed output table ("significance before and after") will be attacked on the retrieval, not the reduction.
4. **The proposed injection control does not test the failure mode.** Multiplying out-of-transit integrations by a model transit injects after the detector physics. The disagreements arise in ramp fitting, non-linearity and 1/f, which act on groups. The injection must be at group level in the uncal ramps with the non-linearity inverted, and even then it cannot reproduce charge migration.
5. **The "no-transit split" null barely exists.** Out-of-transit baselines are one to two hours. There are only a few no-planet TSOs (commissioning and calibration stars) `[M]`.
6. **Stellar contamination and limb darkening** are often larger than reduction variance for M-dwarf hosts; the file concedes the first.
7. **Practicalities.** A few hundred visits of uncal data is terabytes, Stage 1 is memory-hungry, and per-mode configuration is weeks of expert time per mode. The $1,000 estimate is for compute only; the binding cost is the expert.

**The version that would make a specialist sit up.**
- One mode only: NIRSpec G395H (most small-planet visits, simplest systematics, COMPASS as a published comparison).
- The measurement is **repeat-visit consistency**: many planets have two to four visits in the same mode. For each pipeline, test whether visit-to-visit differences per channel are consistent with the quoted errors, across all public multi-visit targets. That is an empirical noise floor that needs no ground truth, no retrieval, and no exchangeability assumption, and it directly ranks pipelines and settings. Add the NRS1/NRS2 offset distribution across all visits.
- **Decisive control:** group-level injection of a spectrum chosen and sealed by someone outside the reducing agents, recovered blind by each pipeline; and reproduction of Gordon et al.'s seven spectra and their 5% / 12% numbers before touching anything new.

**Verdict: NAIVE as written; WORTH A PILOT in the one-mode, repeat-visit form.** First week: reproduce one COMPASS G395H target end to end with two pipelines and match the published spectrum within errors; list every public multi-visit G395H target from MAST; if the reproduction fails in a week, the project lacks the expertise and should stop. Nobody has done the archive-wide version because the people able to configure four pipelines per mode are the same forty people writing the single-planet papers, not because nobody thought of it.

### 2.3 Rank 3 / C. Active-object occurrence with injected comae (I12)

**Already done?** More than the file says.
- PTF, efficiency measured against 115 real comets: Waszczak et al. 2013, arXiv:1305.7176 `[V]`.
- Pan-STARRS1, 333,026 objects, efficiency bounded, rate 59 (upper limit 96) per 10^6 outer-belt asteroids: Hsieh et al. 2015, arXiv:1410.5084 `[V]`. **Missed by the file.**
- DECam, automated cutout pipeline, 11,703 asteroids, rate 1 in 11,703: Chandler et al. 2018, arXiv:1807.00831 `[V]`. **Missed by the file**; it is the same pipeline that later fed Active Asteroids.
- Injected-tail limits: Sonnett et al. 2011, arXiv:1108.3095 `[V]`. CFHT searches by Gilbert & Wiegert 2009, 2010 `[M]`.
- Deep learning on ZTF with measured recall: Tails, arXiv:2102.13352 `[V]`.
- Not verified, not searched: any 2025-2026 ATLAS, ZTF, HSC or Rubin activity-rate paper. Rubin is already producing discoveries (the file's own source, arXiv:2611.14330, lists 17 Rubin-discovered objects `[V]`), so "within a few years" understates how soon this is superseded.

**Why a specialist expects it to be uninteresting.**
1. **The answer is known to within its own error bar.** Every search gives ~1 in 10^4, i.e. tens per million, with a handful of detections. Active Asteroids found 1 MBC and 3 MBC candidates in 430,000 thumbnails `[V]`. A DECam rate with a proper efficiency curve will be based on N of order 1 to 5 and will be an upper limit overlapping Hsieh et al. No formation model is waiting on a factor of two here.
2. **"Active fraction" is not a property of an asteroid.** MBC activity is transient and concentrated near perihelion (Hsieh et al. `[V]`). The observable is active time per orbit, so the rate depends on the true-anomaly coverage of the archive. Heterogeneous PI-driven DECam pointings have no defined cadence, so the denominator is a per-object, per-epoch window function the proposal does not mention.
3. **Injected comae are the wrong morphology.** Most MBCs show a thin tail with little or no coma, with position angle set by the antisolar and anti-velocity directions. Efficiency against a symmetric 1/rho coma will be optimistic and irrelevant. Injection needs syndyne/synchrone dust models at the actual geometry of each exposure.
4. **Field stars are the wrong false-positive control.** The asteroid trails during the exposure; stars do not (or the reverse if tracked). The null is a trailed-PSF model, as Waszczak and Hsieh both note `[V]`. Real false positives are background galaxies under the moving object, diffraction spikes, ghosts and CCD edge effects, none of which matched-magnitude stars reproduce.
5. **Known-object selection.** "Every known main-belt asteroid" is biased to large, inner-belt, high-albedo bodies, whereas MBCs are small outer-belt objects near the DECam limit. The rate must be quoted per size and per semimajor-axis bin, which divides N of order 3 further.
6. **The volunteer set is not ground truth for negatives.** It labels 16 positives; the 430,000 non-detections have unknown efficiency, which is the whole problem.

**The version that would make a specialist sit up.**
- A **per-perihelion-passage** activity rate for outer-main-belt objects (and separately for members of the Themis/Lixiaohua families where MBCs cluster `[M]`), with the window function computed per object. That is the number models of ice survival predict.
- Or drop morphology: a catalogue-level **photometric-excess** search (brightening relative to the H,G phase curve near perihelion) on ZTF/ATLAS/Gaia photometry for 10^6 objects, which Waszczak et al. announced as a follow-up `[V]` and which is cheap. Not searched for prior art.
- **Decisive control:** blind recovery of every known MBC apparition that falls in the footprint (there are ~15 to 20 known MBCs `[M]`; expect a handful of apparitions), reported as k of n with the injection-predicted efficiency for those same frames. If prediction and recovery disagree, the efficiency curve is wrong.

**Verdict: NAIVE as pitched** (novelty claim rests on a missed literature; result is a foregone upper limit; Rubin is already observing). A pilot is defensible only as the photometric-excess variant or as a method paper explicitly aimed at Rubin data. First week if pursued: reproduce SAFARI's 11,703-object result from the same public images, and count how many known-MBC perihelion apparitions DECam and ZTF archives actually contain; if fewer than ~10, stop.

---

## 3. The next five

### 3.1 Rank 4. Shared TESS selection function (I3/I4)

- **Prior art** `[V]`: Kepler's version is Christiansen et al. 2020, arXiv:2010.04796 (pixel-level injection through the full pipeline); LEO-Vetter, arXiv:2509.10619 (public, built for exactly this; 91% completeness, 97% reliability on simulated data; ~200,000 M dwarfs searched); COUNTESS I, arXiv:2606.13789 (pipeline "establishing a foundation for future demographic studies"). `[M]`: pterodactyls, DTARPS, TIaRA, and the per-paper campaigns the file lists. Not searched: whether a per-star product was released in the second half of 2026.
- **Why it fails.** Detection efficiency is a property of a pipeline (light-curve product x detrending x search x vetter), not of a star. A per-star table is reusable only by someone who adopts the matching catalogue, so the deliverable is really "become a TESS planet-search team". Injection into SPOC/QLP light curves skips the systematics correction that suppresses long, shallow transits; Kepler needed pixel-level injection for that reason `[V]`. Reliability is harder than completeness for TESS: 21 arcsec pixels make nearby eclipsing binaries the dominant contaminant, and there is no agreed analogue of Kepler's inversion and scrambling tests. The proposed control (Kepler-field overlap) only constrains giant planets, where TESS has sensitivity.
- **Sit-up version.** A small, well-defined star sample (a CVZ, or volume-limited M dwarfs) with catalogue, per-star completeness grid and reliability released together, and the hot-Jupiter rate (0.4 to 0.6% for FGK, well measured `[M]`) recovered as the control.
- **Verdict: NAIVE for an outside group.** The file's own scores (novelty 2, feasibility 2) and its remark that the LEO-Vetter group "is plainly heading there" are correct. Do not start.

### 3.2 Rank 5. Substructure occurrence corrected for resolution (I7)

- **Prior art** `[V]`: Bosschaart et al. 2026, arXiv:2602.12906 (complete sample of 730 disks; frank + galario; ~91%, up to ~98% in extended disks); Guerra-Alvarado et al. 2025, arXiv:2503.19504 (near-complete high-resolution library of 73 Lupus Class II disks with visibility modelling; two-thirds smooth and compact); Curone et al. 2026, arXiv:2610.20393 (11 smallest Lupus disks at 2 au resolution, plus the detection rate versus size restricted to disks resolved by >= 3 beams); Jennings et al. 2021, arXiv:2103.02392 (super-resolution visibility fits of DSHARP); Hendler et al. 2020, arXiv:2001.02666; van der Marel & Mulders 2021, arXiv:2104.06838; Bae et al. PPVII, arXiv:2210.13314.
- **Why it fails.** The demographic statement the proposal aims at was published this year by the people who took the data. What remains (disks under ~10 au) is limited by resolution and optical depth, as Curone et al. say `[V]` and as section 5 of the file says. "Correcting" occurrence by injecting rings below the beam requires a prior on ring width and contrast at unresolved scales; the corrected number is that prior. Practically, calibrated visibilities must be regenerated per project with the matching CASA version, then self-calibrated: terabytes and per-dataset judgement.
- **Verdict: ALREADY DONE** for extended disks (arXiv:2602.12906, 2503.19504, 2610.20393); the compact-disk remainder is photon- and resolution-limited. Drop.

### 3.3 Rank 6. Sealed-prediction referee for reddening maps (I9)

- **Prior art** `[V]`: Schlafly & Finkbeiner 2011, arXiv:1012.4804, is this experiment: reddening measured as observed minus spectroscopically predicted colour for SDSS stars, used to test and recalibrate SFD. Sun et al. 2022, arXiv:2204.01521, repeats it with ~2 million LAMOST + Gaia stars and maps the spatially dependent biases of SFD and three Planck maps against dust temperature and beta. Mudur et al. 2023, arXiv:2212.04514; Zhou et al. 2025, arXiv:2409.05140 (DESI); Lee & Hensley 2026, arXiv:2611.14640 (galaxy-count test, one field).
- **Why it is uninteresting.** The maps are frozen public files, so there is nothing to seal on their side; sealing the scoring set adds procedure, not information. The method is circular at the level that matters: intrinsic-colour zero points are calibrated on stars declared unreddened by some map, usually SFD. 2D emission maps give total column and 3D maps give column to the star, so they are only comparable for stars beyond the dust, which needs the 3D map being tested. A |b| > 60 null assumes the answer. R(V) varies (the file cites Zhang & Green), so a single colour excess is not a single E(B-V).
- **Sit-up version.** A test that does not use stars from the same family as the maps: extragalactic colour or count cross-correlations per map over the full sky, extended to the 3D maps integrated to infinity. Chiang's and Lee & Hensley's tests are of this type.
- **Verdict: ALREADY DONE** (arXiv:1012.4804; arXiv:2204.01521).

### 3.4 Rank 7. Selection function for archival multi-year linking (I11/I13)

- **Prior art** `[V]`: Bernardinelli et al. 2022, arXiv:2109.03758: DES six-year search, 815 TNOs, complete to r ~ 23.8, and it "present[s] software for simulating our observational biases". That is a validated selection function for multi-year DECam linking, on the homogeneous half of the DECam archive. Sorcha, arXiv:2506.02804 (general survey simulator, adaptable to other surveys). Holman et al. 2018, arXiv:1805.02638; Rodríguez et al. 2024, arXiv:2401.01202; Cerati 2026, arXiv:2611.14330 (36.2% of 931 known objects; "no follow-up or validated selection function"). `[M]`: OSSOS simulator, DEEP.
- **Why it fails.** Injecting synthetic objects into a detection **catalogue** measures only the linker. The losses that set the selection function are upstream: per-exposure depth, trailing, blending, chip gaps and the source extractor's threshold, in images taken by hundreds of PI programmes with no common cadence. For the ITF it is impossible in principle: the ITF contains what surveys chose to submit, and their detection efficiencies are not public. And a selection function is only worth having for a catalogue of confirmed objects; 273 candidates without follow-up cannot be debiased into a population.
- **Sit-up version.** Image-level injection on a homogeneous non-DES subset (e.g. DECaLS or DELVE footprints `[M]`), with the DES Y6 catalogue and the DES simulator as the external check: predicted versus actual recovery of DES TNOs, per magnitude bin.
- **Verdict: NAIVE** as specified (catalogue-level injection; ITF). The homogeneous case is done (arXiv:2109.03758).

### 3.5 Rank 8. Periods for few-transit candidates (I5)

- **Prior art** `[V]`: Pagés Navarrete 2026, arXiv:2611.03019 (all 187 TOIs with P = 0 or P >= 200 d, through Sector 107, blind recovery of 12 published periods, injection tests, alias-marginalised probabilities released); Hawthorn et al. 2024, arXiv:2310.17268 (85 duotransit candidates). `[M]`: MonoTools (Osborn), the CHEOPS duotransit programme, NGTS monotransit follow-up, the TESS single-transit working group.
- **Verdict: ALREADY DONE** (arXiv:2611.03019). The file says the same. A sealed-prediction replication against future sectors is cheap and harmless but is not a result.

---

## 4. Overall

1. The ranking formula multiplies by "chance not already done", and that factor was estimated from one query per idea. For I12 the single query missed the two most relevant papers (Hsieh 2015, Chandler 2018); for I1 it mis-described the nearest one (NCORES). Novelty scores of 4 for I1 and I12 should be 3 and 2.
2. The strongest asset in the file is not any of the eight experiments. It is the `[Q]` cross-match in 2.2, and it has not been looked at: 53 becomes about 15 once sibling planets, pre-TESS spectra, proprietary data and placeholder periods are removed.
3. Two of the eight (I1, I2) have a version worth a week. Both versions replace a population claim that needs large N or expert configuration with a measurement of the process: time-to-publication versus K/sigma for I1, repeat-visit consistency for I2. Neither is "STRONG".
4. Nothing here earns STRONG. In each case where "nobody has done it", the reason is one of: the sample is too small to matter (I1), the labour is expert-limited rather than hours-limited (I2, I3/I4), or the instrument that makes it moot is already on sky (I12).

## 5. What I could not verify

- Everything tagged `[M]`, including: Perdelwitz et al. 2024 RVBank numbers; Lestrade et al. 2025 as the true source of 2.1%; PI/programme identities for ESO programme ids; ERS multi-reduction practice; the existence of Fu et al. 2025 and of "Homogeneous planet masses II"; Gilbert & Wiegert; number of known MBCs; hot-Jupiter rate; DECaLS/DELVE suitability.
- Literature status of the 15 residual TOIs in 2.1.
- Any paper from July to November 2026 other than the ones the file cites.
- Full texts: I read abstracts only, for every paper cited here.
- The RVBank web page (fetch returned nothing).
