> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a hostile review of the survey beside it. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Referee report on stars.md, sections 4 and 6 (I-1 to I-8)

Written 2026-11-29. Reviewer stance: sceptical specialist.

## 0. Read this first: how the literature check was actually done

**The web search tool refused every query I sent** (session search budget exhausted; eight queries attempted, none
executed). I did not work around it. So this is NOT a proper ADS/arXiv search. What I did instead:

- Recalled the prior art from my own knowledge of the field, then **fetched arXiv abstract pages by id** to confirm
  the paper exists and says what I remember. Items so confirmed are tagged **[F]** (fetched today, abstract only,
  through a summarising fetch tool).
- Items tagged **[M]** are from memory only: the paper exists to the best of my knowledge, but I did not confirm
  the id or content today. Two ids I guessed from memory were wrong (they resolved to unrelated papers), so treat
  every [M] id as unverified; where I had no reliable id I give author/year only.
- Queries that were attempted and not executed (re-run them before acting on any "not done" statement):
  1. PHAT artificial star tests completeness as function of stellar density applied to M33 PHATTER
  2. analytic prediction crowding limit photometric completeness surface brightness (Olsen, Blum, Rigaut 2003)
  3. machine learning emulator artificial star tests completeness HST JWST Roman 2025 2026
  4. Gaia DR3 non-single star astrometric orbits spurious false positive scan-angle alias validation
  5. Gaia DR3 SB1 orbits validation spurious fraction LAMOST GALAH
  6. close binary fraction metallicity delta-RVmax APOGEE Badenes Mazzola Moe
  7. DESI Milky Way Survey binary fraction radial velocity variability repeat observations
  8. binaries from comparing RAVE and Gaia radial velocities; LAMOST few-epoch binary fraction

Consequence: my "ALREADY DONE" verdicts are well supported (I confirmed the papers). My statements that something
has NOT been done are weak, and weakest for work from 2025-26, which I could not search at all.

Pages fetched today: ESA release page; ESA DR3 known-issues page; arXiv 2405.19135, 2608.24556, 2411.12987,
2605.23802, 2401.00049, 2508.08374, 2504.11528, 1711.00660, 2007.09059, 1808.02116, 2206.11275, 2212.11971,
2207.08832, 2305.08623, 1606.06182, 1708.02617, 2308.04546, 2311.03009, 2312.03162, 2205.02846, 2208.09335,
1602.04861, 2106.07653, 2206.05726.

## 1. Verdicts at a glance

| Rank | Experiment | Verdict |
|---|---|---|
| 1 | I-1 transferable completeness from ASTs | NAIVE as written; WORTH A PILOT if redesigned |
| 2 | I-2 sealed audit of DR3 orbits vs DR4 | WORTH A PILOT (cheap, clock-limited); the stated control is void |
| 3 | I-3 few-epoch RV binaries across surveys | ALREADY DONE in its core; one narrow niche may remain |
| 4 | I-4 isochrone residuals, 4,105 clusters | NAIVE as a scale-up |
| 5 | I-5 cluster age reconciliation | ALREADY DONE in kind; a service, not a result |
| 6 | I-6 RUWE multiverse on the WD LF | NAIVE; rests on a factual error |
| 7 | I-7 wide-binary gravity replication | ALREADY DONE, many times |
| 8 | I-8 HSC vs DOLPHOT for TRGB | NAIVE |

None is STRONG. The file's ranking formula rewards "chance not already done", but that factor was estimated from
one web query per idea, and for I-3, I-5 and I-7 it is wrong.

## 2. Factual errors and misstatements in stars.md

1. **The ESA "known-issue list of confirmed DR3 false positives" is four stars.** The ESA page lists exactly four
   sources with false-positive astrometric orbits in `nss_two_body_orbit` (WD 0141-675, HIP 64690, 54 Cas,
   HIP 66074), caused by "a software bug", and says a further internal check of substellar-companion candidates
   found no more [F: https://www.cosmos.esa.int/web/gaia/dr3-known-issues]. stars.md (I-2 control, section 6 item
   2) treats this as a validation set that "must be recovered blind". A four-object set cannot validate a
   classifier, and a software bug is not predictable from period or RUWE.
2. **"Score every DR3 orbit" against epoch astrometry conflates catalogues.** The ~800,000 figure is all
   non-single-star solutions. Astrometric orbital solutions number about 165,500 [F: Halbwachs et al.,
   arXiv:2206.05726]. The rest are accelerations, spectroscopic and eclipsing solutions, which epoch astrometry
   does not grade. (Row count of `nss_two_body_orbit` itself, ~443,000, is [M].)
3. **"Roughly 200,000 APOGEE DR16 sources never enter binary statistics" is false.** The APOGEE close-binary
   statistics that the file uses as its own control were derived with the maximum-RV-shift statistic, which needs
   only two visits: Badenes et al. 2018 [F: arXiv:1711.00660; the two-visit minimum is [M], the abstract does not
   state it], Moe, Kratter & Badenes 2019 [F: arXiv:1808.02116], Mazzola et al. 2020, 41,363 dwarfs and subgiants
   [F: arXiv:2007.09059]. The >=3-visit cut belongs to one orbit-sampling catalogue, not to the field. Also
   unverified in the file: how many of the dropped stars had exactly two visits rather than one. One-visit stars
   carry no within-survey variability information at all.
4. **I-6 misdescribes Rix et al. 2021.** It is a tutorial with a worked example on Gaia EDR3 (not DR3), selecting
   on magnitude, colour, parallax and the astrometric fidelity parameter; the abstract does not mention RUWE
   [F: arXiv:2106.07653]. It is not "a widely used DR3 measurement" and there is no RUWE-based published number to
   reproduce.
5. **Harris & Speagle 2024 is understated.** It is not "within one image set": it is tested on two HST datasets
   (NGC 1275 clusters, NGC 3377 halo stars), and the network already takes magnitude, colour, sky noise and
   crowding together as inputs, with public code (COINTOSS) [F: arXiv:2405.19135]. That is I-1's feature design
   minus the cross-programme test.
6. **"Flagship surveys run ASTs on a percent-level sample of their footprint"** rests on the 2014 PHAT catalogue
   paper only. Later PHAT science papers (recent and ancient SFH maps, cluster work) ran their own, much larger,
   AST sets per region [M; the abstract of arXiv:1708.02617 does not give AST counts, so COULD NOT VERIFY today].
   If so, far more public or obtainable ASTs exist than the file assumes, and the "1.5%" framing is out of date.
7. **I-3 control (b) is physically wrong** (see I-3 below): same-survey and cross-survey pairs should not give the
   same detected binary fraction even with perfect zero points.
8. Minor: the Mira reference is Templeton, Mattei & Willson 2005, three authors [M]. The scan-law alias formula
   quoted in I-2 is not in the abstract of the Holl et al. scan-angle paper [F: arXiv:2212.11971]; it remains
   unverified. The 5.8 is plausibly 365.25 d / 63 d (spin-axis precession) [M].

Checked and correct: DR4 on 2 December 2026 from 66 months, DR5 not before end of 2030
[F: https://www.cosmos.esa.int/web/gaia/release]; the ids and descriptions of arXiv 2411.12987, 2605.23802,
2401.00049, 2508.08374, 2504.11528, 2608.24556, 2208.09335 [F].

## 3. The top three

### I-1. Transferable completeness model from public ASTs

**Already done?** Not this exact test, as far as I can tell without a search. Adjacent work:
- PHAT itself assigns completeness across the survey from six AST fields by local stellar density; the file says so.
  That is already a transfer model with one feature.
- Harris & Speagle 2024: neural completeness with sky and crowding inputs, two HST programmes [F: 2405.19135].
- The BEAST builds a per-star noise model including crowding bias for PHAT [F: arXiv:1606.06182; that it is
  derived from ASTs binned by flux and source density is [M]].
- The Gaia DR3 selection function is exactly "completeness predicted from one crowding proxy, calibrated in one
  place, applied everywhere" [F: arXiv:2208.09335].
- Analytic crowding-limit predictions from surface brightness, luminosity function and resolution: Olsen, Blum &
  Rigaut 2003 [M, no id]. Injection-recovery emulation in wide-field surveys (DES Balrog and its emulators) [M].

**Why a specialist expects it to be uninteresting.**
- M31 to M33 is not a transfer test. PHATTER was built as a copy of PHAT: same cameras, filters, exposure
  strategy, DOLPHOT set-up, team. The only things that change are distance modulus (~0.2 mag), the mix of stellar
  populations, and the density range. Success would be an interpolation; nobody would be surprised.
- In the crowding-limited regime, recovery of a star depends on the luminosity function of its neighbours, not on
  their number. "Local stellar surface density" counted to a fixed magnitude means different things in an old
  bulge and a star-forming disc. That is the physics the naive feature set misses, and where a M31-trained model
  would fail on M33 for a reason already understood.
- PHAT photometry is simultaneous over six bands with detection on the stack. Recovery in F475W depends on the
  star's flux in the other bands. A model in "magnitude and colour" of one filter pair does not capture that.
- The 50% completeness magnitude is the easy number. CMD fitting needs the whole kernel: bias, non-Gaussian and
  asymmetric scatter, correlated between bands, with blending making stars brighter. A model that gets the 50%
  limit to 0.1 mag can still wreck a star formation history.
- The real unknowns for "arbitrary archival fields" are DOLPHOT parameter choices, CTE at the epoch, dither
  pattern, number of exposures, PSF library version. None varies inside PHAT+PHATTER, so nothing can be learned
  about them from those two surveys.
- ASTs for one ordinary ACS field are cheap by 2026 standards (hours to a day on a cloud node). The rationing the
  file quotes is 2014 cost at Treasury scale. The labour saved for a single-field programme is small.

**What would make a specialist sit up.** A model trained on PHAT+PHATTER that predicts the AST results of a
programme taken with a different strategy (single-orbit TRGB snapshots, deep ultra-faint-dwarf fields, a different
camera) and, crucially, yields the same star formation history as the real ASTs within the quoted random errors.
Science-level equivalence, not a completeness curve.

**Decisive control.** A dumb two-term baseline: photon-noise limit from the exposure-time calculator plus an
analytic crowding limit from surface brightness and an assumed luminosity function. If the learned model does not
beat that baseline out of distribution, it has learned nothing that was not known in 2003. Second control: run
MATCH (or equivalent) on one field with real versus predicted ASTs and compare the SFH.

**Verdict: NAIVE as written; WORTH A PILOT redesigned.** First week: (1) download both AST sets and confirm the
DOLPHOT parameters are identical; (2) build the analytic baseline; (3) do M31 to M33 sealed, reporting the learned
model against the baseline, split by old versus young fields; (4) locate one non-PHAT public AST set, or run ASTs
on one such field, as the real test. If step 3 shows the baseline is as good as the model, stop.

### I-2. Sealed audit of DR3 astrometric orbits before DR4

**Already done?** The pieces, yes; the sealed forecast, probably not (unsearched).
- DPAC processing and filtering of astrometric orbits [F: Halbwachs et al., arXiv:2206.05726]; scan-angle spurious
  signals [F: Holl et al., arXiv:2212.11971].
- External validation of spectroscopic orbits with LAMOST and GALAH, with a per-orbit probability score and a clean
  sample of 91,740 from 181,327 [F: Bashi et al., arXiv:2207.08832]. A per-solution reliability score for DR3
  orbits therefore already exists for the spectroscopic half.
- Follow-up of astrometric planet candidates: three of five were double-lined binaries [F: Marcussen & Albrecht,
  arXiv:2305.08623]. All three full Gaia orbits in a 156-companion sample were spurious because the true periods
  are long [F: An et al., arXiv:2508.08374].
- A forward model of the astrometric-orbit catalogue and its selection (El-Badry et al. 2024) [M; the id I recalled
  was wrong]. RV follow-up of Gaia compact-object candidates by the same group [M].
- DPAC will publish DR3-versus-DR4 comparisons in the release papers; the file concedes this.

**Why a specialist expects little.**
- DR4 is not ground truth. It has twice the baseline and a new pipeline with different acceptance filters. A DR3
  orbit absent from DR4 may be filtered, reclassified as a triple, or moved to another table. "Graded against DR4"
  measures agreement between two pipelines of one consortium.
- DR3 astrometric orbits were filtered hard for purity. The base rate of outright spurious solutions is low, and
  the features proposed (period, significance, goodness of fit) are the ones DPAC already cut on. A classifier
  built on them mostly rediscovers the acceptance boundary.
- The failure modes are known in advance: periods near and beyond the 34-month baseline are truncated or biased;
  periods near one year are degenerate with parallax; near-equal-mass pairs give tiny photocentre orbits that pass
  for planets. Predicting these earns no credit.
- The one "blind recovery" control is four stars with a software-bug cause (section 2, item 1).
- Three days is enough to seal a file, not to build a model anyone has stress-tested. A rushed seal that scores
  near a trivial baseline is a public negative for the project.

**What would make a specialist sit up.** Sealed, numerical, falsifiable forecasts on the solutions people care
about: (a) for every published DR3 compact-object, brown-dwarf and planet candidate, a probability that the DR4
orbit agrees in period and photocentre semi-major axis within 3 sigma; (b) a predicted curve of DR3-DR4 period
agreement versus DR3 period and significance; (c) a predicted count of DR3 orbits with P > 900 d that reappear in
DR4 with period at least 1.5 times longer. Calibration of those probabilities is the result.

**Decisive control.** The sealed score must beat ranking by DR3 significance and period alone. And "disagrees with
DR4" must be separated from "dropped by DR4 filters" by refitting the DR4 epoch astrometry for a sample directly.
Independent truth is available now without DR4: ground-based RV orbits, as Bashi et al. and An et al. used. Run
the model against those before sealing; if it fails there, do not seal.

**Verdict: WORTH A PILOT**, only because it is nearly free and the date is fixed. First week: by 1 December, hash
and timestamp three files (per-orbit agreement probabilities, the predicted agreement curve, the candidate list
with probabilities) plus the trivial-baseline predictions; days 4-7, score against `gaiadr4.nss_two_body_orbit`,
then refit epoch astrometry for a few hundred discrepant sources. Expect a modest methods note, not a discovery.

### I-3. Few-epoch RV binaries across surveys

**Already done?** The core, yes.
- Close-binary fraction versus metallicity from APOGEE visit-to-visit shifts: Badenes et al. 2018 [F: 1711.00660],
  Moe et al. 2019 [F: 1808.02116], Mazzola et al. 2020 [F: 2007.09059]. The few-epoch statistic goes back to Maoz,
  Badenes & Bickerton 2012 for SDSS white dwarfs, and SDSS sub-exposure work on F dwarfs (Hettinger et al. 2015)
  [M]. LAMOST few-epoch binary fractions: Gao et al. 2014, 2017; Tian et al. 2018 [M].
- Cross-survey RV differences as a binary detector: RAVE versus Gaia (Birko et al. 2019) [M; the id I recalled was
  wrong]; RAVE+GALAH+Gaia, 1,418 giants, accuracy limited to 80-85% by RV precision [F: Castro-Tapia et al.,
  arXiv:2401.00049, also cited in the file].
- Single-survey "no epochs needed" route: Gaia RV scatter forward-modelled for binarity [F: Chance et al.,
  arXiv:2206.11275].
- DESI: I could not search whether the Milky Way Survey team has published a repeat-observation binary analysis.
  It is the obvious first paper from per-epoch DESI RVs. COULD NOT VERIFY either way.

So control (a), "recover the metallicity anticorrelation from few-visit APOGEE stars", is a reproduction of a 2018
result obtained the same way.

**Why a specialist expects trouble.**
- Inter-survey zero points are not constants. They depend on Teff, log g, [Fe/H], S/N, template, fibre, plate and
  epoch; optical versus H-band lines differ in convective shift. A 0.2-0.3 km/s global offset says nothing about
  the tails. LAMOST low-resolution errors are ~5 km/s with plate-level shifts of the same order [M]. Giants have
  intrinsic jitter rising up the branch, which mimics the known trend with log g.
- Castro-Tapia et al. state the cross-survey limit plainly: precision caps classification at 80-85%.
- **Control (b) is wrong.** Same-survey pairs are separated by days to months; cross-survey pairs by years. They
  sample different period ranges, so they must give different detected fractions even with perfect calibration. As
  written, the control would send a correct analysis hunting for a zero-point error.
- Repeat observations are not a random subset: APOGEE visit counts track magnitude and field design; DESI repeats
  come from tile overlaps and special programmes; LAMOST repeats from plate re-observation. The "stars thrown
  away" have a different selection from the multi-visit stars, and metallicity correlates with that selection
  through distance and Galactic component.
- Two-epoch data constrain only the product of binary fraction and the period/mass-ratio distribution. Any
  metallicity trend in the fraction is degenerate with a trend in the period distribution.
- The file itself notes DR4's 6.9 billion epoch RVs swamp the bright end within days.

**What would make a specialist sit up.** One thing: the close-binary fraction below [Fe/H] ~ -2 from DESI
repeats, with a forward model and a real selection function. Moe et al. extrapolate to ~53% at [Fe/H] = -3 from
small samples; a tight measurement there constrains disc-fragmentation physics. Second: a compact-companion
candidate list with injection-tested false-alarm rates, but that is a follow-up queue, not a result.

**Decisive control.** A null built from pairs that cannot show orbital motion: same-night sub-exposures, and
within-survey pairs separated by under a day. Their excess variance must be zero after the error model. Then the
cross-survey analysis must reproduce the within-survey result when restricted to a matched time baseline.

**Verdict: ALREADY DONE** for the claim as ranked. Possible pilot for the DESI metal-poor tail only. First week:
find out whether DESI has done it (the search I could not run), then build the short-baseline null on DESI
per-epoch RVs. If the collaboration has a paper, drop this.

## 4. Ranks 4 to 8

### I-4. Isochrone colour residuals across 4,105 clusters

**Already done?** At the scale where it is clean, yes. Wang et al. 2025: Hyades, Pleiades, Praesepe, then 31
clusters and 3 moving groups, empirical corrections for MIST and PARSEC, checked against lithium-depletion ages
[F: arXiv:2411.12987]. Also Brandner et al. 2023; the Gaia Collaboration HR-diagram paper (2018); an empirical
isochrone archive for nearby clusters (Rottensteiner & Meingast 2024); SPOTS models for spotted stars (Somers et
al. 2020) [all M].

**Why naive.** Sample size is not the limit. The offset lives on the lower main sequence. Beyond ~500 pc those
stars are at G > 18-19, where membership is poor and BP photometry is biased for faint red sources (known Gaia
calibration issue [M]). Most of the 4,105 clusters have no spectroscopic metallicity, and a 0.1 dex metallicity
error moves the main sequence by as much as the effect. Ages and extinctions were fitted with the same isochrone
families, as the file admits. The usable sample is a hundred or two nearby clusters, of which Wang et al. took the
best 34. The causes are also known: incomplete molecular opacities in cool atmospheres and magnetic
inflation/spots in active stars. A bigger residual map does not separate them.

**Sit-up version.** Show whether the residual at fixed mass tracks rotation/activity (spots, interior) or is
constant with age (atmospheres, bolometric corrections). Clusters within ~500 pc with spectroscopic [Fe/H],
rotation periods from K2/TESS, G-RP only.

**Decisive control.** Repeat in a non-Gaia colour (2MASS, Pan-STARRS). If the residual changes sign or vanishes it
is a passband/bolometric-correction problem, not stellar structure. Also the file's own extinction control.

**Verdict: NAIVE** as a 4,105-cluster exercise. The activity version is a modest pilot, and Pleiades/Praesepe
spot work has covered much of it [M].

### I-5. Open-cluster age reconciliation

**Already done?** In kind. Every catalogue paper compares with its predecessors; Cavallo et al. report
systematically older ages than earlier work [F: arXiv:2311.03009]. A maintained unified database exists: the
Unified Cluster Catalogue, ~14,000 clusters with a public website [F: arXiv:2308.04546], and the 5,056-cluster
catalogue the file cites is built on it [F: arXiv:2605.23802]. Reliability studies of cluster parameters across
catalogues predate Gaia (Paunzen & Netopil 2006; Netopil, Paunzen & Carraro 2015) [M].

**Why uninteresting.** "Truth + offset + scatter + outliers" has no truth in it. All catalogues fit the same Gaia
photometry, mostly with PARSEC, so they share their largest systematic and the latent "truth" is the consensus
isochrone age. Disagreements come from membership, the age-extinction degeneracy, sparse turn-offs and blue
stragglers; the file already lists these. Independent anchors are few: lithium-depletion ages for a couple of
dozen young clusters, asteroseismology for a handful of old ones.

**Sit-up version.** Calibrate every catalogue against anchors that do not use the turn-off: lithium depletion,
white-dwarf cooling sequences, rotation sequences, seismology. Report which catalogue is least biased by age
decade. **Decisive control:** the anchors, held out.

**Verdict: ALREADY DONE in kind.** A useful table, not a finding.

### I-6. RUWE-cut multiverse on the white-dwarf luminosity function

**Already done?** The target is mis-specified (section 2, item 4). The effect of RUWE cuts on real headline
numbers has been fought over at length in the wide-binary gravity literature, where triple contamination and RUWE
thresholds are the dispute [F: arXiv:2205.02846, 2312.03162, 2608.24556]. Sky-varying thresholds and the usable
high-RUWE parallaxes are published [F: 2504.11528; file's own citations].

**Why naive.** Nearby white dwarfs have large parallaxes and are mostly single-star astrometric solutions; a RUWE
cut removes a few per cent, mainly unresolved double degenerates and WD+M pairs, and the luminosity function
barely moves. The spectroscopically complete 40 pc sample needs no such cut [M]. The file predicts "unlikely to
surprise"; agreed.

**Sit-up version.** Pick a result where the quantity measured correlates with what RUWE removes: velocity
dispersions and dynamical masses of ultra-faint dwarfs or open clusters (binaries inflate them), or wide-binary
eccentricity and mass-ratio distributions. **Decisive control:** inject binaries with known properties into the
catalogue and show the cut's effect matches the injected bias.

**Verdict: NAIVE.**

### I-7. Wide-binary gravity replication

**Already done?** Repeatedly, by insiders as well as the outsider the file cites: Pittordis & Sutherland, ~73,000
pairs, modest preference for standard gravity [F: arXiv:2205.02846]; Chae and Banik et al. (file's citations);
Hernandez, Chae & Aguayo-Ortiz's review attacking the Newtonian-favouring analyses [F: arXiv:2312.03162];
Boufourou 2026, synthetic catalogues showing a median estimator returns 1.08-1.13 in Newtonian mocks with residual
triples, with a pre-registered DR4 protocol [F: arXiv:2608.24556].

**Why uninteresting for Oddsky.** The dispute is about the undetected-triple fraction and sample selection. That
is settled by data (DR4 epoch astrometry and RVs, high-resolution imaging of the sample), not by another
reanalysis or a referee report on a preprint. Everyone with a pipeline reruns on DR4 within weeks.

**Sit-up version.** Blind mock challenge: one party generates catalogues with hidden gravity law and triple
fraction, each published pipeline is run on them unchanged, results published before DR4 numbers. **Decisive
control:** each pipeline must recover both a Newtonian and a non-Newtonian mock.

**Verdict: ALREADY DONE.** The file's own assessment (low) is right; it should not be in a ranked list.

### I-8. Hubble Source Catalog versus DOLPHOT for TRGB

**Already done?** I could not search. The catalogue paper's abstract quotes accuracy for bright isolated stars and
says nothing of crowded fields [F: arXiv:1602.04861]; whether the paper body compares with PHAT is COULD NOT
VERIFY.

**Why naive.** HSC is aperture photometry from source lists made on drizzled images [M]. It is expected to fail in
crowding by construction; measuring where is confirming a design property. TRGB work already picks low-density
halo fields, and a DOLPHOT run on one such field takes hours, so the catalogue saves nothing. EDD already holds
uniform TRGB reductions for >500 galaxies (file's citation). The file's own last sentence concedes the point.

**Sit-up version.** None for TRGB. The only use is as a finder: locate archival fields with a visible red giant
branch that no TRGB compilation has reduced. That is a short list, if it exists.

**Verdict: NAIVE.**

## 5. Overall

- Three of eight (I-3, I-5, I-7) are done or done in kind; three (I-4, I-6, I-8) scale up something whose limit is
  not labour; two (I-1, I-2) survive as cheap pilots after redesign.
- The recurring mistake is treating a pipeline's cut as the field's convention. One catalogue dropped <3-visit
  stars; the field measured binary fractions from two-visit stars six years earlier.
- The second recurring mistake is a control that cannot fail or cannot be passed for the right reason: M31 to M33
  with identical observing set-ups; a four-star "known issue" list; same-survey versus cross-survey pairs.
- Before any of this goes to an outside astronomer, re-run the eight queries in section 0 on ADS. I could not.
