> **What this file is.** Written on 2026-11-29 by one Claude agent as input to `docs/mandate/FIELD_STUDY.md`: a survey of one area of astrophysics. It cites
> pages fetched that day and marks what it could not verify. The agents' web-search budget ran out part-way, so every "nobody
> has done this" is weak. **Not refereed by a person.** Pointers, not findings.

# The machinery of astronomy: where practice was shaped by scarce careful labour

Research date: 2026-11-29. Area: how the field works (pipelines, flags, selection functions, cross-matching, archives, software, statistics, time allocation, publication, citizen science, response to AI agents).

How to read this file:

- Every factual claim carries a URL or arXiv id that was fetched or returned by a search in this session.
- "JUDGEMENT:" marks my own inference.
- "FROM MEMORY:" marks something I believe but did not fetch. Treat it as unverified.
- "COULD NOT VERIFY" marks things I looked for and did not find, or could not reach. Section 7 collects them.
- Limitation that affects section 4: the shared web-search budget ran out partway through. Prior-art searches for several inversions were therefore one query deep or not run at all. Each inversion says which. Absence of prior art below means "not found in the search stated", never "does not exist".

## 0. The astronomer's six claims, tested against this area

| Claim | Verdict from primary sources |
|---|---|
| Telescope time at ~1 in 13 | Holds for JWST only. JWST Cycle 5: 2,930 proposals, 254 accepted (1 in 11.2), 99,782 h requested for ~8,000 h (1 in 12.5 by hours) (https://www.stsci.edu/contents/newsletters/2026-volume-43-issue-01/jwst-cycle-5-proposal-selection). HST Cycle 33 was 7:1 in orbits, 6:1 in proposals (https://hst-docs.stsci.edu/hstos). ALMA Cycle 12 was 7.0 (https://almascience.eso.org/documents-and-tools/cycle12/cycle12-proposal-process). |
| Projects take years | Median holds at roughly two years. HST: first paper within 1.5 yr for 50% of programmes, 3.8 yr for 80% (arXiv:2512.18101). ALMA: median 2.1 yr from data delivery (arXiv:2601.16687). Chandra: median 2.36 yr from observation (arXiv:1110.1212). |
| Artificial star tests redone by everyone, never shared | Partly supported. PHAT ran ~10^5 fake stars per field, 5.4 million per brick (arXiv:1204.0010); a later PHAT analysis used real tests at only 6 positions and simulated the rest by local density (arXiv:1708.02617); GHOSTS injected ~2,000,000 per field one at a time (arXiv:1507.06657). I found no bulk public release of artificial-star catalogues. One per-dataset neural model with released code exists (arXiv:2405.19135). |
| Stars with two measurements ignored | An analogue exists at scale: 343,964,953 Gaia DR3 sources have two-parameter (position-only) solutions (https://cosmos.esa.int/web/gaia/dr3). Whether they are ignored in practice: COULD NOT VERIFY. |
| Automatic archive photometry unused | COULD NOT VERIFY. Counter-evidence on data (not on pipeline photometry): HST archival papers now outnumber original-team papers by more than 3 to 1 (arXiv:2512.18101). |
| Heterogeneous data avoided | Supported in one measurable form: only about 10% of MAST science articles analyse data from more than one MAST mission (arXiv:2512.18101). |

## 1. MAP: the area's central open questions and their measurement chains

These are questions about the field's own machinery, stated by people who run it.

**Q1. What fraction of what telescopes collect becomes science, and why does the rest not?**
Stated by: ESO (arXiv:1802.03272), STScI (arXiv:2512.18101), ALMA (arXiv:2601.16687), Chandra (arXiv:1110.1212).
Chain: observing programme, archive ingest, librarians link refereed papers to programme IDs (telbib, MAST bibliography, ALMA bibliography), count programmes with zero papers, poll the PIs.

**Q2. Is proposal ranking reproducible, and does the review format matter?**
Stated by: Patat (arXiv:1805.06981), Kerzendorf et al. (arXiv:2004.04165), Carpenter and Corvillon (arXiv:2606.22160).
Chain: proposals, referee grades, panel discussion, ranked list, cutoff set by oversubscription. Test: compare independent panels or sub-panels on the same proposals.

**Q3. What is the selection function of a catalogue, and who is responsible for providing it?**
Stated by: Rix et al. (arXiv:2106.07653), who argue volume-complete cuts "needlessly" discard bright rare objects; Cantat-Gaudin et al. (arXiv:2208.09335).
Chain: pixels, detection, deblending, quality filtering, catalogue, user subsample cuts, population inference. The selection function is the probability of surviving every step, as a function of position, magnitude, colour and crowding.

**Q4. How should pipelines be designed, funded and sustained so that archived data are usable?**
Stated by: Astro2020, Sec. 4.5.1 recommendation that NSF and stakeholders "develop a plan to address how to design, build, deploy, and sustain pipelines" (https://www.nationalacademies.org/read/26141/chapter/6).
Chain: raw frames, calibration frames, instrument pipeline, science-ready products, archive, user.

**Q5. Who maintains the software the field runs on?**
Stated by: Muna et al., "The Astropy Problem" (arXiv:1610.03159); Astro2020 Sec. 4.5.2 finding that software developers "are not adequately funded or supported by existing structures" (same chapter URL).
Chain: volunteer or grant-funded maintainers, releases, every downstream analysis.

**Q6. With discovery outrunning follow-up, which candidates get checked?**
Stated by: Kulkarni (arXiv:2004.03511), who found about a tenth of reported transients were spectroscopically classified; Rehemtulla et al. (arXiv:2512.11959).
Chain: difference imaging, alert, broker filter, human or ML triage, spectroscopic time, classification, sample.

**Q7. Are published results reproducible from the paper as written, and are quoted errors and significances calibrated?**
Stated by: Allen et al. (arXiv:1801.02094); Croft and Dailey (arXiv:1112.3108); Vaughan et al. (arXiv:1606.02620); Wang et al. (arXiv:2609.35900).
Chain: catalogue, sample cuts, model fit, quoted value with error bar, later independent measurement.

**Q8. How should the field absorb AI-written text and AI-run analyses?**
Stated by: arXiv (https://blog.arxiv.org/2025/10/31/attention-authors-updated-practice-for-review-articles-and-position-papers-in-arxiv-cs-category/), AAS journals (https://journals.aas.org/author-llm-guidelines), ESO (Messenger 194, doi 10.18727/0722-6691/5385), Rawat and Flek (arXiv:2604.25345).
Chain: agent output, human author certification, moderation, refereeing, the literature.

## 2. WHERE THE TIME GOES

### Q1 chain (data to papers)

- **Programmes with no paper.** ESO: 1,278 of 2,716 programmes from Periods 78 to 90 (47.1%) had no refereed paper by April 2016; the rate ran from 22.1% (HARPS) to 62.1% (CRIRES) (arXiv:1802.03272). ESO's own blog says that after correcting for publication delay the "wasted" fraction is about 25% (https://messenger.eso.org/public/blog/how-productive-is-the-vlt).
- **Self-reported reasons at ESO.** Most common: still working on the data. "Inconclusive results" about 12%. Lack of resources about 10% (same blog; these three figures are from the interview, not the abstract).
- **HST.** About 6,800 of 7,700 GO, GTO, SNAP and DD programmes through Cycle 29 (88%) have at least one science publication (arXiv:2512.18101, Sec. 4). That leaves roughly 900 programmes with none.
- **ALMA.** About 70% of observed projects published, across 2,670 projects and 4,190 papers, 2012 to 2024 (arXiv:2601.16687).
- **Chandra.** Roughly 10% of exposure time stays unpublished long term (arXiv:1110.1212).
- **Limiting factor.** Human attention, by the PIs' own account at ESO. Not photons: the data exist. JUDGEMENT: the 12% "inconclusive" share is the field's unpublished null results, and nobody has an incentive to write them up.

### Q2 chain (time allocation)

- **Noise in grading.** ESO, about 15,000 proposals, more than 140,000 grades: a proposal in one referee's top quartile is in another's top quartile about one third of the time; the middle quartiles agree barely better than chance. Two six-person panels agree on top-quartile proposals 55 +/- 5% of the time (arXiv:1805.06981).
- **Format barely matters.** ALMA, more than 20,000 proposals and 160,000 reviews over 13 cycles: distributed review reproduces panel ranking trends; individual rank dispersion is "substantial" under both and discussion only partly reduces it; 10% of roughly 16,000 reviews per cycle were rated low quality (arXiv:2606.22160). ESO's distributed-review trial was "statistically the same" as a panel (arXiv:2004.04165).
- **Labour.** JWST Cycle 5 used 191 discussion panelists and 322 external panelists (STScI URL above). ALMA Cycle 12 used 1,018 reviewers (ALMA URL above). Grant proposals cost on average 116 PI hours and 55 co-I hours each, and time spent writing did not predict funding (arXiv:1503.04201; that figure pools 113 astronomers with 82 psychologists and covers grants, not telescope proposals).
- **Limiting factor.** Photons set the cutoff (oversubscription). Human judgement variance decides who falls on which side of it.

### Q3 chain (selection functions)

- **Who publishes one.** Kepler DR25 released its catalogue together with all simulated data used to measure completeness and reliability: above 85% complete and 98% reliable below 100 days; 76.7% complete and 50.5% reliable for low signal-to-noise candidates at 200 to 500 days around FGK dwarfs (arXiv:1710.06758). Gaia's was built after the fact by an outside group, calibrated on DECaPS (arXiv:2208.09335), with a tool for subsamples (Castro-Ginard et al., A&A 677, A37, 2023, https://ui.adsabs.harvard.edu/abs/2023A%26A...677A..37C/abstract).
- **Who does not.** A 2024 Gaia-APOGEE paper states that rejecting RUWE above 1.4 has become a standard first step and that the selection biases of that filter "have not been investigated to our knowledge" (arXiv:2401.05023; quote returned by search from the paper body, not from the abstract I fetched).
- **Limiting factor.** Labour and convention. The data needed to build a selection function are usually public.

### Q4 and Q5 chains (pipelines and software)

- 90% of 1,142 surveyed astronomers write some of their own software; 8% had substantial training, 49% little, 43% none (arXiv:1507.03989).
- Of 285 codes used in a sample of 2015 astrophysics papers, 58% had source available for download (arXiv:1801.02094).
- Astropy has no single institution responsible for funding or sustaining it (search summary of doi 10.3847/1538-4357/ac7c74). Its 2026 funding cycle was capped at $250,000 and one year "due to funding uncertainties" (https://groups.google.com/g/astropy-dev/c/ArRKRkqaR2M).
- ALMA pipelines calibrate and image 95% of data (Astro2020 Sec. 4.5.1). An ALMA memo notes that, unlike HST or Spitzer, reduced images are not directly available for all ALMA raw data (https://library.nrao.edu/public/memos/alma/main/memo614.pdf).
- **Limiting factor.** Incentives. The decadal survey says so directly.

### Q6 chain (follow-up)

- About a tenth of transients reported to the Transient Name Server in 2019 were spectroscopically classified (arXiv:2004.03511). A later paper repeats about 10% and reports reaching about 73% in one targeted programme (arXiv:2403.05620).
- TESS: 4,823 project candidates awaiting confirmation as of the Exoplanet Archive's October 2026 note (https://exoplanetarchive.ipac.caltech.edu/docs/exonews_archive.html). A single automated search of 2.2 million stars added about 1,000 new candidates and validated 118 planets (arXiv:2603.22597).
- Rubin issued about 800,000 alerts on its first night in February 2026 and expects up to 7 million per night (https://rubinobservatory.org/news/first-alerts and search summary of Rubin pages).
- **Limiting factor.** Spectroscopic photons, clearly. Triage labour second.

### Q7 chain (statistics and replication)

- Cosmological parameters, 637 measurements, 1990 to 2010: before 2000 error bars were underestimated by about a factor of 2; of 28 Omega_Lambda measurements after 2003 only 2 were more than 1 sigma from WMAP (expected about 9), which the authors read as confirmation bias (arXiv:1112.3108).
- Periodic quasars: red-noise simulations often reproduce the few-cycle "period" claimed for PG 1302-102 out of 243,486 quasars searched (arXiv:1606.02620). Added ASAS-SN data lowered the evidence (arXiv:1803.05448).
- Open clusters: several catalogued clusters are asterisms, and the authors say those they discuss are "only a fraction" of the erroneous entries (arXiv:1911.07075).
- Reproduction by agents: 11 of 13 Nature astronomy papers contained an ambiguity that prevented a uniquely specified reproduction path. In one controlled case 12 defensible analysis paths gave 2.16 to 3.53 kpc for a quantity published as about 2.70 kpc, and only one path recovered it (arXiv:2609.35900).
- **Limiting factor.** Attention and incentives. Nobody is paid to re-test.

### Q8 chain (AI)

- arXiv CS now requires prior peer review for review and position papers, citing "hundreds of review articles every month" (arXiv blog URL above). arXiv suspends authors for one year on "incontrovertible evidence of hallucinatory AI generation"; monthly submissions passed 30,000 in early 2026 (https://cerncourier.com/a/arxivs-one-strike-rule-on-ai/).
- AAS journals, guidelines first posted 9 September 2026: AI cannot be an author; "LLMs may not be used to generate any portion of a manuscript unsupervised"; all use must be disclosed (https://journals.aas.org/author-llm-guidelines).
- ESO survey, 827 responses: about 23% use LLMs to draft proposals (33% of PhD students, 18% of faculty); about 3% use them to review. Reviewers are now prohibited from processing proposals with AI tools without written consent (Messenger 194, doi 10.18727/0722-6691/5385, text read from the PDF).
- JWST Cycle 5 required declaring generative-AI use; 75 proposals were disqualified, for anonymity violations among other causes (STScI URL above).
- Agents: best model scored under 20% on ReplicationBench (arXiv:2510.24591). CMBAgent's main failure was "silent incorrect computation" that runs and looks valid (arXiv:2604.25345). Denario released 11 AI-generated drafts scored by experts (arXiv:2510.26887).
- **Limiting factor.** Moderator and referee attention. The system's response so far is to restrict input, not to add verification.

## 3. CONVENTIONS THAT LOOK LIKE SCARCITY

**C1. A programme that yields no paper leaves no record.**
Done: null or inconclusive data sit in the archive with nothing written. Why: a non-detection paper costs the same labour as a detection paper and earns less. Standard: 47.1% of ESO programmes (arXiv:1802.03272), about 12% of HST programmes (arXiv:2512.18101), about 30% of ALMA projects (arXiv:2601.16687). Cost: upper limits never enter population statistics; the literature over-represents detections.

**C2. Selection functions are left to the user.**
Done: catalogues ship without a completeness model; users impose a conservative magnitude or volume cut. Why: characterising completeness needs injection tests or a deeper truth survey. Standard: Rix et al. wrote a tutorial because it was not routine (arXiv:2106.07653). Cost: their stated one, that volume-complete samples throw away bright rare members.

**C3. Quality flags are used as hard rejections with a round-number threshold.**
Done: RUWE < 1.4 as a first step in Gaia queries. Why: one line of SQL. Standard: arXiv:2401.05023 calls it standard and says its biases were uninvestigated. Cost: the cut is correlated with binarity, so it changes the population. About 40% of spectroscopic binaries pass it anyway, and 17% of nearby-star catalogue sources fail it (both figures from search summaries of later papers, not fetched directly). A sky-varying threshold does better (arXiv:2404.14127).

**C4. Sources with partial solutions are dropped.**
Done: 344 million Gaia DR3 sources have positions only (ESA URL above). Why: no parallax or proper motion means no place in most analyses. Standard: COULD NOT VERIFY how often they are used. Cost: unknown; that is the point.

**C5. Completeness simulations are run privately, per field, and summarised.**
Done: artificial-star tests per image. Why: cost. One early case took nearly a month on a workstation (arXiv:1011.3892, reporting Bolte 1994). Standard: arXiv:1204.0010, arXiv:1507.06657. Cost: teams substitute models for tests (6 real positions for more than 800 PHAT fields, arXiv:1708.02617), and nobody else can reuse the tests.

**C6. Candidate lists are published and not re-tested when more data arrive.**
Done: large searches publish candidates at a chosen threshold. Why: the follow-up is someone else's proposal. Standard: arXiv:1606.02620 and arXiv:1803.05448 show it took separate papers to re-test one object. Cost: candidate catalogues with unknown false-positive rates are cited as populations.

**C7. Analysis choices are specified loosely enough that the published number is one of several defensible answers.**
Done: methods sections omit cuts, masks and zero-point treatments. Why: page limits and habit; private code (42% of codes not downloadable, arXiv:1801.02094). Standard: 11 of 13 Nature papers (arXiv:2609.35900). Cost: the quoted error bar excludes specification variance. In the one measured case that variance spanned 2.16 to 3.53 kpc.

**C8. Error bars and significances are not audited after the fact.**
Done: nobody tracks whether quoted 1-sigma intervals covered later values. Why: it requires reading hundreds of papers. Standard: Croft and Dailey is the single study I found, and it stops at 2010 (arXiv:1112.3108). Cost: pre-2000 errors were low by a factor of 2; post-2003 values clustered too tightly.

**C9. Most analyses use one mission.**
Done: about 90% of MAST science articles use a single MAST mission (arXiv:2512.18101). Why: each instrument has its own calibration, flags and formats. Cost: JUDGEMENT: cross-calibration errors go unnoticed and time baselines are shorter than the archives allow.

**C10. Cross-identifications are trusted and errors propagate.**
Done: names resolved through SIMBAD or copied from earlier tables. Why: checking each identity by hand does not scale. Standard: only case studies exist: a wrong white-dwarf identification traced to a 1983 paper and propagated to SIMBAD and ESO (arXiv:1207.6042); 13 cross-identifications in one carbon-star paper found to be random associations (search summary; primary not fetched). Cost: unknown rate, which is itself the finding.

**C11. Proposal ranking noise is known and accepted.**
Done: a single panel pass decides. Why: reviewer time. Standard: arXiv:1805.06981, arXiv:2606.22160. Cost: near the cutoff the outcome is close to a lottery among the middle quartiles.

**C12. Software is written privately by untrained authors and maintained by volunteers.**
Standard: arXiv:1507.03989, arXiv:1610.03159, Astro2020 Sec. 4.5.2. Cost: results that cannot be re-run; shared infrastructure on one-year budgets.

## 4. INVERSIONS

Ranked by (value if it works) x (chance it is not already done) x (feasibility in weeks). The ranking is JUDGEMENT.

**I1 (inverts C7 and C3). Specification-grid replication of Gaia-based published numbers.**
- Data: Gaia DR3 via the ESA archive TAP service (https://gea.esac.esa.int/archive/); the papers' own tables on VizieR.
- Measurement: pick about 20 papers with a single headline number derived from public Gaia data. First reproduce it on the path the paper specifies. Then run a declared grid: RUWE threshold (none, 1.25, 1.4, sky-varying from arXiv:2404.14127), parallax zero-point treatment, magnitude limit, extinction map. Report the spread against the quoted error.
- Control that could embarrass it: papers with public code must reproduce at their own path first. If they do not, the harness is wrong and nothing downstream counts.
- Result that would matter: the ratio of specification spread to quoted uncertainty across 20 papers. If it is typically above 1, quoted errors in this literature are systematically too small.
- Compute: laptop to under $100.
- Prior art: arXiv:2609.35900 did this for one paper with 12 paths; arXiv:2510.24591 benchmarks agents on 19 papers but scores the agents, not the papers. Search run: one query on computational reproducibility audits in astrophysics. No study reporting the spread across many papers was found.

**I2 (inverts C1). A census of public ALMA projects that have no publication.**
- Data: ALMA Science Archive. Its query form accepts "0" in the Publication count field with "public data only" checked (ALMA archive help, https://almascience.eso.org/alma-data/archive/archive-documentation; described in the search summary, page not opened).
- Measurement: for each unpublished public project, take the archive's pipeline products, measure flux or a 3-sigma limit at the proposed target, and classify the project as clean non-detection, detection never written up, or unusable data.
- Control: run the identical procedure, blind, on a matched random sample of published projects and compare with the published fluxes. A low recovery rate kills the census.
- Result that would matter: the split among the three classes, and a table of upper limits. ESO PIs self-report about 12% "inconclusive" (ESO blog URL above); an independent measurement of that share is a direct estimate of publication bias.
- Compute: under $1,000 cloud, dominated by image download.
- Prior art: ALMA itself uses the same query to poll non-publishing PIs (ESO Messenger 167). One 2026 catalogue cross-matches European-archive disk observations against the literature (arXiv:2605.30023). Search run: one query on systematic reanalysis of unpublished archival programmes. Nothing systematic found for ALMA, HST or VLT.

**I3 (inverts C10). An identity audit of literature tables.**
- Data: VizieR tables through TAP (https://tapvizier.cds.unistra.fr/); SIMBAD name resolution; Gaia DR3 positions and proper motions.
- Measurement: for every table that lists both a designation and coordinates, resolve the name, propagate the Gaia position to the table's epoch, and compute the offset. Flag offsets inconsistent with the stated precision.
- Control: inject known name swaps and confirm they are caught; hand-check 100 flags; treat high-proper-motion stars as the expected false-alarm class.
- Result that would matter: an error rate per thousand rows by publication year, and a correction list CDS can ingest.
- Compute: laptop.
- Prior art: only case studies (arXiv:1207.6042; a VizieR "problems.dat" file documenting copied position errors, https://cdsarc.cds.unistra.fr/VizieR/ftp/0/catv/iii/227/problems.dat). Search run: one query on SIMBAD, NED and VizieR misidentification rates. No rate found.

**I4 (inverts C8). Extend Croft and Dailey from 2010 to 2026.**
- Data: ADS abstracts and arXiv full text for papers reporting H0, S8, Omega_m, w.
- Measurement: extract value, error and method; test whether pulls between independent measurements are under-dispersed; compare analyses that state they were blinded (HSC, DES, DESI describe blinding in arXiv:2304.00701, arXiv:2010.01138, arXiv:2404.07282) with those that do not.
- Control: reproduce their 1990 to 2010 numbers first, including 2 of 28 Omega_Lambda values beyond 1 sigma.
- Result that would matter: whether clustering toward the reference value persisted after blinding became common.
- Compute: laptop plus model calls, under $100.
- Prior art: arXiv:1112.3108. Search run: one query on significance distributions and publication bias in astronomy; no update found. Weakness: with H0 in tension there is no agreed truth, so only dispersion tests are clean.

**I5 (inverts C6). Out-of-sample re-test of published periodic-candidate catalogues.**
- Data: ZTF public data releases at IRSA, ATLAS forced photometry, ASAS-SN Sky Patrol.
- Measurement: fix each published period and phase, then score data taken after the paper's cutoff against sinusoid and red-noise models.
- Control: simulated red-noise light curves selected the same way must fail at the predicted rate (arXiv:1606.02620).
- Compute: under $100.
- Prior art: done for PG 1302-102 (arXiv:1803.05448) and for one PS1 field (cited there). Whether the full CRTS and PTF lists have been re-tested with ZTF: COULD NOT VERIFY; FROM MEMORY I believe this has been attempted. Low novelty odds.

**I6 (inverts C2). Measure the real completeness of catalogues that state a limit.**
- Data: VizieR catalogues with a claimed completeness magnitude; Gaia DR3 with its selection function (arXiv:2208.09335) as truth.
- Measurement: completeness against magnitude and crowding versus the claimed limit, using the subsample method (A&A 677, A37).
- Control: recover Kepler DR25 and APOGEE functions that are already published.
- Compute: under $100.
- Prior art: the GaiaUnlimited method exists for Gaia subsamples. Applying it across literature catalogues: not searched (budget).

**I7 (inverts C4). Characterise the 344 million position-only Gaia sources.**
- Data: Gaia DR3 `astrometric_params_solved` (column name FROM MEMORY), Pan-STARRS1, DECaPS, unWISE.
- Measurement: proper motions from cross-epoch positions; what the sources are.
- Control: degrade five-parameter sources to positions and recover their known motions.
- Caveat: this project's own notes put Gaia DR4 on 2026-12-02 (not verified on the web). DR4 would supersede the result within days, or grade a sealed prediction if one were registered first.
- Prior art: not searched (budget).

**I8 (inverts C5). A shared completeness emulator from public artificial-star tests.**
- Blocked on data: I found no bulk public artificial-star catalogues. Prior art already covers the per-dataset version (arXiv:2405.19135) and a density-based substitute (arXiv:1708.02617). Lowest rank.

## 5. WHERE AI WOULD NOT HELP

- **Oversubscription.** JWST has about 8,000 hours a year against about 100,000 requested (STScI URL above). Better proposals or better review do not create hours. Analysis labour changes who wins, not how much is observed.
- **Spectroscopic classification.** The 10% classified fraction (arXiv:2004.03511) is set by telescope time. Triage can choose better targets; it cannot take spectra. Photometric classification is already a crowded field (arXiv:2512.11959).
- **Proposal-ranking noise.** The dispersion is described as intrinsic variation in reviewer judgement (arXiv:2606.22160). Proposals and grades are confidential, so there is no public dataset to work on, and ESO forbids reviewers from running proposals through AI tools (Messenger 194).
- **Unpublished programmes lost to weather or instrument failure.** Some share of the non-publishing programmes has no usable data. No analysis recovers it. The size of that share: COULD NOT VERIFY (the ESO survey has it; I did not retrieve the breakdown).
- **Software sustainability.** Astropy's problem is funding and career structure (Astro2020 Sec. 4.5.2). JUDGEMENT: agents writing code could worsen review load on volunteer maintainers. I have no evidence either way.
- **Trust.** arXiv and AAS are tightening intake in response to AI output. More agent-written analysis lands in a system whose moderators already report "major strain" (CERN Courier URL above). The measured failure mode of astronomy agents is plausible wrong answers with no error signal (arXiv:2604.25345). More labour of that kind subtracts value.
- **Calibration floors.** Where a pipeline's systematic floor is set by detector physics, re-reduction does not help. I did not research specific instruments here.

## 6. THE TOP THREE

**1. Specification-grid replication (I1).**
Take 20 published numbers derived from public Gaia DR3 data. Reproduce each on the paper's stated path, then across a declared grid of defensible choices: RUWE threshold, parallax zero point, magnitude limit, extinction map. Report specification spread against quoted error. The one existing case found 2.16 to 3.53 kpc across 12 paths for a published 2.70 kpc (arXiv:2609.35900). A 20-paper distribution would tell specialists whether that case is typical. It is embarrassed if papers with public code fail to reproduce at their own path. It fits Oddsky directly: every path is a replayable computation and the grid is registered before it runs. Laptop scale.
Start tomorrow: choose the first paper and issue its sample query against `gaiadr3.gaia_source` at https://gea.esac.esa.int/archive/, once with `ruwe < 1.4` and once without.

**2. Census of unpublished public ALMA projects (I2).**
About 30% of observed ALMA projects have no paper (arXiv:2601.16687), and the archive can list them. For each, measure a flux or upper limit at the proposed target from archive products and classify the outcome. The blind control on published projects decides whether the measurements are trustworthy. The deliverable is a table of limits plus the first independent estimate of how many unpublished programmes were clean nulls. ESO PIs self-report about 12%. Risks: interferometric products vary in quality, and some PIs are still working on their data, so the output must be limits and classifications, not scooped science.
Start tomorrow: ALMA Science Archive query form, Publication count = 0, public data only, export the project list.

**3. Identity audit of literature tables (I3).**
For VizieR tables carrying both names and coordinates, resolve each name, propagate Gaia positions to the table epoch, and flag disagreements. Injected swaps and a 100-row hand check calibrate it. The output is an error rate by year and a correction list. It is deterministic, cheap, and useful to CDS whether the rate is high or low. Only case studies of such errors were found. It is the least glamorous of the three and the one most certain to produce a sound result.
Start tomorrow: at https://tapvizier.cds.unistra.fr/, list tables whose columns include both a name-type and a position-type field, starting with one year of one journal.

Highest-variance alternative: I4, the Croft and Dailey extension. It has more interest for cosmologists and a clean built-in control, but it depends on extraction accuracy across a thousand papers.

## 7. WHAT I COULD NOT VERIFY

- **Prior art for I3, I4, I6, I7, I8 and for LLM-based error detection in published papers.** The shared search budget ran out. Searches were one query deep or not run, as stated per item.
- **Whether automatically produced archive photometry goes unused.** No usage statistics found for the Hubble Source Catalog or equivalents.
- **Whether Gaia two-parameter sources are ignored in practice.** No source found.
- **Any bulk public release of artificial-star test catalogues.** One search; none found.
- **Erratum rates for ApJ, MNRAS or A&A.** One search returned only other fields. An ADS query on document type would answer it; not run.
- **Median submission-to-acceptance time for ApJ or AJ.** Only an ApJ Letters 2021 figure surfaced (54 days receipt to acceptance, https://aas.org/posts/news/2022/01/aas-journals-absolutely-amazing, via search summary).
- **A time-use survey of astronomers with percentages by activity.** Found only a dissertation summary: 10 to 20 hours a year at the telescope and 70% of time at a computer (https://aui.edu/wp-content/uploads/2018/01/Astronomers_Spuck-Dissertation_b.pdf, via search summary).
- **AAVSO International Database size.** The AAVSO page returned HTTP 403. Not "nothing found".
- **IRSA and NOIRLab archive usage statistics.** Not retrieved. CDS: about two million queries a day as of a 2022 CDS video (https://podv2.unistra.fr/video/48367-cds-queries-over-24h/, via search summary).
- **Zooniverse.** One billion classifications (June 2026) and more than 3 million volunteers come from search summaries of https://cse.umn.edu/node/195036 and NASA pages, not from pages I opened. No data found on lag from project launch to paper.
- **Hubble dual-anonymous outcomes.** Johnson and Kirk (PASP 132, 034503, 2020) was not fetched. Secondary summary: 15,545 applicants over 16 cycles; female-led proposals more likely to be accepted in the five cycles after the change (https://gap.hks.harvard.edu/dualanonymization-yields-promising-results-reducing-gender-bias-naturalistic-field-experiment).
- **Astropy maintainer headcount and the CHASE 2025 sustainability study.** The PDF timed out.
- **The ACT collaboration's objection to an AI-generated analysis.** Reported in a search summary of arXiv:2605.14791; the abstract page does not mention it.
- **ESO non-publication reasons in full.** The 12% and 10% figures come from an ESO blog interview, not the paper.
- **RUWE figures (40% of spectroscopic binaries pass; 17% of nearby sources fail).** From search summaries of later papers.
- **Exact ALMA and VizieR query syntax and the Gaia column name in I7.** From memory or help-page summaries.
- **Gaia DR4 date.** From this project's own notes only.
- **Rubin's current nightly alert count and DR1 date.** First-night figure and "about June 2028" come from search summaries.
- **Astro2020 chapter 4.** Only the first 100,000 characters were read.
