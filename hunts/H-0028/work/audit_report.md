# H-0028 audit report (second critic)

Audited 2026-12-04 at commit `243b917` (branch `AlanShortz/autonomous-end-to-end-product-implementation`).
Read-only. Nothing under `~/oddsky-runs/h0028/sealed` was opened or listed. `.context/h0028/sealed` was not opened either (only its directory timestamp was read).
All counts below were recomputed from `~/oddsky-runs/h0028/sky/{blocks,nulls,trials,sample_stars,reports}`, `~/oddsky-runs/h0028/vet/` and `hunts/H-0028/work/`.

Paths: `gd` = `src/oddsky/sky/gaia_dark.py`, `job` = `infra/gcp/gaia_dark_job.py`, `PR` = `hunts/H-0028/PREREGISTRATION.md`, scripts are under `hunts/H-0028/scripts/`.

Limits of this audit:
- Only 36 of 1,788 `lightcurves/` regions are on this Mac, so per-transit rechecks cover 10 of the 182 real grade G events. The other figures for finding 2 are upper bounds from `blocks/`.
- A6's table (264 / 16 at 21% of the run) was not reproduced: the list of the 383 regions is not stored.
- Whether A7 and A8 were pushed before the key was opened cannot be shown from local files.
- `tests/test_gaia_dark.py` was skimmed (test names only), not audited.

## Findings

| id | severity | what | where | effect on results | proposed fix |
|---|---|---|---|---|---|
| 1 | FATAL (for grade G, not for the confirmed catalogue) | Grade G fails the registered F3 once plants are removed: 182 real against 88 expected by chance (48%). A6 (264 vs 16) and A8 (1,121 vs 90, "8%, F3 does not happen") were computed with planted stars in the numerator: 939 of the 1,121 blind grade G events are plants, while plants add only 2 of the 90 null rows. | `09_select.py:51-59`; `work/sky_counts.json` (`tier M, dark: ratio 0.484, f3_failed true`); `vet/sky_blind_counts.json`; PR A6 l.464-469, A8 l.497-498 | By A6's own clause "nothing is significant in Gaia alone". The 142 untested and 7 refuted real grade G events have no standing. A8's F3 sentence is wrong as written. The 36 catalogue events are unaffected (all confirmed outside Gaia). | Write the missing amendment (14_rate.py cites an "A9" that is not in PR). State that A6/A8 counts were plant-inflated. Drop grade G as a class; treat all as weak. |
| 2 | SERIOUS | `n_event_visits` counts absences on stars that fail the 8% loss rule. Section 3: absences "count only for a star whose expected scans outside its blocks are at most 8% absent". The code adds bracket absences to the visit count regardless of `loss_ok`. | `gd:251,269` (`ta` used without `loss_ok`); `gd:378` uses it for the 4-visit rule | Up to 83 of 182 real grade G events (exact: 3 of the 10 I could recheck from light curves) and up to 82 of the 90 null dark rows reach 4 event visits only through such absences (median loss of those stars 47%). It inflates both sides of F3. Corroboration: of the up-to-83 set, 1 is confirmed and 3 refuted outside; of the other 99, 17 confirmed and 4 refuted. With the rule as written the F3 ratio could be as low as about 8/99; finding 1's verdict may flip. Same bias in the "significant" efficiency. | Recompute `n_event_visits` with absences only where `loss_ok`; redo the F3 table and the significant efficiency (needs the light curves, or a re-run). Declare it as a code fix. |
| 3 | SERIOUS | F2 is evaluated on a quantity the text does not name, and that comparison is unfair by construction. Text (PR l.148, l.264): recovered = "a candidate not failed by K1 to K4", binomial p < 0.01. Code sets `f2_failed` from `grade_g`. | `12_unseal_sky.py:96`; `work/sky_plants_summary.json` (`f2_failed: true`) | On the registered quantity F2 does not happen (3,614 vs 3,694.7, p = 0.026, close to the line). The grade G ratio of 0.84 is a binning artifact (my check, question 5): it is not evidence of a bookkeeping fault. But the output file says F2 failed and no amendment adjudicates it. | Amend: F2 is on K1-K4 candidates. Replace the grade G comparison with narrow windows around grid points, or inject at plant-drawn continuous parameters. |
| 4 | SERIOUS | The rate is not the registered rate and cites an amendment that does not exist. Section 8: closed dark events with duration bounds 14-800 d, ε per cell after K1-K4, all searched stars. Code: ZTF-confirmed only, first deep after MJD 58194, dec > -31, tier M/X, new magnitude bins, durations 50-800, duration bounds not applied. `c` is the chance that ZTF *refutes a plant*, used as the chance that ZTF *confirms a real dark event*. | `14_rate.py:5-26, 47-53, 72-73, 90, 101`; `work/rate.json` | n = 2 (both catalogued CVs). `c` (about 0.5) is not the confirmation probability: a truly dark faint star gives no detections in the SNAD mirror and is confirmed only through the "missing night" proxy. Direction unknown, probably rate too low for faint stars. NaN cells are silently dropped from the exposure sum (l.121). | Write the amendment before any rate is quoted. Measure the confirm probability by injecting dark stretches into real ZTF light curves, or present the rate as an order of magnitude only. |
| 5 | SERIOUS | Two confirmation paths that are in no amendment. (a) ZTF "missing nights" stand in for upper limits. (b) ATLAS "bracket_seen" (H-0025 A3) counts as confirmed. | `08_ztf.py:14-17, 75-92`; `08b_atlas.py:71-82`; `11_outside.py:68-69` | (a) 11 of the 29 ZTF-confirmed catalogue events have fewer than 3 faint detections (10 have none), including one of the two "unexplained" (1870766846523805952: tier H, zero ZTF points, 3 missing nights). On plants the proxy gave 0 false confirmations in 341 with coverage, which supports it but is not the registered control (F4). (b) The bracket test confirmed one planted event (4043022182270062336, verdict "untested", bracket run 5). A8's "37 confirmed" is 36 real + this plant. `15_publish.py:63-64` says ZTF and ATLAS "confirmed none"; true for raw verdicts, false for the rule that counts confirmations. No catalogue event rests on the bracket test alone. | Declare both in an amendment with the plant-based false-positive rates (0/341 and 1/47). Either drop the bracket path or correct the publish sentence. Mark the 11 events as "confirmed by non-detection". |
| 6 | SERIOUS | Registered tests and steps not run or not reported for the whole sky: F4 (control stars through the same script), F5 (named controls), F6 (more than 20,000 candidates), K7, `oddsky skeptic`, critic log `work/kills.jsonl` (absent). F7 happened on the whole sky and is recorded only in a JSON. | PR sections 4, 7, 10; `work/sky_counts.json`; `work/sky_efficiency_summary.json` (`f7_failed: true`, 2.77% at G 19-20) | F6: 37,232 real candidates pass K1-K4 (30,492 of them M or X); K5-K8 were not run on them, so F6 very probably happened and is unrecorded. Grade "A" is given to all 36 events although K7 was never evaluated ("untestable is never a pass", PR l.109-110) and 3 have K6 flags. | Record F6 and F7. Run F4 on control stars or declare the plants as its replacement. Label grades "A (K7 untested)". |
| 7 | SERIOUS | The efficiency table's column `found_after_checks` is the grade-"significant" efficiency (isolated, 4 visits, shuffle), not "after K1 to K4". The weak efficiency A3 promises ("given for both grades") is computed and never tabulated. `dark` includes tier H. | `05_efficiency.py:61-66, 41-42`; docstring l.5-6 is stale ("shuffle_p of zero") | Reference event at G 15-17: 0.50 found, 0.49 after K1-K4, 0.046 significant. `15_publish.py:57-59` quotes the 0.046 figure for a catalogue whose entry condition is weak + confirmed, in a garbled sentence ("lasting 200 days ... at 100 days"): wrong by a factor of 10 for what it describes. | Add a `found_weak` column with intervals; rename the column; fix the publish sentence. |
| 8 | MINOR | Null test coverage. (a) Null rows get no K checks, real ones do. (b) No null for tier X on stars with one deep transit: 61 of 86 real significant X events have no null counterpart. (c) Sample nulls restricted to G ≤ 19.5, not in the text. (d) X merged into M although A4 says "per tier". | `gd:762-769`; `job:251-253, 287`; `09_select.py:55-56` | (a) conservative. (b) biases X towards passing; grade G has one X event, with 2+ deep transits, so no effect there. (c),(d) no effect on grade G. | State each. |
| 9 | MINOR | Shuffles and nulls drop rows that have no G time, so their scans become absences in the shuffled star but not in the real one. Declared in A1 as "ignores rows with no time", but the asymmetry is not. | `gd:709-710, 726, 744-745, 761` | Extra absences in nulls: raises `shuffle_p` and the null count. Conservative, but it interacts with finding 2 (82 of 90 null dark rows lean on absences). Not quantifiable without light curves. | Carry `row_time` through the shuffle. |
| 10 | MINOR | Tier H: stars reach the hole search only through a prefilter that also needs 12 searched stars in the level-9 cell (not in A3). Injections bypass the prefilter. Sample-only H candidates are flagged but never written to `blocks/`. | `gd:534-559` (l.546); `job:236-238, 285-297, 319` | Measured on real data: 75 of 76 sample-star H candidates pass the prefilter, so the H efficiency is high by about 1%. One real H candidate is unlisted. | State; write sample H candidates to blocks. |
| 11 | MINOR | Hole checks recompute absences from `g_obs_time`, the search uses `row_time`. | `job:222` vs `job:243` | K4h and K10 are evaluated on a superset of the absent scans. Same for injections; small. | Pass `row_t`. |
| 12 | MINOR | `n_event_visits` re-clusters times with the 1-day rule instead of using the star's visit ids. | `gd:269, 334` | Can only raise the count. 0 of 10 rechecked events affected. | Use visit ids. |
| 13 | MINOR | Small departures in section 3 rules: `quiet_of_all` leaves bridged quiet transits out of the numerator; rule 2 counts quiet transits outside all blocks, not outside this block; tier H's 85% denominator keeps transits of M/X blocks; a lone quiet transit bridges only two runs that both hold a deep transit. | `gd:203-220, 315` | All conservative, negligible. | None needed; note them. |
| 14 | MINOR | K checks: K3 is "untestable" under 5 BP/RP points (unregistered); K3's 3.5-arcsec neighbour exception is not implemented (fail = dropped); K2 subtracts the candidate's own transit from bins of injected events that never contained it. | `gd:592, 583`; `job:231-234` | Conservative for candidates; K2 marginally lenient for injections. | Note. |
| 15 | MINOR | Comparison stars are truncated at file-chunk, region and HEALPix face borders. | `gd:431`; `job:125-137` | Fewer scans or no absences for border stars; "the star sits in the middle" fails there. | Note. |
| 16 | MINOR | Outside-survey rules differ from section 7. ZTF nights split at MJD .5 (inside the Palomar night). ATLAS "normal" is 0.3 mag only (no 3-scatter term); ATLAS "faint" uses each point's error, not baseline scatter. Unknown blend is treated as zero: 359 of 515 ZTF refutations have no neighbour data. Open events take their baseline from 30 d after the window. Extra states `conflict`, `too_faint`, `no_coverage`; baseline needs 10 points. | `08_ztf.py:63-64, 68, 81-85, 93`; `08b_atlas.py:58-69`; `11_outside.py:70-75` | Night split makes "2 nights"/"3 nights" easier. Zero blend over-refutes weak events (they stay out of the catalogue either way). ATLAS normal rule under-refutes noisy stars. | Declare; require known neighbours for a refutation. |
| 17 | MINOR | Catalogue classes decided with the confirmed list in hand and not in section 8: the class "blue and faint, like a cataclysmic variable (not catalogued)", the dwarf override, the uncertain-type rule, the precedence order, the parallax guard. The one star in the new class (5392305812066120960) *is* catalogued (VSX `NL/VY:`, SIMBAD `HS?`), so "not catalogued" is false for it, and `14_rate.py:123` would count it as "unexplained or uncatalogued". | `13_catalogue.py:48-78` | One mislabel. Order decides 2016307791941936896 (Gaia YSO beats SIMBAD Mi*, VSX L). Latent: Gaia class `AGN` bypasses the parallax guard; SIMBAD `SB*`/`El*` become "eclipsing binary"; `^SN` matches `SNR`; compound uncertain VSX types (`UG:|EA`) are not caught. None of the latent cases occurs in the 36. | Declare the rules; rename the class "catalogued as uncertain"; guard the latent cases. |
| 18 | MINOR | Efficiency reporting short of section 6: bootstrap intervals only for one column; no level-3 sky map (regions instead); marginal cuts, not the 4-way cell the rate needs; K5/K8 loss share not reported; `worst_mag_cell` includes cells under 200 trials; 2 draws per star. | `05_efficiency.py:38-54, 72-74, 96` | Presentation; no number wrong. | Note. |
| 19 | MINOR | F2 scoring asymmetries, both favouring the plants: a plant matches on bracket overlap of any block; a trial needs bracket and block overlap of the single "best" block. The sealed-record check tests `t_mid` of 2,000 plants only. The p-value ignores the uncertainty of the cell efficiencies. | `12_unseal_sky.py:57-60, 67, 70, 89-90`; `gd:382-386` | Small; plants still come out at 0.978. | Use `gd.best` for both. |
| 20 | MINOR | Write-up drift. A8 says twelve grade G events have no `gaia_source` row: I count 16, plus 115 dark weak events it does not mention. A6 says 264 grade G in the first batch, A7 says 260. `README.md` is still the gate-(b) text: no whole-sky result, amendments listed to A2. README table cell "all searched stars, 3%, 400 d" is 0.13; the CSV gives 0.1246. | PR l.502-503, l.459, l.477; `README.md:3-7, 65, 114` | None on results. | Correct. |
| 21 | MINOR | Blindness rests on conduct, not access control: the sealed directories are ordinary local paths; ordering evidence is local commit times; A7 and A8 are on the feature branch, not `main`. After A7 the investigator could recognise plants by eye (declared). | see question 2 | No leak found. Verdicts were scripted and their hash reproduces. | Push sealing commits to `main` (or tag them) before opening a key. |

## Notes per question

### 1. Thresholds against code

Match exactly (text / code):
- Valid, visit 1.0 d, bright level, scatter 0.7 B and floor 0.01, quiet 0.75-1.33 or 4σ, down 0.50, deep 0.25: `gd:114-148, 156`.
- Searched 20 / 10 / 12: `gd:165`.
- Tier M 2 deep, 2 visits, 7.0 d; tier X 1 deep, 2 down, 4 in 3 visits over 14 d, loss ≤ 8%: `gd:254-256`.
- Rule 2 (10 quiet in 5 visits, 3 before or after), 85% / 60%, max 3 blocks, closed 3+3, variable baseline 0.15, tier S: `gd:257-262, 275`.
- Dark 0.10, depth floor of A3 (second faintest for 2-3, median of fainter half otherwise): `gd:250, 276`.
- Absences: 7 cells, 3 mag brighter, 0.5 fainter, G 19.5, 30 nearest, min 12, scan gap 0.02, 90%, row tolerance 0.005: `gd:55-63, 183-185, 436-442, 465-468`.
- K1 0.8 in half; K2 200 / 20× / 0.5% / half; K3 0.7; K4 half the lost flux and 5 scatters in half; K4h and K10 (0.5 / 0.2): `gd:482, 580-585, 599, 494-500, 513-532`.
- Tier H 6 absences, 3 visits, 14 d, G ≤ 19.5, closed, 8%, limit at G 20.6: `gd:286-341`.
- Shuffle 100, limit ≤ 0.02, 4 event visits, isolation: `gd:75-77, 378-379`.
- Plant 1 in 50,000 (33,118 of 1,646,115,190 = 1 in 49,705), durations 10-1,000, residual 0.001-0.20, 10% edges: `gd:614-627`. Sample 1 in 400: `gd:610-611`.
- Injection grid, midpoint range, survival p(G′)/p(G): `gd:675-686, 668-669`.
- Detection curve 0.25 mag, 1,000 scans, zero beyond: `03_detection_curve.py:21-32`, `gd:696`.
- ZTF faint max(0.75, 5 scatter), normal max(0.3, 3 scatter), confirmed 3 / 2 nights / 80%, refuted 5 / 3 nights / 80%, 30 d baseline, ±2 d window: `08_ztf.py:62-74, 91-93`.

Mismatches: findings 2, 8-16. The only one that moves a headline count is finding 2.

### 2. Blindness

- `job` writes plant records only to `--sealed-out` (`job:360-361`). The normal output carries `planting: true` and the altered light curves, nothing else. No planted id, salt or plant count is in `<out>`.
- No vetting script (`07`, `08`, `08b`, `10`) mentions a salt, a sealed path or planted ids. `09_select.py` and `11_outside.py` take planted ids only as an optional argument; `vet/sky_blind_counts.json` records `planted_candidates_removed: 0`.
- Order: A7 `1379653` 19:55:53, A8 `b89137f` 00:54:11, sealed directory modified 00:54:13, `sky_planted_ids.txt` written 00:55:30 and first committed in `243b917` 01:11:45 (all CST, 4 December for the last four).
- A8's sha256 of the verdict files reproduces today: `3725e15a...9d2c`. A8's 5,683 events and 37 / 547 / 5,099 reproduce with the current `11_outside.py`; its post-unsealing diff is plumbing only.
- Weak points: finding 21.

### 3. Null test

- `null_pass` permutes visits once and applies the shuffle test and `significant()`: as the text says, except no K checks (finding 8a).
- No double counting between kinds: `09_select.py:56` takes M/X only from `kind == "deep"` (weight 1) and H only from `kind == "sample"` (weight 400). 67 stars have rows of both kinds; the selector keeps them apart.
- Weight 400 is right for the sample fraction: 4,115,352 searched sample stars × 400 = 1,646,140,800 against 1,646,115,190 searched.
- The H null is not comparable with the real H list (16,000 expected against 1,358 real significant): nulls skip K4h and K10, which remove most real holes. Conservative, and every H is weak anyway.
- Plants before and after unsealing: finding 1. After unsealing `09_select.py:44-45` removes plants from both sides (2 dark null rows).

### 4. Efficiency

- "Recovered" is a candidate overlapping the injected interval (`job:321`, `gd:382-386`): as the text says.
- Bootstrap is over stars (`05_efficiency.py:43-52`), 68%, but for one column only.
- Edge events are included (`gd:686`; no cut in `05`).
- Null row: recovered share per magnitude cell with ≥ 200 trials, limit 2% (`05:95-97`): as the text says. Whole sky: 1.02% overall, 2.77% at G 19-20, so F7 happens.
- Pre-existing candidates are not excluded but are 0.004% of trials; no effect.
- Column naming: finding 7.

### 5. Unsealing and the 0.84 ratio

- Salt hash is checked; loss rule is the same for plants and injections in this run (detection curve, `job:178-180, 313-314`).
- My check, without the sealed directory: expected recoveries = 33,118 × analytic share of the plant distribution per residual × duration cell × injection efficiency at the cell's grid point. It reproduces the script: 1,121.7 expected grade G (script 1,120.8), 939 observed, ratio 0.837.
- By residual cell the ratio is 1.28 (0.003), 0.81 (0.03), 0.72 (0.08). The plant recovery as a continuous function of residual passes through the grid values: 0.011-0.013 near 0.003 (grid 0.0113); 0.043 at 0.02-0.035 (grid 0.046); 0.079-0.094 at 0.065-0.09 (grid 0.083). It drops to 0.018 and then 0 above 0.10.
- In windows of ±25% around the 15 dark grid points with duration ≥ 50 d: 275 observed, 271.6 expected, ratio 1.01 ± 0.06 (weak: 1.02 ± 0.04).
- So the investigator's explanation holds. Two causes: 24% of the plants in the 0.08 cell lie above the 0.10 dark line (11 grade G among them), and the grade G efficiency rises steeply with residual while the grid point 0.03 sits above its cell's logarithmic centre (0.022).
- The comparison as coded is therefore not a fair test for grade G; see finding 3.

### 6. Catalogue

- Deterministic; rules applied in the order the docstring states (`13_catalogue.py:48-55, 69-78`).
- No `bool(NaN)` problem in the membership flags: 0 missing among the 36.
- Mislabels and latent cases: finding 17. Grade "A" without K7: finding 6.

### 7. README and COST spot-checks

Reproduced (20): 355 files; 75.26 GB; 1,288,638,846 transits; 29,012,177 sources; 17,701,916 searched; 9% and 17.5% brighter than G 17 and 18; 330 planted, 22 recovered, 17 against 14.0, p 0.91, 91 between transits; 220,420 injections in 44,084 light curves; the G 13-17 and G 17-18 table rows; null row 0.16% and 0.27%; K3 107 and K4 4,509 of 19,059; 73 / 15 / 11%; detection curve 82 / 52 / 27%; 524 blocks on 465 stars; shuffle 495; 0.58 in 158 trials. COST: 4,455 s, 3,981 s, 8,517 s, per-file 12.5 / 7.7 / 10.7 s, 10 MD5 failures, whole sky 235.0 task-hours, 74 retries, 24 MD5, 0 HTTP 429, 121,844,977,911 transits, 2,751,275,248 sources.

Not reproducible from local files: job run times (912 s, 701 s, 1,357 s, 28,928 s) and every dollar figure (COST.md says prices are from memory and billing was not read).

Wrong or drifting: finding 20.

### 8. Decided after seeing results, not in an amendment

- The response to F3 failing for dark events after unsealing, and the whole rate definition (findings 1, 4).
- Which quantity F2 is judged on (finding 3).
- ZTF missing-night proxy and ATLAS bracket confirmation (finding 5); ATLAS quality cuts tuned on OS-0014 (`08b_atlas.py:49-51`).
- Catalogue class rules (finding 17).
- Counting absences regardless of the loss rule in `n_event_visits` (finding 2): introduced with A3/A4, never stated.
- Hole prefilter's 12-star minimum; sample nulls limited to G ≤ 19.5; X merged with M for F3.
- Dropping K7, F4, F5 and the critic log (finding 6).

## Count

FATAL 1, SERIOUS 6, MINOR 14.
