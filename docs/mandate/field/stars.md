> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a survey of one area of astrophysics. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# Stars and stellar populations: where practice was shaped by scarce careful labour

Compiled 2026-11-29 from primary sources fetched that day. Every factual claim carries an arXiv id or URL.
Tags: **[V]** = I fetched the source and the claim is in it (abstract page unless "full text" is stated);
**[S]** = seen only in a search-result snippet of the named source, not opened; **[J]** = my judgement;
**COULD NOT VERIFY** = looked or did not look, and could not confirm. Section 7 collects those.

Timing note that changes several rankings: Gaia DR4 is scheduled for 2026-12-02, three days from today, based on
66 months of data [V: https://www.cosmos.esa.int/web/gaia/release]. Everything below labelled "public today" means
Gaia DR3; items that need DR4 say so.

---

## 1. MAP: central open questions and their measurement chains

The Astro2020 panel on Stars, the Sun, and Stellar Populations framed four questions and one discovery area
[V: Appendix G, https://www.nationalacademies.org/read/26141/chapter/17]:
G-Q1 "What Are the Most Extreme Stars and Stellar Populations?"; G-Q2 "How Does Multiplicity Affect the Way a Star
Lives and Dies?"; G-Q3 "What Would Stars Look Like if We Could View Them Like We Do the Sun?"; G-Q4 "How Do the Sun
and Other Stars Create Space Weather?"; discovery area "'Industrial-scale' spectroscopy". The same appendix states
that "inputs to stellar models are still quite uncertain", that "1D approximations of convection do not model the
surface layers of stars correctly", and asks for "improvement and standardization of spectroscopic reduction and
analysis techniques" [V, same URL]. The panel questions are broad; below I break the area into the nine questions
that reviews in each sub-area actually name.

**Q1. How accurate are stellar ages and masses, and what interior physics (convection, overshoot, rotation, mixing) limits them?**
Evidence it is open: model-grid comparisons imply systematic floors of ~5% in mass and ~20% in age for main-sequence
and subgiant stars, on top of ~2% Teff, ~2% luminosity, ~4% radius floors from the fundamental scale
[V: Tayar et al., arXiv:2012.07957].
Chain: photons -> parallax + broadband flux (Gaia) and/or spectrum (Teff, logg, [Fe/H]) and/or oscillation
frequencies (Kepler/TESS) -> bolometric correction + extinction -> position in HR diagram -> interpolation in a 1D
model grid (MIST, PARSEC, BaSTI...) -> age/mass posterior -> population statement.

**Q2. How does multiplicity shape stellar lives and deaths (G-Q2)?**
Chain: multi-epoch RVs, astrometric residuals, eclipses, resolved pairs -> orbit or variability statistic ->
detection efficiency as a function of period, mass ratio, magnitude -> intrinsic binary fraction and period/mass-ratio
distributions vs. mass and metallicity -> comparison with binary population synthesis. Gaia DR3 gave ~800,000
non-single-star solutions [V: arXiv:2206.05595; 813,687 per https://www.cosmos.esa.int/web/gaia/dr3]. The dormant
compact-companion sub-question is active and error-prone (section 2).

**Q3. How do massive and evolved stars lose mass, and what does that do to their fates and dust output?**
The ARA&A review states that standard hot-star wind rates are probably too high by a factor 2-3 because of clumping
and that "the most important modes of mass loss are also the most uncertain" [V: Smith, arXiv:1402.1237].
Chain: UV/optical line profiles, IR excess, radio/sub-mm continuum and CO lines, long-period-variable light curves ->
wind/dust model -> mass-loss rate -> prescription in evolution codes -> predicted populations (WR/RSG ratios,
TP-AGB contribution to galaxy light, supernova progenitors).

**Q4. Why do globular clusters host multiple populations?**
The review concludes all proposed scenarios fail key observations and "the puzzle of multiple populations remains
unsolved"; the phenomenon is seen in nearly all ancient clusters and in none younger than ~2 Gyr
[V: Bastian & Lardo, arXiv:1712.01286].
Chain: HST UV/optical photometry ("chromosome maps") and spectroscopic light-element abundances -> population
fractions and He spreads -> correlation with cluster mass/age -> comparison with enrichment scenarios.

**Q5. What are the star formation and enrichment histories of nearby galaxies, measured star by star?**
Chain: HST/JWST images -> crowded-field PSF photometry (DOLPHOT) -> quality cuts -> artificial star tests (ASTs)
giving completeness, bias and scatter as a function of magnitude, colour and crowding -> forward model of the CMD
from isochrones + IMF + binary fraction + dust -> SFH with random and systematic errors. Reference surveys: ANGST
(69 galaxies within 4 Mpc, >14 million stars) [V: arXiv:0905.3737]; PHAT (117 million stars in M31)
[V: arXiv:1409.0899]; PHATTER (22 million in M33) [V: arXiv:2101.01293]; JWST ERS DOLPHOT modules
[V: arXiv:2402.03504].

**Q6. What is the assembly history of the Milky Way (halo mergers, disc formation)?**
The review's stated aim is to "move towards a quantitative rather than qualitative view of the Galaxy and its
progenitors" [V: Deason & Belokurov, arXiv:2402.12443].
Chain: Gaia astrometry + survey RVs and abundances -> distances -> orbits in an assumed potential -> clustering in
integrals of motion and chemistry -> named substructures -> progenitor masses and accretion times.

**Q7. What is the present dynamical state of the Galaxy (bar, spiral arms, dark halo, disequilibrium)?**
The review says there is still no consistent view on "the bar pattern speed or the mass profile and shape of the dark
halo" [V: Hunt & Vasiliev, arXiv:2501.04075].
Chain: 6D phase space for tracers -> selection function -> dynamical model (Jeans, action-based, made-to-measure,
test-particle) -> parameters.

**Q8. Is the stellar initial mass function universal?**
The 2010 ARA&A found no clear evidence for strong systematic variation [S: Bastian, Covey & Meyer, arXiv:1001.2965];
a 2023 LAMOST study of ~93,000 M dwarfs at 100-300 pc claims variation with metallicity and age
[V: Li et al., arXiv:2301.07029].
Chain: star counts in a volume -> completeness and selection function -> mass-luminosity relation (model dependent,
worst for M dwarfs) -> unresolved binary correction -> mass function -> comparison across environments.

**Q9. What is the census, lifetime and dissolution of star clusters, and can dissolved clusters be recovered chemically?**
A blind Gaia DR3 search recovers 7,167 clusters, says ~1,152 objects in the earlier MWSC catalogue may not be real,
and that a few thousand of its own objects may be unbound moving groups [V: Hunt & Reffert, arXiv:2303.13424].
Strong chemical tagging looks infeasible at current precision: only 9 of 31 known clusters recovered, >70% of found
groups are mixtures [V: Casamiquela et al., arXiv:2108.13431].
Chain: astrometry + photometry -> clustering -> membership -> isochrone fit (age, extinction, distance) -> cluster
age/mass function corrected for detection completeness.

Cross-cutting: dust. Extinction curves for 130 million stars now show the curve itself varies in 3D
[V: Zhang & Green, arXiv:2407.14594]; LAURELIN finds that the main limit on ultra-faint-dwarf SFH precision is the
accuracy of foreground dust maps [V: arXiv:2505.18252]. Dust enters every chain above at the "flux -> luminosity" step.

---

## 2. WHERE THE TIME GOES

Coding per step: D = data/photons, I = instrument, C = compute, H = human attention, N = incentives/convention.

### Q5 chain (resolved photometry and SFHs): the astronomer's claims, tested

- **Photometry: C and H.** PHATTER: each of 54 DOLPHOT processes took "typically about one week" of wall-clock
  [V: full text, ar5iv 2101.01293]. The PHAT legacy re-reduction "needs significantly more computing time and
  resources" than the original per-pointing reduction [V: arXiv:2307.09681].
- **ASTs: C, heavily rationed.** PHAT: "2000 CPU hours to run 50,000 for one field"; ASTs were run in six fields
  covering 1.5% of the survey area, and applied to the rest by stellar density [V: full text, ar5iv 1409.0899].
  PHATTER: 4 regions x 50,000 = 200,000 ASTs for 22 million stars [V: full text, ar5iv 2101.01293]. So even the
  flagship surveys run ASTs on a percent-level sample of their footprint. A 2024 methods paper notes that tests with
  millions of artificial stars are now common [S: Harris & Speagle, arXiv:2405.19135].
- **"ASTs are never shared": partly false.** PHAT put its AST catalogue on VizieR; PHATTER ships AST input/output in
  its MAST HLSP [V: both full texts]. LAURELIN's abstract releases photometry catalogues and does not mention ASTs
  [V: arXiv:2505.18252]. So ASTs are shared by the large Treasury teams and not obviously by others; what is absent
  is any reuse of them across programmes [J; see section 4, I-1 prior-art search].
- **Re-reduction: N and H.** A 2026 paper on 37 nearby dwarfs states it re-reduced all HST data sets rather than
  rely on the existing ANGST or STARBIRDS processing, because it needed uniform photometry
  [S: McQuinn et al., arXiv:2608.07659; title/authors/sample V, the sentence itself only S]. LAURELIN exists because
  archival Local Group imaging had never been reduced uniformly; it covers 36 ultra-faint dwarfs so far, with all
  dwarfs within ~1.3 Mpc as the stated goal [V: arXiv:2505.18252]. The Extragalactic Distance Database does this for
  TRGB distances for >500 galaxies [V: arXiv:2104.02649].
- **Automated archive photometry goes unused for this science: supported, with a reason.** The Hubble Source
  Catalog authors themselves say a specialised catalogue (e.g. crowded-field photometry) gives higher science return
  and call the catalogue patchy and non-uniform [S: Whitmore et al., arXiv:1602.04861]. The Hubble Catalog of
  Variables did use it: 3.7 million HSC sources -> 84,428 candidate variables, typically <10 points per light curve,
  with >=80% judged real in the expert-validated subset [V: Bonanos et al., arXiv:1909.10757]. I found no systematic
  follow-up of those candidates (one search; section 7).
- **Model systematics: theory and N.** "The largest source of error, systematics in the adopted isochrones, is
  usually ignored" [S: Dolphin, arXiv:1203.4634]. Fixed inputs are conventional: Kroupa IMF and binary fraction 0.35
  in recent MATCH work [S: Scylla V, arXiv:2511.02947].
- **Survey-to-science lag.** PHAT's first full catalogue appeared in 2014 and its definitive "legacy" photometry in
  July 2023 [V: arXiv:1409.0899, arXiv:2307.09681]; ANGST (2009) data are still being privately re-reduced in 2026
  [S, above].

### Q2 chain (multiplicity)

- **Sparse epochs discarded: confirmed.** The APOGEE DR16 binary catalogue rejects "any source with <3 visits";
  437,485 sources become 232,531 and "the vast majority were dropped because they had <3 visits"; of 19,635 binaries
  only 1,032 have unimodal orbit posteriors [V: full text, ar5iv 2002.00014]. Gaia DR3's RV-variability indicator
  applies to stars with rv_nb_transits >= 10 [S: arXiv:2411.17819].
- **Candidates outrun follow-up: H and I.** Gaia DR3: 813,687 non-single-star solutions [V]. Spurious rates of ~5%
  and ~10% are estimated for two astrometric-orbit classes [S: arXiv:2206.05439]; ESA later issued a known-issue
  notice on false-positive astrometric binaries discovered while validating DR4 epoch astrometry
  [S: https://cosmos.esa.int/web/gaia/home/-/asset_publisher/wEXKCCPdRxv0/content/2024-05-27-update-to-gaia-dr3-known-issue-nss-false-positive-astrometric-binary-solutions-].
  DR4 lists 5,901,111 two-body orbits and 3,365,947 acceleration solutions
  [V: https://www.cosmos.esa.int/web/gaia/dr4]. No spectroscopic facility can vet millions [J].
- **High-profile claims overturned by careful reanalysis of the same or little extra data.** LB-1's 70 Msun black
  hole was refuted by several groups [S: summary pages; arXiv:1912.10456 title V only]; the "Unicorn" and "Giraffe"
  mass-gap black-hole candidates were shown by spectral disentangling to have luminous subgiant companions
  [V: El-Badry et al., arXiv:2203.06348]. The limiting step was hours of expert attention per object.

### Q6/Q7/Q9 chains (Galactic archaeology, dynamics, clusters)

- **Quality cuts as hard rejections: N.** "Rejecting sources with ruwe>1.4 has become a common first step"; in
  heavily scanned regions the cut creates an artificial dearth of sources at G~11.5-12
  [S: Cantat-Gaudin et al., arXiv:2401.05023; abstract V, this passage S]. A sky-varying threshold recovers a more
  complete binary sample than the single value [V: Castro-Ginard et al., arXiv:2404.14127]. High-RUWE parallaxes are
  usable once errors are inflated by a predictable factor of 1-4 [V: El-Badry, arXiv:2504.11528]. In an 18 pc
  high-resolution survey, 31% of a set of companions-hosting stars had RUWE < 1.4 [S: arXiv:2610.07481], so the cut
  is neither complete nor pure as a binary filter.
- **Data with no parallax ignored: D partly, N partly.** 343,964,953 of 1,811,709,771 Gaia EDR3 sources (19%) have
  position-only solutions [V: https://www.cosmos.esa.int/web/gaia/earlydr3].
- **Selection functions: H.** The didactic paper had to be written in 2021 and shows the white-dwarf luminosity
  function shifts by orders of magnitude in density and ~4 mag in peak when selection is modelled; it also argues
  the common "volume-complete sample" habit throws away most bright, rare objects [V: Rix et al., arXiv:2106.07653].
  The empirical Gaia DR3 selection function was only published in 2022, calibrated on DECaPS [V: arXiv:2208.09335].
  Spectroscopic selection functions exist for parts of SDSS, RAVE, LAMOST [S: arXiv:1810.12296, arXiv:1802.06777]
  and a Galactic Genesis one appeared in 2026 [S: arXiv:2610.35713].
- **Heterogeneous surveys: H, now being attacked.** Offsets >0.1 dex remain between APOGEE, GALAH and Gaia-ESO
  absolute abundance scales [V: Hegedus et al., arXiv:2211.03416]; all surveys overestimate low metallicities
  [V: Soubiran et al., arXiv:2112.07545]. Survey of Surveys DR3 (Nov 2026) homogenises nine surveys, 10.13 million
  stars [V: arXiv:2611.07936]; a cross-survey transformer does it at the spectrum level [V: arXiv:2604.25786]. This
  convention is eroding without Oddsky.
- **Same public data, opposite conclusions: H/N.** Gaia DR3 wide binaries: a 10-sigma "breakdown" of Newtonian
  gravity [V: Chae, arXiv:2305.04613] vs Newton preferred at 19 sigma [V: Banik et al., arXiv:2311.03436]. A 2026
  single-author preprint attributes the anomaly to an estimator interacting with residual triples and has frozen a
  pre-registered DR4 protocol [V abstract: arXiv:2608.24556]. Bar pattern speed: values from ~34-41 to ~60 km/s/kpc
  by method [S: arXiv:2501.04075 and results cited with it].
- **Catalogues of things that are not there.** ~1,152 MWSC clusters probably not real [V: arXiv:2303.13424]; "many
  non-physical groupings remain in the cluster catalogues" [V: Cantat-Gaudin & Anders, arXiv:1911.07075]. Cluster
  ages differ between catalogues: 97.7 Myr vs 12 Myr vs 2-3 Myr for NGC 1977; Hunt & Reffert ages of old clusters
  biased young by blue stragglers; typical scatter ~0.1-0.2 dex [S: several 2025-26 papers incl. arXiv:2605.23802].
- **Substructure inflation.** One RR Lyrae study reports 97 substructures from HDBSCAN in integrals of motion
  [S: arXiv:2602.19858]; the clustering groups themselves say parameter choices are hard to motivate physically
  [S: arXiv:2201.02404].

### Q1/Q3 chains (stellar physics, variables)

- **Visual inspection persists at 10^3-10^4 scale: H.** Kepler rotation: 39,592 periods from 132,921 targets selected
  by machine learning, automatic selection "and complementary visual inspection" [V: Santos et al., arXiv:2107.02217].
  TESS eclipsing binaries: 5,105 flagged light curves -> 2,288 after visual confirmation; ASAS-SN: 4,549 candidates
  examined by eye [S: search snippets, source ids not captured; section 7].
- **Spectra without labels.** LAMOST DR10 has 11,473,644 low-resolution spectra classified stellar; the official
  pipeline gives parameters for 7,478,650 AFGK spectra [S: arXiv:2512.24840 / arXiv:2411.08551].
- **Unused time series.** TESS full-frame pipelines yield ~10 million (QLP, T<13.5) and ~3 million per sector
  (TGLC, T<16) light curves [S: arXiv:2011.06459, arXiv:2301.03704]. DASCH DR7 has ~429,000 plates and full-sky
  1880-1990 light curves, with the warning that raw light curves "must be reviewed before being used scientifically"
  [S: https://dasch.cfa.harvard.edu/dr7]. The last systematic Mira period-change study I found used 547 stars from
  AAVSO data in 2005 [S: Templeton & Mattei, arXiv:astro-ph/0504527].
- **Theory- and lab-limited steps.** Opacity experiments disagree with calculations; 1D convection is wrong at the
  surface [V: Astro2020 Appendix G]. No labour fixes these (section 5).

### Telescope time

JWST Cycle 5: 2,855 compliant proposals, 254 accepted, 8.9% (1 in 11.2); GO hours oversubscribed ~12:1; Stars and
Stellar Populations got 15% of prime time; archival proposals 24 of 231 accepted
[V: https://www.stsci.edu/contents/newsletters/2026-volume-43-issue-01/jwst-cycle-5-proposal-selection].
Cycle 4: 2,377 proposals, 75,138 h requested for 8,500 h
[S: https://www.stsci.edu/contents/newsletters/2025-volume-42-issue-01/jwst-cycle-4-tac-results]. HST GO ratios
peaked at 12.5 in Cycle 26 [V: https://www.stsci.edu/contents/annual-reports/2024/by-the-numbers]. The astronomer's
"1 in 13" matches. Counterweight: Hubble archival papers already equal papers from new observations (2019)
[S: https://esahubble.org/forscientists/announcements/sci20001/], so archives are not ignored in general; what is
ignored is specific data classes inside them.

### Verdict on the astronomer's six claims in this area

| Claim | Verdict here |
|---|---|
| Reduction/completeness done by hand, per project | Supported for HST/JWST resolved populations; not true of Gaia or spectroscopic surveys, which ship pipelines |
| ASTs redone by everyone, never shared | Redone: yes. Never shared: false for PHAT/PHATTER; nobody reuses them |
| Two-measurement stars ignored | Supported (APOGEE <3 visits; Gaia RV >=10 transits; 19% of Gaia with no parallax) |
| Automated archive photometry unused | Supported for crowded fields, with the HSC authors' own caveat as the reason |
| Heterogeneous data avoided | Was true; actively eroding since 2022 (Survey of Surveys, cross-survey models) |
| Time by committee at ~1 in 13 | Supported (JWST 1 in 11-12) |

---

## 3. CONVENTIONS THAT LOOK LIKE SCARCITY

Each: what is done / why / evidence it is standard / scientific cost.

**C1. ASTs on a small spatial subsample, completeness tabulated per field and binned.**
Why: ~2000 CPU-h per 50,000 stars per field, and a person to set up each run. Standard: PHAT 1.5% of area; PHATTER
4 regions [V]. Cost: completeness in clusters and steep-gradient regions is extrapolated (PHAT itself notes the
ASTs are not representative of clusters [S: arXiv:1204.0010]); every archival programme without a Treasury budget
either repeats the work or skips science that needs completeness.

**C2. Private re-reduction of public images instead of using or repairing existing catalogues.**
Why: trusting someone else's reduction requires auditing it, which costs more attention than redoing it. Standard:
GLOW 2026 [S]; LAURELIN and EDD exist to fix this [V]. Cost: N incompatible photometry sets of the same pixels;
published SFHs cannot be compared without re-fitting.

**C3. "Good star" (gst) cuts and survey flags as hard rejections.**
Why: per-object adjudication is impossible by hand. Standard: PHAT gst S/N, sharpness, crowding thresholds; in
Brick 1 about 85% of F475W and 59% of F160W measurements pass, and only 0.3% of the catalogue has reliable
measurements in both UV bands [V: full text 1409.0899]; APOGEE STARFLAG/ASPCAPFLAG cuts [V: full text 2002.00014].
Cost: the rejected set is not random (blends, binaries, variables, extended sources, emission-line stars), so the
"clean" sample is biased toward the boring.

**C4. RUWE < 1.4 as a universal first cut.**
Why: one number, no modelling. Standard and cost: quoted in section 2 [S/V: arXiv:2401.05023, 2404.14127,
2504.11528]. It removes unequal-mass binaries preferentially [S: arXiv:2602.20096], creates magnitude-dependent
holes, and discards usable distances.

**C5. Minimum-epoch thresholds (>=3 visits, >=10 transits).**
Why: orbit fitting is underdetermined, and two-point "variability" needs carefully characterised per-epoch errors.
Standard: [V: 2002.00014]. Cost: roughly 200,000 APOGEE DR16 sources never enter binary statistics; long-period and
faint systems are systematically absent.

**C6. Single-survey analyses; cross-survey offsets handled, if at all, by a constant shift.**
Why: each survey's flags, scales and selection must be learned separately. Standard: >0.1 dex residual offsets
[V: 2211.03416]. Cost: results that are survey artefacts are not caught; replication across surveys, which is free,
is rare [J]. Being fixed by others (SoS DR3) [V].

**C7. Selection functions omitted, or replaced by a conservative "complete" subsample.**
Why: building one is a paper in itself. Standard: the need for a tutorial in 2021 and the argument against
volume-complete samples [V: 2106.07653]. Cost: orders-of-magnitude density errors in the worked example; most rare
bright objects discarded.

**C8. Fixed "standard" inputs in population fitting: Kroupa IMF, binary fraction 0.35, one or a few isochrone sets,
a standard extinction law.**
Why: each alternative multiplies compute and write-up. Standard: [S: Scylla V; Dolphin 2012]. Cost: isochrone
systematics are the dominant SFH error and usually unpropagated; the extinction law demonstrably varies
[V: 2407.14594]; MIST and PARSEC are known to miss the low-mass main sequence in Gaia colours, tested on 3 benchmark
plus 31 clusters [S: Wang et al., arXiv:2411.12987] out of 4,105 reliable ones available [V: 2303.13424].

**C9. Candidate catalogues published without follow-up or retraction.**
Why: discovery is publishable; vetting others' candidates is not. Standard: 84,428 HCV candidates [V]; cluster
"mirages" persisting for decades [V: 1911.07075]; 97-substructure lists [S]. Cost: downstream statistics inherit
unknown contamination; the same structure is named several times.

**C10. Visual inspection as the final classifier, undocumented and unrepeatable.**
Why: experts are better than thresholds on odd cases. Standard: [V: 2107.02217]. Cost: no selection function for
the human step; samples cap at what a few people can look at.

**C11. Headline claims not re-derived by an independent pipeline before being built upon.**
Standard: wide binaries, LB-1, Unicorn/Giraffe [V]. Cost: years of dispute. Note this is the convention closest to
being limited by attention rather than anything else, and the wide-binary case shows outsiders have started doing
it [V: 2608.24556].

**C12. Non-detections and per-epoch data not used because not released.**
Until DR4, Gaia epoch photometry was public for 10.5 million variable-analysed sources out of 1.8 billion
[V: https://www.cosmos.esa.int/web/gaia/dr3]. This was an instrument-consortium constraint, not user laziness; DR4
removes it (121.8 billion epoch photometry records, 129.6 billion epoch astrometry records) [V: DR4 content page].

---

## 4. INVERSIONS

Ranked by (value if it works) x (chance not already done) x (feasibility in weeks). All rankings are [J].
For each I state the single prior-art search I ran; one search is weak evidence of absence.

### Rank 1. I-1: A transferable completeness model from public ASTs (inverts C1, C2)

- **Experiment.** Train a model that predicts recovery probability, bias and scatter for a star of given magnitude
  and colour from image-level and local features (exposure time, filter, camera, local stellar surface density,
  local sky) using the published PHAT and PHATTER ASTs. Test on held-out fields, then across galaxies: train on M31,
  predict M33, and the reverse.
- **Data.** PHAT ASTs on VizieR (with arXiv:1409.0899); PHATTER HLSP at MAST (archive.stsci.edu/hlsp/phatter);
  JWST ERS products for an out-of-instrument check [V that they exist; I did not download them].
- **Control that could embarrass it.** Cross-galaxy transfer failing, i.e. M31-trained completeness mispredicting
  M33's measured 50% limits by more than the field-to-field scatter inside M31. Second control: fields in clusters,
  where PHAT says its ASTs are unrepresentative.
- **What would matter.** A stated accuracy (e.g. 50% completeness magnitude to within 0.1 mag across 3 dex of
  stellar density) would let archival fields without ASTs be used for star counts, and would tell teams how few ASTs
  they actually need. A clean negative is also useful: it would justify the current cost.
- **Compute.** Laptop to <$100 (tabular data, ~500k ASTs).
- **Prior art.** Harris & Speagle 2024 fit a neural network to ASTs within one image set [V: arXiv:2405.19135];
  PHAT applies completeness by density within one survey [V]. Searches: "artificial star tests ... emulate
  completeness ... machine learning alternative DOLPHOT" and "predict photometric completeness without artificial
  star tests ... generalize across fields". Neither returned a cross-programme transfer test.
- **Weakness.** Only two galaxies with one observing strategy; transfer to arbitrary archival exposures is the real
  prize and needs new ASTs on a few such fields to validate (then <$1000 cloud, DOLPHOT is public).

### Rank 2. I-2: Audit the Gaia DR3 astrometric-binary catalogue against DR4 epoch astrometry on day one (inverts C9, C11, C12)

- **Experiment.** Before 2026-12-02, seal predictions for which DR3 `nss_two_body_orbit` solutions are spurious,
  using only DR3 information (period relative to the scan-law alias family 365.25/P = m x 5.8 + n
  [S: RNAAS note via search], significance, RUWE, goodness of fit). After release, score against DR4 orbits and the
  epoch astrometry.
- **Data.** `gaiadr3.nss_two_body_orbit` today; `gaiadr4.nss_two_body_orbit` (5,901,111 rows) and `epoch_astrometry`
  after release [V: DR4 content page], via the Gaia archive TAP.
- **Control.** The ESA known-issue list of confirmed DR3 false positives [S] must be recovered blind; a
  label-shuffled baseline must score at chance.
- **What would matter.** A per-solution reliability score for DR3-era orbits already used in the literature
  (black-hole, neutron-star and planet candidates), with a measured false-positive rate by period.
- **Compute.** Laptop for the sealed part; <$100 for DR4 queries on a subset (epoch astrometry in full is 62 TB
  [V], so work per source through DataLink).
- **Prior art.** DPAC's own validation estimates ~5-10% spurious in exoplanet-pipeline classes [S: 2206.05439];
  a 2025 paper validates a subset of 156 companions [S: arXiv:2508.08374]. Search: "Gaia DR3 non-single star orbital
  solutions spurious fraction validation follow-up". DPAC's DR4 papers will certainly compare releases; the sealed
  per-object prediction is what would be new. Chance someone else does the retrospective comparison within weeks:
  high. The pre-release seal cannot be replicated later, which is the reason to do it now.

### Rank 3. I-3: Few-epoch RV binaries from every survey at once (inverts C5, C6)

- **Experiment.** For every star with >=2 RV epochs in the union of APOGEE DR17 visits, GALAH DR4, LAMOST LRS/MRS,
  DESI DR1 single-epoch RVs, and Gaia DR3 mean RV, compute a variability probability with per-survey zero points and
  error inflation fitted on stars known to be constant. Infer the close-binary fraction vs. [Fe/H] and mass with a
  forward model that includes the 1-2 epoch stars.
- **Data.** SDSS DR17 allVisit (sdss.org); GALAH DR4 (DataCentral; 917,588 stars, 1,085,520 spectra
  [V: arXiv:2409.19858]); LAMOST DR10 (lamost.org/dr10); DESI DR1 stellar VAC, which "for the first time" releases
  per-epoch measurements for >1 million stars with >=2 observations [V: arXiv:2505.14787]; Gaia DR3; RV zero points
  from Survey of Surveys I (0.16-0.31 km/s) [V: arXiv:2110.09316].
- **Control.** (a) The known anticorrelation of close-binary fraction with metallicity must be recovered from the
  <3-visit APOGEE stars alone, a sample the standard catalogue excluded. (b) Same-survey pairs and cross-survey
  pairs must give the same binary fraction; if cross-survey pairs give more, the zero points are wrong, not the stars.
- **What would matter.** Doubling the number of stars constraining binary statistics, and a list of
  large-amplitude few-epoch systems (compact-companion candidates) with honest false-alarm rates.
- **Compute.** Laptop to <$100.
- **Prior art.** Price-Whelan et al. 2020 (>=3 visits, one survey) [V]; Survey of Surveys I merges RVs and flags
  binaries by RUWE, not by cross-survey RV difference [S]; a three-epoch RAVE/GALAH/Gaia classification for
  Li-rich giants reports 80-85% accuracy [S: arXiv:2401.00049]. Search: "binaries from multi-survey radial velocity
  differences APOGEE GALAH LAMOST Gaia RVS combined epochs". No general catalogue found.
- **Weakness.** DR4 publishes 6.9 billion epoch RVS records [V], which supersedes much of this at the bright end
  within days. The faint end (DESI, LAMOST) and the cross-survey calibration remain. Do it as a DR4 companion.

### Rank 4. I-4: Isochrone colour residuals across all reliable open clusters (inverts C8)

- **Experiment.** For the 4,105 high-reliability Hunt & Reffert clusters, measure the residual between the observed
  single-star ridge line and MIST/PARSEC/BaSTI at fixed catalogue age/extinction, as a function of absolute
  magnitude, age and metallicity.
- **Data.** Hunt & Reffert catalogue and members (VizieR, with arXiv:2303.13424); Gaia DR3; public isochrone tables.
- **Control.** Three benchmark clusters must reproduce the published correction [S: arXiv:2411.12987]. Residuals
  must not correlate with extinction after correction; if they do, the result is a dust-law artefact.
- **What would matter.** Whether the low-mass colour offset is universal or depends on age/metallicity; that
  decides whether an empirical correction is safe to apply in SFH fitting.
- **Compute.** Laptop.
- **Prior art.** Wang et al. 2025 (3 + 31 clusters); Brandner et al. 2023 [S]. Search: "isochrone models fail to
  match open cluster main sequence Gaia M dwarfs ... hundreds of clusters". No hundreds-scale test found.
- **Honest caveat.** Catalogue ages were themselves fitted with isochrones, so residuals are partly circular; the
  lower main sequence (age-insensitive) is where the test is clean.

### Rank 5. I-5: Open-cluster age-scale reconciliation (inverts C9, C6)
Cross-match every public age catalogue (Hunt & Reffert 2023; Cantat-Gaudin et al. 2020; Dias et al. 2021; Cavallo
et al. 2024; the 2026 5,056-cluster PARSEC catalogue [S: arXiv:2605.23802]); model each as truth + offset + scatter
+ outlier mode; list clusters where catalogues disagree by >0.5 dex with the cause (blue stragglers, membership,
extinction). Control: asteroseismic or lithium-depletion ages where available. Laptop. Prior art: pairwise
comparisons inside each catalogue paper [S]. Search: "open cluster ages comparison between catalogues discrepancy".
Value moderate: specialists know the problem; a maintained reconciliation would be used.

### Rank 6. I-6: RUWE-cut multiverse on a published result (inverts C4, C3)
Re-run one widely used DR3 measurement (the local white-dwarf luminosity function of Rix et al. 2021 is fully
specified) under every combination of RUWE threshold (none / 1.25 / 1.4 / sky-varying), parallax S/N cut, and
with/without selection-function modelling. Control: reproduce the published number first. Laptop. Prior art: Rix et
al. show the selection effect [V]; Castro-Ginard et al. give the sky-varying threshold [V]. Search: "ruwe < 1.4
quality cut removes binaries bias sample". The magnitude-dependent hole is documented [S]; propagation into a
headline number was not found. Value: methodological; unlikely to surprise.

### Rank 7. I-7: Wide-binary gravity test, independent replication (inverts C11)
Already being done by an outsider with a pre-registered DR4 protocol [V: arXiv:2608.24556]. Chance not already done:
low. Listed because it is the area's clearest case that verification labour was the missing input. Oddsky's possible
contribution is an adversarial referee of that protocol, not a new analysis [J].

### Rank 8. I-8: Archive photometry triage (inverts "automatic archive photometry unused")
Compare Hubble Source Catalog photometry with PHAT/ANGST DOLPHOT photometry star by star as a function of local
density, and state the density below which HSC is adequate for TRGB detection. Data: HSC via MAST CasJobs
(catalogs.mast.stsci.edu/hsc); ANGST at MAST. Control: EDD TRGB magnitudes [V: 2104.02649]. <$100. Prior art
search: "Hubble Source Catalog photometry compared DOLPHOT tip of the red giant branch" returned nothing direct.
Value limited: where HSC fails (crowding) is where the science is, and LAURELIN is doing the proper re-reduction.

### Rank 9. I-9: Century-baseline Mira period changes
Combine AAVSO, DASCH DR7 (daschlab), ASAS-SN, ATLAS, ZTF and Gaia for thousands of Miras; search for secular period
change (thermal pulses expected in ~0.5% per century [S]). Control: recover the 8 stars at >=6 sigma from Templeton
& Mattei [S]. <$100. Prior art search: "Mira ... period changes century baseline combining AAVSO DASCH ASAS-SN
Gaia" found only AAVSO-based work (2005, 2014). Risk: DASCH systematics with emulsion changes are explicitly warned
about [S], and Gaia DR4 lists 4,437,454 long-period variables [V] whose DPAC analysis may cover the modern end.

### Dropped
Cross-survey abundance homogenisation (C6): done by Survey of Surveys DR3 and Shen et al. 2026 [V]. Re-clustering
the halo (C9): crowded, method-limited, and the real constraint is theory (section 5).

---

## 5. WHERE AI WOULD NOT HELP

- **Input physics of stellar models.** Opacity measurements disagree with calculations; 1D convection fails at the
  surface [V: Astro2020 Appendix G]. The ~20% age floor comes from differences between model grids
  [V: 2012.07957]. Analysis labour can map the residuals (I-4) but cannot supply the missing physics; that needs
  laboratory experiments and 3D radiation hydrodynamics.
- **Mass loss.** Rates uncertain by factors of 2-3 for line-driven winds and worse for eruptive and binary channels
  [V: 1402.1237]. Limited by wind-clumping physics and by resolved UV/sub-mm observations, not by data handling.
- **Globular-cluster multiple populations.** The review's verdict is that every scenario fails; the bottleneck is an
  idea, plus UV photometry that only HST can take [V: 1712.01286]. HST is ageing and has no UV successor until a
  future flagship [J].
- **Crowding.** In the M31 bulge PHAT reaches only F475W ~25 vs ~28 in the outer disc [V: 1409.0899]. That is
  angular resolution. ASTs measure the loss; nothing recovers it.
- **Faint-end astrometry.** 19% of Gaia sources have no parallax [V]; DR5 is not due before end of 2030 [V: release
  page]. Photon and baseline limited.
- **Dark-halo shape and bar pattern speed.** The review asks for more theory because several dynamical processes
  are degenerate in the same data [V: 2501.04075]. More fits of equilibrium models to a disequilibrium Galaxy do not
  converge [J].
- **Strong chemical tagging.** Clusters overlap in abundance space at 0.03 dex precision [V: 2108.13431]. Limited by
  the information content of spectra and by nature, not by sample handling.
- **Spectroscopic follow-up of millions of candidates.** DR4 has 5.9 million orbits [V]. Vetting by reanalysis
  helps (I-2); confirmation needs fibre-hours.
- **Dust toward faint systems.** LAURELIN names foreground dust-map accuracy as the limit for ultra-faint-dwarf SFHs,
  and S/N beyond ~100 at the turnoff does not help because star counts are the limit [V: 2505.18252]. Those galaxies
  have the stars they have.
- **Time allocation.** A better proposal does not create hours: ~8,000 prime hours against ~100,000 requested [V].

[J] The pattern: labour removes the constraint where the binding step is "someone must look at each object or each
field carefully". It does nothing where the binding step is resolution, photons, a missing cross-section, or a
missing idea. In this area roughly half the named open questions (Q1, Q3, Q4, and much of Q7) are in the second
class.

---

## 6. THE TOP THREE

**1. Transferable completeness from public ASTs (I-1).** PHAT spent about 2000 CPU-hours per 50,000 artificial
stars and ran them on 1.5% of its footprint; PHATTER ran 200,000 for 22 million stars. Both released the results.
Nobody appears to have asked whether one galaxy's ASTs predict another's completeness. Fit recovery probability,
bias and scatter against magnitude, colour, depth and local stellar density on M31; predict M33 blind; score against
PHATTER's measured values. Seal the M33 predictions before opening the PHATTER AST table. If the 50% limit transfers
to about 0.1 mag, unreduced archival fields gain a usable completeness estimate and teams learn how few ASTs
suffice. If it fails, the per-field cost is justified, which is also worth knowing. Laptop scale.
Start: download the PHAT AST table from VizieR (catalogue attached to Williams et al. 2014, ApJS 215, 9;
arXiv:1409.0899) and the PHATTER HLSP at https://archive.stsci.edu/hlsp/phatter.

**2. Sealed audit of DR3 astrometric orbits before DR4 (I-2).** Gaia DR3 published about 800,000 non-single-star
solutions; ESA later flagged false positives found while validating DR4 epoch astrometry, and spurious solutions
are reported to cluster at scan-law alias periods. DR4 arrives 2026-12-02 with 5.9 million orbits and epoch
astrometry for all sources. Score every DR3 orbit for probability of being spurious using only DR3 quantities, seal
it, then grade against DR4. The opportunity to make this prediction ends in three days and cannot be recreated. The
result is a measured false-positive rate by period and significance for orbits already used in compact-object and
planet papers.
Start: `SELECT * FROM gaiadr3.nss_two_body_orbit` at https://gea.esac.esa.int/archive/ (TAP), today.

**3. Few-epoch binaries across surveys (I-3).** The APOGEE DR16 binary catalogue dropped roughly 200,000 sources
mainly for having fewer than three visits. DESI DR1 now releases per-epoch velocities for over a million stars with
two or more observations, and Survey of Surveys gives inter-survey zero points to 0.16-0.31 km/s. Build a two-epoch
variability probability over APOGEE, GALAH, LAMOST, DESI and Gaia, calibrated on constant stars, and infer the
close-binary fraction against metallicity from the stars previously thrown away. Embarrassing control: cross-survey
pairs must give the same binary fraction as same-survey pairs. Gaia DR4's epoch velocities will overtake the bright
end, so frame it as the faint-end and calibration companion to DR4.
Start: download SDSS DR17 `allVisit-dr17-synspec_rev1.fits` from
https://www.sdss4.org/dr17/irspec/spectro_data/ and count stars with NVISITS < 3 (file name from memory; see
section 7).

---

## 7. WHAT I COULD NOT VERIFY

- **Abstract-only reading.** Most [V] items rest on the arXiv abstract page as summarised by a fetch tool that
  paraphrases; I did not read full texts except PHAT (1409.0899), PHATTER (2101.01293) and Price-Whelan et al.
  (2002.00014), each of which was truncated at 100,000 characters. Verbatim quotes are short fragments returned by
  the tool; I did not check them against PDFs.
- **[S] items.** Everything tagged [S] comes from a search-result snippet. Specifically unverified at source:
  the GLOW sentence about re-reducing rather than using ANGST/STARBIRDS (arXiv:2608.07659; the fetched text was
  truncated before that section); the "common first step" RUWE passage and G~11.5-12 dearth (arXiv:2401.05023);
  Dolphin 2012's "usually ignored" (arXiv:1203.4634); Scylla V's IMF/binary settings (arXiv:2511.02947); HSC
  authors' caveats (arXiv:1602.04861); LAMOST DR10 counts; TESS light-curve counts; DASCH DR7 details; the cluster
  age disagreements; the 97-substructure paper (arXiv:2602.19858); the 18 pc RUWE statistic (arXiv:2610.07481);
  the Galactic Genesis selection function (arXiv:2610.35713); JWST Cycle 4 figures; the 2019 ESA/Hubble archival
  statement; Bastian, Covey & Meyer 2010; scan-law alias formula; DPAC 5%/10% spurious rates; Templeton & Mattei.
- **TESS EB (5,105 -> 2,288) and ASAS-SN (4,549) visual-inspection numbers**: the search summary gave the numbers
  without attributable arXiv ids. Treat as COULD NOT VERIFY.
- **PHAT AST total.** The paper gives 50,000 per field and six fields; whether the total is 300,000 is not stated
  in the text I read.
- **PHAT observing dates and the "survey-to-science lag" in years.** I verified only the 2014 and 2023 catalogue
  papers, not when the last image was taken.
- **Whether small (non-Treasury) HST programmes release ASTs.** I assert they generally do not; I have no count.
- **Fraction of Gaia analyses using RUWE<1.4, of SFH papers using binary fraction 0.35, of papers publishing a
  selection function.** No bibliometric count found or attempted. "Standard" rests on the cited authors' own words.
- **Follow-up rate of Hubble Catalog of Variables candidates.** One search returned nothing relevant; that is not
  evidence of no follow-up.
- **LB-1 refutation papers.** Known to me only via secondary summaries and one title (arXiv:1912.10456).
- **Close-binary fraction vs metallicity** (used as a control in I-3): I did not fetch the source papers
  (Moe et al. 2019; Badenes et al. 2018) today. COULD NOT VERIFY in this session.
- **Li et al. 2023 IMF result**: abstract verified; whether it has been independently reproduced was not checked.
- **File names and access paths** (SDSS allVisit file name, PHATTER HLSP URL, VizieR table for PHAT ASTs, HSC
  CasJobs): written from memory of the archives' layout, not fetched today. The PHAT paper says the AST catalogue is
  on VizieR and the PHATTER paper says ASTs are in the HLSP; exact table identifiers are unverified.
- **Gaia DR4 table counts** come from the ESA DR4 content page as rendered through the fetch tool; the page was
  reported by an earlier search as partly garbled, so individual row counts could be mis-transcribed. The DR4 date
  and 66-month baseline were confirmed on two ESA pages.
- **Post-June-2026 arXiv ids** (2608.07659, 2608.24556, 2610.07481, 2610.35713, 2611.07936): abstracts fetched
  where marked [V]; I have no independent knowledge of these papers, and 2608.24556 is a single-author preprint
  whose claims I did not assess.
- **Prior-art searches** were one or two web queries each. None is a literature review; ADS full-text search was
  not available to me. "Not found" means not found by that query.
- **Not covered at all**: brown dwarfs, white-dwarf cooling physics, solar/space-weather questions (G-Q3, G-Q4),
  asteroseismology practice in detail, JWST dusty-star surveys, Magellanic Cloud surveys beyond one snippet, and
  star-formation-region work. Absence here is a gap in this file, not a finding.
