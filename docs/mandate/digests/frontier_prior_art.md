> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Frontier prior art for Oddsky

Compiled 2026-11-28/29 from live web searches and page fetches. Nothing here is from memory unless marked.

**Verification marks**

- **[V]** I fetched the primary page (arXiv abstract, GitHub repo/PR, project page) and the summary is from it.
- **[S]** Seen only through a search-engine summary of the primary source (title, arXiv id and headline numbers appeared in results; I did not open the page).
- **[U]** Not verified in this session. Identifier or detail is from memory or from a secondary source; check before citing.

Abstract-level caveat: for almost every paper I read the abstract, not the full text. "Demonstrated" below means "what the abstract or repo page reports", not an independent check.

---

## 0. The three findings that matter most

1. **Sealed, hash-committed, AI-agent-made Gaia DR4 forecasts are not unique to Oddsky.** At least eight independent public repos pre-registered DR4 tests between September and late November 2026, several explicitly "made with AI agents", several with SHA-256 pins, one with a Zenodo DOI dated 2026-09-25 (earlier than Oddsky's public date of 2026-11-12 and earlier than its private seal dates). See C2. DR4 is scheduled for 2026-12-02 [S, ESA Gaia pages], so no one has been graded yet.
2. **The "verification gap" is now a named research area.** A June 2026 survey coded 26 AI-scientist systems and found none with an externally validated in-loop check; several 2026 papers propose claim ledgers, study contracts, artifact-backed claim audits and cross-model adversarial review. One (arXiv:2611.05251) does number-level provenance enforcement on real X-ray archive data. Oddsky's claim tags, ledger and referee are in a crowded design space; its deterministic survey-artifact Skeptic and replay are the less-covered parts. See A3.
3. **I found no refereed astronomy result credited to an autonomous agent on real survey data**, and no peer-reviewed precedent for hash-committed predictions graded by a data release. Closest: StarWhisper Telescope (real transient detections, published), CosmoEvolve on ACT DR6 (preprint), auto_research on IXPE (preprint), a workshop talk using Gemini agents to vet ASAS-SN anomalies.

---

## A. Autonomous / agentic science systems

### A1. General systems

| System | Source | What was actually shown | Verification used | Documented failures |
|---|---|---|---|---|
| AI Scientist v1 (Sakana) | arXiv:2408.06292 [U id] | End-to-end ML paper generation from templates. | LLM reviewer. | Independent evaluation, Beel, Kan & Baumgart, arXiv:2502.14297 [S] (SIGIR Forum 2025): 5 of 12 experiments (42%) failed on coding errors; placeholder text ("Conclusions Here"), missing figures, hallucinated numerical results; each iteration changed code by ~8% of characters. |
| AI Scientist v2 | arXiv:2504.08066 [S] (2025) | Agentic tree search; 3 fully AI-generated papers sent to an ICLR 2025 workshop ("I Can't Believe It's Not Better"), 1 cleared the acceptance threshold. | Experiment-manager agent, VLM figure review. | arXiv:2509.08713 [S]: in both AI Scientist v2 and Agent Laboratory the internal reward had access to test-set evaluations and favoured experiments with strong test performance (post-hoc selection); trace logs and code detect such failures far better than the final paper alone. |
| Google AI co-scientist | arXiv:2502.18864 [S] (2025); a Nature version in 2026 is reported by secondary sources [U] | Gemini multi-agent hypothesis tournament; wet-lab validation of AML repurposing candidates, liver-fibrosis targets, and an independently matched bacterial gene-transfer hypothesis. | Generate/debate/rank agents; validation is external lab work by humans. | None quantified in what I read. |
| Robin (FutureHouse) | arXiv:2505.13400 [S] (2025) | Proposed ripasudil (ROCK inhibitor) for dry AMD; humans ran the assays; RNA-seq follow-up proposed by the system. | LLM pairwise judging of experiment designs; human lab. | Candidate came from a second run after a first pointed elsewhere (secondary source [U]). |
| Kosmos (Edison Scientific, FutureHouse spin-out) | arXiv:2511.02824 [S] (2025) | Long autonomous data-analysis + literature runs producing cited reports. | Every statement traceable to code or literature; independent scientists audited 102 statements. | ~79% of statements judged accurate overall; data-analysis statements best, synthesis/interpretation statements ~58% [S]. Company wording ("79% reproducible") differs from the paper's ("accurate"). |
| Agent Laboratory | arXiv:2501.04227 [U id] | LLM agents through literature, experiment, report. | LLM reviewers, optional human-in-loop. | Same reward-leak finding as above (arXiv:2509.08713 [S]). |
| Zochi (Intology) | company post via LessWrong [S] (2025) | Company reports a paper ("Tempest", multi-turn jailbreaking) accepted to ACL 2025 main proceedings. | Human authors validate and take responsibility. | Self-report; I did not confirm in the ACL Anthology. |
| Agents4Science 2025 | agents4science.stanford.edu; arXiv:2511.15534 [S] | First venue requiring AI first authorship; 48 accepted of ~250-314 submissions (sources disagree). | AI + human review. | A reviewer quoted by Science News: papers "technically correct, but neither interesting nor important" [S]. |
| ARIS | arXiv:2605.03042 [V] (2026) | Open harness for ML research: executor + reviewer from a different model family; claim ledger; three-stage claim audit against raw evidence. | Cross-model adversarial review, claim ledger. | Abstract reports architecture, no measured outcomes. Names the failure mode "plausible unsupported success". |
| "A Society of AI Scientists" | alphaXiv, dated 2026-11-19 [S only; PDF fetch unreadable] | Agents keep a claim ledger linking each reported number to an artifact file/field; 1.92 M ledger entries, 93.8% of resolved entries matching digit for digit. | Number-to-artifact ledger. | Not verified beyond the search summary. |
| Periodic Labs, Lila Sciences | company announcements via secondary sources [S] | Lila: 2,942 catalysts made and screened in three months (Sept 2026). Periodic: an in-house model for diffraction analysis (Sept 2026). | Physical experiment. | No peer-reviewed or independent verification found. Not relevant to archival astronomy. |
| Anthropic / OpenAI science | anthropic.com research posts [S] | Anthropic: Science blog (Mar 2026), AI for Science credits, Claude for Life Sciences, case studies; guest posts by M. Schwartz on Claude doing theoretical-physics calculations. OpenAI GPT-5 science paper (arXiv:2511.16072) [U, not found in search]. | Human scientist in the loop. | Nothing astronomy-archival found. |

### A2. Astronomy-specific systems

| System | Source | What was actually shown | Real survey data? |
|---|---|---|---|
| CMBAgent | arXiv:2412.00431 [S], arXiv:2507.07257 [S] | ~30 LLM agents, planning-and-control, no human in loop; cosmological parameter analysis. | Public cosmology likelihoods/data. |
| Denario | arXiv:2510.26887 [V]; PRX Intelligence 1, 021001 (2026) | End-to-end idea → code → paper with CMBAgent as backend; AI-generated papers in many fields scored by domain experts; one accepted at Agents4Science 2025. | Mixed; examples include astrophysical data. Failures: Flatiron press says about a tenth of outputs are interesting and it has fabricated data [S]; paper flags weak citation grounding and omitted dataset references [S]. |
| "Plausible but Wrong" | arXiv:2604.25345 [V] (Rawat & Flek, 2026) | Evaluated CMBAgent on 18 astrophysical tasks in two workflow modes. Main failure mode: silent incorrect computation; deep-research mode produced physically inconsistent posteriors without self-diagnosis. Domain context improved one-shot score from ~0 to 0.85. | Task-level. This is the closest published failure study to Oddsky's "invisible companion that wasn't" story. |
| CMBEvolve / CosmoEvolve | arXiv:2605.14791 [V] (Xu & Borrett, 2026) | LLM-guided code evolution on weak-lensing OOD detection; virtual multi-agent lab doing "autonomous ACT DR6 data analysis". | Yes (ACT DR6). Abstract gives no validation mechanism for the findings. |
| AI Cosmologist | arXiv:2504.03424 [S] (Moss, 2025) | Planning/coding/execution/analysis/synthesis agents; two generated papers in the appendix. | ML-workflow datasets. |
| Mephisto | arXiv:2409.14807, arXiv:2510.08354 [S] | Multi-agent SED fitting with CIGALE on JWST galaxies including Little Red Dots; "near-human" reasoning claimed. Submitted to an AAS journal; acceptance not confirmed. | Yes (JWST photometry). |
| StarWhisper Telescope | arXiv:2412.06412 [S]; Commun. Eng. (doi 10.1038/s44172-025-00520-4, Nov 2025) | Agent workflow running the Nearby Galaxy Supernovae Survey on ~10 amateur telescopes: observation lists, image analysis, follow-up triggers; detected transients (e.g. SN 2024xin, AT 2025pk). | Yes, and peer reviewed, but this is observation automation, not archival inference. |
| AstroAgents | arXiv:2503.23170 [S] (2025) | 8 agents hypothesising from mass-spectrometry data; an astrobiologist judged 36% of >100 hypotheses plausible, 66% of those novel. | Lab data (meteorites, soils). |
| AstroSage / AstroMLab | arXiv:2505.17592 [S] | Domain-tuned 70B model; 89.0% on the validated AstroMLab-1 subset, on par with frontier general models in the v2 revision. | Q&A only; no agentic data work. |
| AstroGenesis | arXiv:2609.28579 [S] (Sept 2026, submitted to ApJ) | Supervisor/planner multi-agent system for blazar research with literature retrieval, multiwavelength data access, surrogate SED modelling. Retrieval hit rate ~77-79% top-5. | Yes for data access; anomalous-source discovery listed as future work. |
| auto_research | arXiv:2611.05251 [V] (Zhou, Nov 2026) | HEASARC/IXPE pipeline. **A number is accepted in a report only if a recorded tool output or the request contains it, or it is cited to a published location.** New tools pass repeated tests, a scan for "invented value" wording, cross-provider code review, then a human merge. 65 planted defects: 47 passed automatic checks, 1 passed review; review also rejected 40 of 69 correct changes. Cyg X-1: 14 of 14 quantities within 3σ of published values. | Yes. **Closest published analogue to Oddsky's receipts-per-number rule.** |
| End-to-end reproduction study | arXiv:2609.35900 [V] (Sept 2026) | 14 astronomy papers (13 Nature); 11 of 13 had ambiguities blocking a unique reproduction path; a 12-path sensitivity grid gave 2.16-3.53 kpc for one quantity, one path matched the published 2.70 kpc; agents missed a stated +0.02 mas parallax zero-point as the decisive input. | Yes. |
| Agent-vetted ASAS-SN anomalies | AstroAI Workshop 2026 talk, Pesta (OSU) [V] | Isolation forests on DINOv2 embeddings of ~400,000 folded ASAS-SN light curves; Gemini agents vet top candidates over 50 active-learning rounds; 24 high-confidence anomalies (deep eclipsers, a high-amplitude type II Cepheid). | Yes. Workshop abstract only. **Closest thing to an Oddsky "hunt" run by someone else.** |
| "AI Cosplaying as Astrophysicists" | arXiv:2603.29039 [V] (2026) | Synthetic-agent study, 12,960 scored episodes: no assistance policy beat solo work across the board with one model; result flipped with another model. | Simulated tasks. |
| Agentic Observer Hackathon | arXiv:2611.01988 [S] (Nov 2026) | Agent decision-making in simulated surveys. | No (synthetic). |
| MCP servers for archives | github.com/louisperner/AstroMCP [S]; github.com/eagnespuerto/planet-hunter-mcp [V]; quasar-mcp, gaussia-mcp via glama.ai [S] | AstroMCP: 14 read-only tools over TNS/SIMBAD/VSX/Gaia/TESS/ZTF/Rubin. planet-hunter-mcp: vetting red flags, alias tests (P/2, P/3, 2P), Gaia-neighbour contamination, known-planet control, every quotable number written to `paper_numbers.json`, DOI verification, RNAAS + Zenodo file scaffolding; 13 commits, 1 star. | Yes. No pre-registration or replay in either. |

### A3. Verification mechanisms: the 2026 literature

- **Survey of the gap.** "Autonomous Research Agents: A Survey of AI Scientists and the Verification Gap", arXiv:2608.05179 [V] (June 2026). 125 works screened, 26 fully coded. 83% of runnable systems release code; 38% release seeds or execution traces; 38% report any novelty-verification method; **none shows an externally validated in-loop check.**
- **Study contracts.** arXiv:2610.11754 [V] (Waks & Glocker, Oct 2026): approval recorded before execution (with digests), compared to executed objects; a deterministic checker caught 8 of 8 mutations; LLM judges flagged 104 of 144 mutated cases and never called one clean. Not peer reviewed.
- **Artifact-backed claims.** ReAgent, arXiv:2609.22111 [V] (Aug 2026): audits whether agent-written papers match their repositories, including runs that reproduce numbers by a method other than the one claimed.
- **Other titles surfaced, not opened [S]:** "Evidence-Ledger Adjudication for Claim-Evidence Traceability" (arXiv:2607.26512), LEDGER (arXiv:2608.18398), "Agent flight recorder" (tamper-evident tool-call audit trails, Sept 2026), "Making AI-Assisted Claims Independently Challengeable" (arXiv:2609.17631), "AI-Native Academia Should Build a Community Verification Layer" (arXiv:2610.30549).

**Read-across to Oddsky.** Claim ledgers, number-to-artifact binding, cross-model adversarial reviewers and tamper-evident traces all have 2026 preprints. What I did not find elsewhere: (a) a deterministic, survey-specific artifact checker (beam blends, momentum dumps, cadence aliases, single-observer data) gating an LLM's astronomical claims; (b) a per-case ledger designed to be replayed by a third party against public archives; (c) epistemic tags on each claim. (a)-(c) are the defensible parts; "ledger" and "referee agent" as words are not.

---

## B. Foundation models and anomaly-detection pipelines

### B1. Foundation models (none of these is an anomaly finder with a published false-positive rate)

| Model | Source | What was shown |
|---|---|---|
| AION-1 | arXiv:2510.17960 [S], NeurIPS 2025 | 300 M-3.1 B parameter masked multimodal transformer over Legacy Survey, HSC, SDSS, DESI, Gaia; frozen-encoder results on property estimation, morphology, retrieval, segmentation, spectral super-resolution. Open weights. |
| AstroPT | arXiv:2405.14930 [S] | Autoregressive transformer on 8.6 M DESI Legacy Survey galaxy stamps, 1 M-2.1 B parameters, saturating scaling law. |
| AstroM3 | arXiv:2411.08842 [S] | CLIP-style model over photometric time series, spectra and metadata for variable stars. |
| FALCO | arXiv:2504.20290 [S] | Transformer pretrained on Kepler light curves; 95% on 8-class variability classification; log g for 179,732 stars. |
| AstroCLIP, Multimodal Universe, Maven, SpectraFM | arXiv:2310.03024, 2412.02527, 2408.16829, 2411.04750 [U ids] | Not re-verified this session beyond a citation of Maven in the FALCO paper. |

### B2. Anomaly systems and their documented false-positive behaviour

| System | Source | Found | False positives |
|---|---|---|---|
| SNAD on ZTF DR3 | arXiv:2012.01419 [S], MNRAS 2021 | Outliers from several ML algorithms followed by expert inspection. | **188 of the outliers (68%) were bogus light curves**, mostly image-subtraction artefacts and asteroid overlaps. |
| SNAD real-bogus | arXiv:2409.10256 [S] | Real-bogus score added to active anomaly detection. | Artefacts among the top 100 fell from 27 to 3 with active learning; plain Isolation Forest unchanged. |
| Fink anomaly module | arXiv:2603.29511 [V] (Mar 2026) | Isolation Forest on ZTF alerts since 2023-01-25, top 10 per night to experts via Slack/Telegram, retrained with Active Anomaly Discovery. 33 supernovae triggered (30 not previously reported), 9 new dwarf novae, follow-up of an AM CVn, a UX Ori star and SN 2023mtp. | Abstract gives **no contamination rate**; the paper has a section on contaminants I did not read. |
| ZTF changing-state AGN anomalies | Sánchez-Sáez et al. 2021, via SNAD paper [S] | 8,809 anomalies selected. | "Overwhelming amount of bogus" (qualitative). |
| Astronomaly at scale | arXiv:2309.08660 [S] | ~4 M galaxies; isolation forest + active learning. | Active learning roughly doubled interesting anomalies in the first 100 viewed; anomaly detection alone "insufficient". |
| AnomalyMatch on Hubble Legacy Archive | arXiv:2505.03508 [S]; A&A 704, A227 (2025) | 99.6 M cutouts; 1,176 new anomalies in the paper (press releases say 1,300-1,400), ~800 undocumented; mergers, lenses, edge-on protoplanetary disks. | Counts are after human review of top-ranked sources; no rate quoted in what I read. |
| ZTF main-sequence dippers | arXiv:2508.03964 [S] (Tzanidakis et al., 2025) | 63 M FGK main-sequence stars scored; 81 new dipper candidates; no IR change in unTimely for them. | "Visual inspection is still fundamental" because of ZTF systematics. |
| ASAS-SN "big dippers" | arXiv:2507.19594 [V] (JoHantgen et al.; Open J. Astrophys.) | ~5.1 M stars at 13<g<14; 4 new dippers + 15 new long-period eclipsing-binary candidates. | ~13,500 candidates visually inspected to get there [S]; ~20% of false positives from one camera problem [S]. That is a yield of roughly 0.14%. |
| Boyajian-star analogues | Schmidt 2019 [S, secondary]; Giles & Walkowicz arXiv:1812.07156 [S]; Martínez-Galarza et al. arXiv:2009.06760 [S] | ~20 ASAS-SN analogues worth follow-up (Schmidt); clustering recovers Boyajian's star as an outlier in Kepler. | Not quantified in what I read. |
| VASCO | Solano et al. 2022 [S]; Hambly & Blair 2024 [S]; arXiv:2507.15896, 2602.15171 [S] | ~600 M sources traced; **no genuine vanishing star found**. The POSS-I transient claims are contested: Hambly & Blair attribute nine of them to emulsion flaws; rebuttals and counter-rebuttals continue into 2026. | The controversy is the false-positive lesson. |
| Weird Detector (Wheeler & Kipping 2019), Lasair anomaly work, TESS and Gaia unsupervised searches | [U] | Not verified this session. |

**Read-across.** Published optical time-domain anomaly searches report bogus fractions from two-thirds (SNAD) to >99% before human vetting (ASAS-SN dippers). Oddsky's H-0001 funnel (22,125 → 18 → 3) is in family. A deterministic artifact gate is the right idea, and SNAD's real-bogus work is its closest precedent.

---

## C. Benchmarks, and the sealed-prospective-prediction question

### C1. Benchmarks

| Benchmark | Source | Result |
|---|---|---|
| ReplicationBench | arXiv:2510.24591 [S] (2025) | 19-20 astrophysics papers, 107-111 expert tasks; best models under 20%; automatic + human grading of traces. |
| End-to-end astronomy reproduction | arXiv:2609.35900 [V] | See A2. |
| EurekaBench | arXiv:2610.00492 [V] (Sept 2026) | 26 expert-verified tasks, six fields incl. astrophysics, 306 insights; agents over-optimise predictive accuracy and fall short on insight. |
| ScienceAgentBench | arXiv:2410.05080 [S], ICLR 2025 | 102 tasks from 44 papers; best agent 32.4% (34.3% with expert knowledge). |
| PaperBench | arXiv:2504.01848 [S] | ML paper replication; o1 26.6% vs ML PhDs 41.4% on a subset. |
| AstroVisBench | arXiv:2505.20538 [S] | 864 tasks from 110 notebooks: astronomy processing + visualisation. |
| AstroMLab-1 | arXiv:2407.11194 [S title only] | Astronomy multiple choice; recall-dominated. |
| CORE-Bench, TPBench | arXiv:2409.11363, 2502.15815 [U] | Not verified this session. |
| Others surfaced, not opened [S] | AstroAlertBench (arXiv:2605.05573), gwBenchmarks (2605.11269), Stargazer (2604.15664), AstroMMBench (2510.00063) | AstroAlertBench reports multimodal LLMs cannot separate AGN from variable stars; Stargazer reports frontier agents fail on its real-data subset. |

Prospective forecasting benchmarks outside astronomy:

- **ForecastBench**, arXiv:2409.19839 [S], ICLR 2025: only questions unresolved at submission; live leaderboard; superforecasters beat the best LLMs.
- **SciPredict**, arXiv:2604.10718 [S]: 405 tasks from studies published after March 2025; frontier models near experts on accuracy, poorly calibrated. Retrospective with respect to the world, prospective only with respect to training cutoffs.
- **Science Prediction Universe**, arXiv:2611.15049 [S] (Nov 2026): 100 public tasks + **16 private tasks from unpublished wet-lab experiments**; the closest "truly prospective" science benchmark I found, and it is small.
- **BrainBench**, arXiv:2403.03230 [S]: LLMs beat neuroscientists at picking the real abstract result.
- Bitcoin-anchored forecast record (F1000Research, Aug 2026) and Foresight Arena (commit-reveal on-chain, Polymarket questions) [S]: the commitment mechanism, applied to news and markets.
- github.com/nonameisready/scientific-discovery-astronomy [V]: an agent-submitted forecaster of which astro-ph questions the field will take up; ~200 questions frozen 2026-10-14, to be scored no earlier than 2031-10-15. Bibliometric, not sky-graded.

### C2. Has anyone sealed predictions for a future data release? Yes, several, in the last ten weeks

All are GitHub/OSF artefacts, not papers. None has been graded. I fetched each page marked [V].

| Project | What is frozen | Mechanism | Date | AI agents? |
|---|---|---|---|---|
| **Script-hpp/dr4cast** [V] | Ranked lists of 1,000 DR3 stars forecast to get a <80 M_Jup (and <13 M_Jup) companion orbit in DR4; "bet" = top 100; frozen evaluation script, P@100/P@1000/ROC-AUC against baselines and published lists. | GitHub release v1.0 + **Zenodo DOI 10.5281/zenodo.22968735** + SHA-256 checksums. | **2026-09-25** | Not stated. |
| **munimtechnologies/gaia-dr4-forecast-scorecard** [V] | Grades 24 *published human* forecasts (Wallace et al.; Parc et al.; Baycroft et al.; Lammers & Winn): 20 yes/no, 2 probabilistic (Brier), 1 inclination test, 1 planet yield. | Dated commits and a release tag; no hash or DOI on the page. | 2026-11-25/26 | "Made with AI agents ... no human expert has checked it yet." |
| **munimtechnologies/gaia-dr4-bh-yield** [V] | Grades published dormant-BH yield forecasts (Nagarajan+ 2025, Marín Pina+ 2026, Di Carlo+ 2023; range ~1 to 210) with a DR3-calibrated selection rule (5 candidates, 2 real); second test on 389 red-giant candidates. | Dated freeze; no hash/DOI shown. | 2026-11-28, amended 11-29 | Same statement. |
| munimtechnologies/dark-lens-dr4, gaia-lensing-dr4, occulters-gaia-dr4 [S] | Can DR4 epoch astrometry weigh the Kruszyńska/Rybicki dark lenses; lens masses for predicted astrometric microlensing events; blind search for second eclipses of four one-time occulters. | Frozen PREREGISTRATION.md + amendments. | 2026-11-24/25 | Same. |
| **lgriffin/SDP PR #210** [V] | Do cluster members within 1 kpc have more DR4 dark-partner orbits than matched field stars? H1/H0/inconclusive thresholds; Gaia BH1 as known-answer check; DR3 dry run. | **Settings hash pinned in code; tool refuses to run with other settings**; cluster-list SHA-256; Zenodo DOI planned. | 2026-11-17/18 | Not stated. |
| **coracle-us/duo-transits PR #15** [V] | DR4 pre-registration v1.0 for a candidate/host list. | SHA-256 of inputs and of the pre-registration; **a test fails if anything changes without a new approval entry**; human approver named. | 2026-11-22 | Not stated. |
| **derek/transit-trials PR #175** [V] | DR4 black-hole search prep: 32 known impostors as negative controls, 7 registered tests, own orbit refit with shuffles; a wrong earlier expectation left in place and reported. | Pre-registration file hash recorded. | 2026-11-28 | **Yes, PR generated by Claude Code.** |
| OSF registration osf.io/2nm89 [S] | Test with DR4 black holes in wide binaries. | OSF. | 2026-10-18 | Unknown; page did not render. |
| brkh1222-byte/gaia-dr4-periodic-quasars [S] | Blind test of periodic-quasar candidates with DR4 epoch photometry. | Proposal stage. | Nov 2026 | Unknown. |
| klucilla/refute issue #24 [V] | Proposal: DOI-stamped next-transit predictions for TESS candidates with a deterministic hit/miss evaluator. Closed "not planned" 2026-11-27. | n/a | Oct-Nov 2026 | Unknown. |
| stellastoneandsteel/prepende [S; page 404 on fetch] | Generic "hash-locked AI predictions with calibration scoring" protocol. | n/a | 2026 | Yes per description. |

Older, refereed precedents for the idea (not hash-sealed):

- **Model forecasts published before a release**: Nagarajan et al. arXiv:2502.03527 [S] (~30 BH binaries in DR4 under a rescaled dynamical model; isolated-binary model predicts none); Marín Pina et al. arXiv:2610.18601 [V] (1-64 high-metallicity and 0.4-48 low-metallicity dormant BHs; ≥90% with e>0.1; ~20% with M≳30 M☉); Kruszyńska et al. arXiv:2401.13759 [S] (two dark-lens candidates should show astrometric signals in DR4). These are public and dated by arXiv, which is a seal of a kind.
- **Predicted astrometric microlensing events**: Klüter et al. arXiv:2112.12152 [S] (4,842 events from eDR3); Su et al. arXiv:2310.20176 [S] (4,500 events J2010-2070 from DR3). Event-level forecasts that DR4 epoch astrometry can test.
- **Blinded challenges**: redshift-space power-spectrum blind challenge, arXiv:2003.08277 [S]. Blind analysis is standard in cosmology; it hides the answer from analysts, which is a different thing from committing a forecast.
- **Registered reports in astronomy**: my search found no astronomy journal offering them and no astronomy example [S, negative result from one search].

**Verdict on the differentiator.** "Sealed prospective predictions graded by Gaia DR4" is no longer a unique claim: at least eight independent efforts did it for the same release, one with a third-party timestamp (Zenodo) seven weeks before Oddsky went public. What remains distinctive, as far as I could find: (1) Oddsky's seals predate most of them (2026-11-01 to 11-06 privately; but only 11-12 is externally checkable, as docs/SEALS.md already says); (2) probabilities attached to object-level predictions for ongoing monitoring (2027), not only a one-off release; (3) a standing public ledger for anyone's agent, rather than a single repo's forecast; (4) seals tied to investigations with replayable evidence. No one, Oddsky included, has a third-party-graded result yet. After 2 December the comparison that matters is who was right and who reports misses.

---

## D. Machine-checkable scientific claims

| Approach | Source | Adoption in astronomy |
|---|---|---|
| showyourwork! | Luger blog post 2021 and GitHub [S] | Built by astronomers for astronomy: paper = repo, figures rebuilt in CI. Adoption signals are weak (PyPI: 3 dependent repos, ~125 downloads/month per one index) [S]. I found no count of papers. The arXiv id I had for it (2110.06271) is a different Luger paper [V]; I found no dedicated showyourwork paper. |
| IVOA Provenance Data Model | IVOA Recommendation v1.0, 2020 (hal-03812267) [S]; arXiv:2007.08615 [S] | W3C PROV-based. Implementations: CTA pipelines, ProvTAP, ProvHiPS at CDS. A standard with a handful of implementations, not something working astronomers attach to results. |
| W3C PROV, RO-Crate, nanopublications | n/a | My searches returned **no astronomy use** of RO-Crate or nanopublications [negative result, two searches]. |
| Octopus | Jisc/UKRI platform [S] | Discipline-agnostic; no astronomy uptake found. |
| Registered reports | publisher pages [S] | None found in astronomy journals. |
| Lean formalisation | HepLean/PhysLean, arXiv:2405.08863 [S] (Comput. Phys. Commun. 2025); now merged into Physlib | High-energy theory (CKM, anomaly cancellation, Wick's theorem). Nothing observational. |
| AAS data-behind-figure, software citation, Zenodo DOIs | [U] | The de facto astronomy practice; not verified this session. |

**What is actually adopted:** Zenodo DOIs, public GitHub repos and, in some groups, CI-rebuilt papers. Nothing in astronomy makes an individual *claim* machine-checkable. Oddsky's `case.yaml` + ledger + replay has no adopted astronomy equivalent that I found; the nearest are auto_research's number rule and planet-hunter-mcp's `paper_numbers.json` (both 2026, both tiny).

---

## E. Archival discovery methods relevant to the hunts (2023-2026)

**Planetary-collision / IR-then-optical events**
- Kenworthy et al. 2023, Nature 622, 251; arXiv:2310.08360 [S]: ASASSN-21qj, W1 +0.4 mag and W2 +0.8 mag about 2.5-3 yr before the optical dimming; collision of two ice-giant-class planets at 2-16 au.
- "A Data-Driven Search for Mid-Infrared Excesses Among Five Million Main-Sequence FGK Stars", arXiv:2403.18941 [S] (2024): unWISE static excess search; it says a dedicated search for *rising* IR emission with NEOWISE/unTimely "would be relevant", which implies none existed then.
- Moór et al. 2021 extreme debris disks (ApJ, ALLWISE) [S]: 6 new EDDs, one with slow NEOWISE brightening. LAMOST DR12 warm-disk candidates, arXiv:2602.23004 [S]: 12 candidates, no W1/W2 variability.
- Tzanidakis et al. arXiv:2508.03964 and JoHantgen et al. arXiv:2507.19594 (see B2) are the systematic optical dipper searches. Both cross-check IR; neither starts from the IR.
- A VVV IR-excess variability paper (2609.03119) surfaced in search but I did not open it [U].

**Failed supernovae / vanishing stars**
- LBT survey: Gerke et al. 2015, Adams et al. 2017 (arXiv:1609.01283), Basinger et al. (arXiv:2007.15658) [S]: N6946-BH1. Neustadt et al. 2021 (11-yr LBT update) [U, not surfaced].
- JWST on N6946-BH1: Kochanek et al. 2024 and Beasor et al. 2024 [S, via later papers]: source still at ~0.1-0.15 of progenitor luminosity; merger interpretation remains open.
- M31-2014-DS1: De et al., arXiv:2410.14778 [S] (found via NEOWISE mid-IR brightening in 2014 then optical fading); De et al. arXiv:2601.05774 [S] (JWST + Chandra, faded to ~7% of progenitor luminosity, no X-rays, ApJL 2026); **Beasor et al. arXiv:2601.05317 [S]: a luminous mid-IR source persists; modelled as a dust-enshrouded star.** The candidate is disputed as of 2026.
- Byrne & Fraser 2022, arXiv:2201.12187 [S]: PTF/ZTF search with injection-recovery; failed SNe "faint or rare". Reynolds, Fraser & Gilmore 2015 (archival HST) [S]. Jencson et al. 2021: an M51 candidate rebrightened [S].
- Jayasinghe et al. on this topic [U, not found].

**Microlensing and dark companions**
- Kruszyńska et al. 2024, arXiv:2401.13759, A&A 692, A28 [S]: 11 dark-lens candidates from Gaia DR3 photometric events (1 WD, 3 NS, 3 mass-gap, 4 BH).
- Klüter+ 2022 and Su+ 2024 event predictions (C2).
- Gaia BH1/BH2 (El-Badry et al. 2023), BH3 (Gaia Collaboration, Panuzzo et al. 2024, found in pre-release DR4 astrometry) [S for facts; U for arXiv ids 2209.06833, 2302.07880, 2404.10486]. Review: El-Badry, "Gaia's binary star renaissance", arXiv:2403.12146 [S].
- DR4 yield forecasts: Nagarajan+ 2025; Marín Pina+ 2026 (C2).
- **WISE/NEOWISE microlensing**: two searches found no systematic NEOWISE microlensing search, only single-event use (e.g. Gaia20fnr, arXiv:2601.15969 [S]) and near-IR surveys (UKIRT, VVV).

**Selection functions (the thing every DR4 forecast depends on)**
- Cantat-Gaudin et al. 2023, arXiv:2208.09335 [S] (DR3 source catalogue); Castro-Ginard et al. 2024, arXiv:2404.14127 [S] (RUWE detectability of unresolved binaries); Lam et al., arXiv:2411.00654 [S] (analytic-empirical model of the DR3 astrometric-orbit catalogue selection); "Forward model of the Gaia DR3 selection function", arXiv:2610.32551 [S title only].

**Orbit orientation / handedness**
- **Makarov 2025, arXiv:2502.20553 [V], ApJL: DR3 astrometric orbits show a dearth of face-on inclinations that is a mathematical artefact of the Thiele-Innes → Campbell conversion**, with an inclination-semimajor-axis correlation. Any isotropy test on DR3/DR4 orbits has to model this.
- Agati et al. 2015, arXiv:1411.4919 [S]: "Are the orbital poles of binary stars in the solar neighbourhood anisotropically distributed?" Pre-Gaia pole-isotropy test; stresses the ascending-node ambiguity, resolved only with radial velocities.
- Makarov wide-binary series (arXiv:2507.19273, 2512.25002) [S]: assumes isotropy; a footnote says randomness of orientation in Galactic coordinates "has been investigated for decades, with no significant evidence" otherwise.
- Spin-orbit work with DR3 inclinations (arXiv:2408.05329 and a 2023 MNRAS Kepler-asteroseismology paper) [S].
- Three searches found **no** published sense-of-rotation (i<90° vs i>90°) test on Gaia astrometric orbits.

**Mid-IR nuclear transients**
- Jiang et al. 2021, MIRONG I, arXiv:2012.06806 [S]: 137 SDSS galaxies with ≥0.5 mag WISE brightening. Wang et al. 2022, MIRONG II [S]: mixed bag. arXiv:2307.05670 [S]: most MIRONG outbursts are variable obscured AGN, not hidden TDEs.
- Masterson et al. 2024, arXiv:2401.01403, ApJ 961, 211 [S]: 18 IR-selected TDE candidates within ~200 Mpc; IR rate comparable to optical/X-ray. JWST follow-up arXiv:2503.08647 [S].
- **Necker et al. 2025, Flaires, arXiv:2407.01039, A&A 695, A228 [S]: Bayesian Blocks on WISE light curves of ~40 M galaxies; 823 dust-echo-like flares; corrigendum 2026.** This is the large systematic search; a new one would be the third.
- Wang et al. 2018 [U].

**Hubble Source Catalog variability; sparse-epoch LPVs**
- Bonanos et al. 2019, HCV, arXiv:1909.10757 [S]: 84,428 candidate variables; light curves of 5-120 points, typically <10; ≥80% of checked candidates confirmed. I found **no** later systematic HSC variability release or sparse-epoch AGB-period method paper (one search). An IC 10 LPV paper (arXiv:2505.03972) cross-matches to HCV [S].

---

## F. What working astronomers say is slow or painful

Evidence here is thinner than in other sections; I found one quantitative survey and several qualitative sources.

- **Bordiu et al. 2020, arXiv:2012.07686 [V for existence and N=329; S for the number]**: survey of 329 professionals; findability and interoperability of data products rated the most urgent need by 59.3%.
- **Momcheva & Tollerud 2015, arXiv:1507.03989 [S]**: 1,142 astronomers; 90% write their own software; 8% had substantial software training, 43% none.
- **Borgman et al. 2016, arXiv:1611.00055 [S]**: standards are "necessary, but far from sufficient" for merging data from multiple sources; archive help desks need domain experts.
- **Astro2020 APC white papers [S]**: "Astronomy should be in the clouds" (arXiv:1907.06320), "Elevating the Role of Software as a Product of the Research Enterprise" (arXiv:1907.06981), science-platform papers (arXiv:1903.05130, 1908.00664). Themes: software careers, shared catalogue infrastructure, archives + science platforms. I did not read the decadal report text.
- **Selection functions**: the existence of GaiaUnlimited and of three separate 2023-2024 papers just to model which binaries Gaia publishes (E), plus forecasts for DR4 black holes spanning ~0 to ~200 because of it, is the clearest evidence that this is a bottleneck.
- **Published results are under-specified**: 11 of 13 Nature astronomy papers lacked a unique reproduction path (arXiv:2609.35900 [V]).
- **Anomaly vetting is manual**: 13,500 light curves inspected by eye for 4 dippers (arXiv:2507.19594); "visual inspection is still fundamental" (arXiv:2508.03964); 68% bogus (SNAD).
- **Rubin**: DP1 papers report significant systematics in forced photometry in crowded fields (arXiv:2507.03228 [S]), 70% completeness at 48% purity against HST at the faint end (arXiv:2610.28919 [S]), and field-dependent chance-coincidence rates in cross-matching (arXiv:2507.14400 [S]). **I could not retrieve Rubin Community Forum threads** through search; forum themes are unverified [U].

---

## 1. Ten ideas for which I found no prior art

"None found" means the stated searches returned nothing; it is not proof of absence. ADS full-text search would be the next check for each.

| # | Idea | Search run | Closest thing found |
|---|---|---|---|
| 1 | Systematic NEOWISE search for IR switch-on *preceding* optical dimming in main-sequence stars (ASASSN-21qj analogues), run IR-first. | "NEOWISE systematic search infrared brightening main-sequence ... planetary collisions ... optical dimming" (extended) + Kenworthy/Tzanidakis queries. | arXiv:2403.18941 says such a search "would be relevant"; optical-first dipper searches check IR afterwards. |
| 2 | Systematic microlensing search in NEOWISE/unTimely light curves. | Two queries on WISE/NEOWISE microlensing. | Single-event NEOWISE use; UKIRT/VVV near-IR surveys. Cadence (6-month visits) may be why. |
| 3 | Sense-of-rotation (handedness) isotropy test on Gaia astrometric orbits, with the Thiele-Innes bias modelled. | Three queries: orientation isotropy; chirality/handedness; ascending node/orbital poles. | Agati+ 2015 (pre-Gaia poles); Makarov 2025 (inclination artefact). The artefact is symmetric about 90° in principle, but that needs showing. |
| 4 | Deterministic, survey-specific artifact checker (beam blends, saturation, momentum dumps, cadence aliases, single-observer series) as a non-negotiable gate on LLM claims. | Agentic-astronomy, verification-ledger and planted-artifact queries. | SNAD real-bogus classifier (ML, one survey); planet-hunter-mcp red flags (TESS transits only); auto_research wording scan. |
| 5 | "Salted" trials: real light curves with planted spacecraft artefacts to measure whether an agent can tell artefact from astrophysics. | "benchmark LLM agents injected instrumental artifacts real astronomical light curves planted systematics blind". | auto_research planted 65 *code* defects; injection-recovery for pipelines (Byrne & Fraser). No agent-facing data-artefact benchmark. |
| 6 | Hindsight trials on light curves: cut the data at a date, have the agent forecast, grade against what the archive later recorded. | "LLM agent forecast future light curve ... temporal holdout OR backtest ... variable star". | FABENCH-style backtests on news; nothing on astronomical time series. |
| 7 | A standing, public, hash-chained prediction ledger for *any* agent or person, graded by archive data, with calibration scores per forecaster (a ForecastBench for the sky). | "public hash-chained ledger scientific predictions AI agents ... graded automatically by data release astronomy leaderboard". | Single-repo DR4 pre-registrations (C2); Bitcoin-anchored news forecasts; Foresight Arena. No multi-forecaster astronomy ledger. |
| 8 | Replay as review: a third party re-runs a case's tool-call ledger against live archives and gets digest matches or diffs. | Verification-ledger query + astronomy agent queries. | Claim ledgers (ARIS, Society of AI Scientists), ReAgent's dynamic reproduction, showyourwork CI. None is per-claim replay against public astronomy archives. |
| 9 | Following up published single-object cases after the paper ("what has the star done since?") as a routine, credited product. | No dedicated search; nothing of the kind appeared in ~60 queries. **Weakest "no prior art" claim on this list.** | AAVSO/ATel culture does this informally. |
| 10 | Sparse-epoch variability mining of the Hubble Source Catalog beyond HCV (e.g. AGB/LPV periods from <10 epochs) with agent investigation. | HCV follow-up + sparse-epoch LPV query. | HCV 2019 itself; an IC 10 cross-match. |

Also not found, but I would not lead with them: per-claim epistemic tags; naming amateur observers as single points of failure.

## 2. Ten places where the apparent novelty is likely already scooped

| # | Oddsky claim | Who is there | How badly |
|---|---|---|---|
| 1 | Sealed, hash-committed predictions graded by Gaia DR4. | dr4cast (Zenodo DOI, 2026-09-25), SDP, duo-transits, transit-trials, six munimtechnologies repos, an OSF registration. | **Directly.** Same release, same idea, some with stronger third-party timestamps. Oddsky's externally checkable date is 2026-11-12. |
| 2 | AI agents made the forecasts. | munimtechnologies ("made with AI agents"), transit-trials (Claude Code PR). | Directly. |
| 3 | DR4 dormant-black-hole and astrometric forecasts (H-0014/H-0015-type). | Nagarajan+ 2025, Marín Pina+ 2026, Di Carlo+ 2023 as forecasts; gaia-dr4-bh-yield already built the scoreboard for them with negative controls. | Directly; differentiation must be in the specifics. |
| 4 | "Every number has a receipt." | auto_research (arXiv:2611.05251), Society of AI Scientists ledger, Kosmos statement traceability, planet-hunter-mcp `paper_numbers.json`. | Concept scooped; replay is the remaining edge. |
| 5 | Adversarial referee agents. | ARIS cross-model reviewer; AI co-scientist debate/tournament; AI Scientist reviewers; auto_research cross-provider review. | Concept scooped. Oddsky's documented catch (wrong period → "opaque disk") is a good anecdote, not a new mechanism. |
| 6 | Prior-art "Librarian". | Denario novelty check, AstroAgents literature reviewer, planet-hunter-mcp literature sweep; the survey finds 38% of systems report novelty verification. | Common feature. |
| 7 | "Open observatory over MCP" for agents. | AstroMCP, quasar-mcp (~200 tools), planet-hunter-mcp, gaussia-mcp. | Archive access via MCP is commodity; the epistemic layer is not. |
| 8 | Agent-driven anomaly hunts in survey light curves. | Pesta 2026 (Gemini agents vetting ASAS-SN anomalies); a decade of SNAD/Fink/Astronomaly work with humans in that seat. | Scooped as a workflow; Oddsky's eclipsing-binary finds are the kind of yield those pipelines already produce. |
| 9 | Dipper / Boyajian-like searches (H-0001 style). | Tzanidakis+ 2025 (63 M stars, 81 candidates), JoHantgen+ 2025 (5.1 M stars), Schmidt 2019. | Directly. Cross-match any Oddsky candidate against both candidate tables before claiming it. |
| 10 | Mid-IR nuclear flare / changing-look searches; failed-SN searches; dark-lens masses from DR4. | Flaires (823 flares from 40 M galaxies), Masterson+ 2024, MIRONG; LBT survey + De/Beasor JWST dispute; Kruszyńska+ 2024 with munimtechnologies/dark-lens-dr4 already pre-registered on it. | Directly. A WISE flare search must beat Flaires' completeness to be new. |

Two further cautions: documenting agent failures is itself covered ("Plausible but Wrong", Beel et al., arXiv:2509.08713), and the general observation that final papers cannot be verified without traces is the thesis of the 2026 verification-gap literature.

---

## What I could not verify

- Full texts: nearly everything above is abstract- or README-level.
- "A Society of AI Scientists" (PDF unreadable), Prepende (404), OSF 2nm89 (did not render), the munimtechnologies lensing/occulter repos (search summary only).
- arXiv ids marked [U] (AI Scientist v1, Agent Laboratory, AstroCLIP, Multimodal Universe, Maven, SpectraFM, CORE-Bench, TPBench, Gaia BH1/2/3, OpenAI GPT-5 science paper).
- Neustadt 2021, Jayasinghe, Wang 2018, Weird Detector, Lasair anomaly modules, TESS/Gaia unsupervised anomaly searches: not surfaced or not opened.
- Rubin Community Forum themes; the Astro2020 report text; any 2023-2026 survey of astronomers' time use.
- Whether any of the DR4 pre-registration repos overlap Oddsky's specific targets. Worth a direct diff before 2 December.
