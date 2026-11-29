# Referee report: H-0021, "a superseded catalogue is an epoch", and its DR4 forecast

Referee: claude-referee (claude-fable-5-2; the same model family as the investigator, so this is not independent in
the sense EPISTEMICS.md requires for "validated"). 2026-11-29. No stake in the result.

Texts reviewed (sha256):

| file | sha256 |
|---|---|
| `README.md` | `930d55a27e6239e5fd91a6a6b2aab313749a7c8a25336bef01965976d1de7bdd` |
| `PREREGISTRATION.md` | `872a8fbf08d6f4d25bc27a3cdd16030f8d767086c22afa845b47fdc2f9195f97` |
| `predictions/dr4_release_difference.md` | `c37d794f6f435d0c525959806e5023e8d165b411aa18557a979f83abce5ecc88` |
| `predictions/dr4_release_difference_grade.py` | `44ac86541267c4fc6d89e991ec9b0c84096ef56b539fc38e2406f535446d235e` |
| `predictions/dr4_rules.json` | `082d707461abd042071eec2a74fd7c7b1025f27d40b92191972295dbee952d5e` |
| `predictions/dr4_targets.csv` | `961bf02d23697145684f6bc81075470827c7f5d6130d072817992cb98758f027` |

All of my code and its output is in `reviews/referee-2026-11-29/` (`a1` to `a6c`). It is pandas/numpy on the hunt's
files, outside the Oddsky tools, except `a6_persistence_baseline.py`, which imports the grader's own `reduce()`.
That import left a `predictions/__pycache__/` directory, which I deleted; `predictions/` holds the same four files as
before, unchanged.

## 1. Verdict

The measurements are honest and reproduce to the last digit, and the four failures are reported as failures; but the
two post hoc results the forecast is built on are weaker than the text says, and **F5 and F6 as written do not test
persistence**: a star whose variations are independent from transit to transit passes F5's bar. Seal the forecast
only with the changes in section 5; my probability that the T3 "dose-response in q" is a class and amplitude contrast
that `q` does not add to is 0.8.

## 2. Attacks and results

### Attack 1. Recompute every number

Own code from `work/stars.parquet`, `classes.csv`, `t3_stars.csv`, `e1_stars.csv` (`a1_recompute.py`). I rebuilt the
clean cut, the calibration `c`, `r`, `s3`, `sigma_phot`, the floor, `z` and `q` from the raw columns: maximum
difference from the stored values is 0.0 for each. T1 (six bins), the z tails (8,014 / 8,812 of 476,253), T4 (436/6,
21,033/181, 6,719/2,022, 19,356/267, p = 0.181), T2 (1,055 and 2,363 stars, 0.2954 / 0.1583 = 1.866), T3 (248 usable,
174 agree, rho 0.345, slope 0.130, controls 131 / -0.05 / 1.8 / 48%), E1 (1,386; rho 0.633, slope 0.793, 88.6% of
245; clean 0.724, 0.860, 92.5% of 212), the explore table, the sample accounting (920 = 337 + 583, none fetched
outside the first 920) all reproduce. **The claim survives attack 1**, with these mismatches between text and files:

| where | text says | files say |
|---|---|---|
| `dr4_release_difference.md`, "45% of the fast arm" has r > 0 | 45% | 48.1% (130 of 270; `work/forecast_targets.json: frac_r_positive.fast` = 0.4815) |
| same sentence, "81% of the impossible arm ... 65% of the slow arm" | reads as the arm | those are the 300 drawn; the populations are 78.0% (1,497) and 63.4% (670) |
| `dr4_release_difference.md`, "the stars that satisfy this bound agreed in sign 90% of the time" | 90% | 90% is for \|q\| <= 1. The forecast defines the bound as scatter >= 0.7 of the minimum, i.e. \|q\| <= 1.43, and for that it is 83% (275 stars). See attack 2c |
| README, T3: "median \|r\| of 42 mmag" | 42 | 42.56 (`explore.json: t3_median_abs_r_mmag`), which rounds to 43 |
| README and `releasediff.py`: "a linear trend 0.87" | 0.87 | 0.83 for DR2/DR3. sqrt(3 f (1-f)) with f = 668/1038 is 0.830; 0.866 is the value for f = 0.5. My simulation gives 0.83 to 0.85 |
| README summary: "show a seventh of the change" | 1/7 | slope 0.130 is 1/7.7 |
| README summary: "the 248 most significant stars" | 248 | 248 usable of the 300 most significant |
| README Limits: "One sample, \|b\| > 20 degrees" | all above 20 | pixels were kept on their first-listed star; 25,003 matched stars lie at \|b\| <= 20 and the primary sample reaches \|b\| = 17.8 |
| README Status: "A forecast for Gaia DR4 is sealed" and "Reviewed by one agent" | done | at the time of review the files were untracked and `reviews/` was empty |

Not reported in the README although the preregistration promised it ("so the effect of this amendment on every test
can be seen"): with the original `z_prereg`, T2's ratio is 1.93 (fails), T4a p = 0.16 (fails), T4b 28.7% against 1.3%;
and the T3 selection would have been almost entirely different stars (26 of 300 in common).

### Attack 2. The derivations

**(a) The bound.** With D = mean of the added transits minus mean of the first N2, mean_all - mean_first =
D (N3-N2)/N3, and the population variance over all N3 is at least the between-group part, A^2 >= D^2 N2 (N3-N2)/N3^2.
So (mean_all - mean_first)^2 <= A^2 (N3-N2)/N2, equality for a step at the boundary. Correct as stated. In simulation
(`a2_simulate.py`, clustered visits, 7 to 9 CCD observations per transit, 4 mmag CCD noise) no model exceeds
|q| = 1.43; a step at the boundary lands above 1.0 for 44 to 65% of stars through noise (90th percentile 1.02). Independent
variations give rms 1/sqrt(N3). **The claim survives**, apart from 0.87 (should be 0.83).

**(b) CCD counts for the ratio.** Among the 1,386 E1 stars, epoch transits before the DR2 cutoff divided by
`dr2_phot_g_n_obs / 9` has median 1.03 (5 to 95%: 0.97 to 1.12). But observations per matched transit differ between
the releases: 8.68 in DR2 and 8.36 in DR3. The ratio (n3-n2)/n2 from CCD counts has median 0.508 against 0.56 from the
transits, so the bound is about 5% tight and |q| about 5% high. Small, systematic, and avoidable:
`matched_transits` and `matched_observations` are already fetched. **Survives, with a 5% bias to state.**

**(c) A^2 = s3^2 - sigma_phot^2, and the 0.7 factor.** I could not read the DR3 documentation (ESA archive closed), so
I tested what `phot_g_mean_flux_error` is on the E1 stars (`a2_epochs_vs_catalogue.py`):

- The catalogue mean is an inverse-variance weighted mean, not the mean flux. For stars with transit rms above
  0.05 mag the DR3 catalogue flux is 8.0 mmag fainter than the unweighted mean of DR3's own transits and 0.4 mmag from
  the 1/flux-weighted mean. This does not rescue E1 (rho 0.638 weighted against 0.633), and at the forecast's
  amplitudes (about 10 mmag) it is negligible. The README's "mean" needs the word "weighted".
- `A` from the catalogue against the rms of the transits: median ratio 0.95, but **15% of stars have A below half of
  their transit rms** (5th percentile 0.15). Against a robust (MAD) scatter of the transits the 5th percentile is
  0.69. DR3's error behaves like a clipped estimate: a star with a few deviant transits (eclipses, dips, flares) has
  its `A` understated and its |q| inflated. In my simulation, 5-sigma clipping applied to both releases removes a dip
  from `s3` and from `r` alike, so such stars become invisible, not "impossible"; they are misfiled only if DR2 and
  DR3 clipped differently, which I could not test.
- Of the 87 E1 stars called impossible (|q| > 1.43), 21 (24%) have an `r` their transit rms does allow. The other 66
  have a catalogue difference larger than their own transits permit. **"Impossible" is right for three in four; say
  so.**
- **The 0.7 factor is contradicted by E1.** Among E1 stars with |r| > 5 mmag:

  | \|q\| | n | sign agrees with transits | median r_epoch / r |
  |---|---|---|---|
  | below 0.2 | 53 | 83% | 0.83 |
  | 0.2 to 0.4 | 50 | 92% | 0.82 |
  | 0.4 to 0.6 | 39 | 92% | 0.91 |
  | 0.6 to 1.0 | 88 | 91% | 0.87 |
  | **1.0 to 1.43** | **45** | **51%** | **0.05** |
  | above 1.43 | 70 | 60% | 0.04 |

  The break is at |q| = 1.0. Stars with 1.0 < |q| <= 1.43, which the forecast calls "possible", behave exactly like
  the impossible ones. The slow arm (0.6 to 1.2) contains 64 of 300 such stars, and 80% of those 64 have r > 0 (the
  artefact's one-sidedness) against 61% of the other 236. Note also that agreement with transits does not depend on q
  below 1: for F1 to F4 the only thing q contributes is the cut at 1.
- 889 of the 1,497 impossible-arm stars (185 of the 300 drawn) have no `q` at all: their scatter is below
  1.5 sigma_phot. E1 says nothing about this kind (4 such stars with |r| > 5 mmag; all 4 agree in sign). The
  forecast's evidence for the impossible arm ("rho 0.22, 87 stars") covers the other 41% of it.

### Attack 3. Independence from primary data

`a3_refetch.py`. All 1,170 target ids parse as integers; 141 are multiples of 1024, the one-in-eight expected for ids
ending in seven zero bits, not a rounding symptom. Sixteen targets (four per arm) refetched from ARI as strings: every
id exists exactly; one DR2 neighbour each, the same DR2 id as the hunt's; n3 and n2 identical; G3 identical to
5e-7 mag; `r` recomputed from my magnitudes with the hunt's `c` agrees to 0.03 mmag at worst (float width of the
magnitude column differs between mirrors) and in sign for all 16; none is flagged variable. Ten E1 stars refetched
from VizieR: ids match on every row, transit counts identical, my `r_epoch` equals theirs to 1e-6 mmag.
**The claim survives attack 3.** I did not verify the hunt's `c` from the mirror (it needs the whole sample); I
recomputed it from `stars.parquet` in attack 1.

### Attack 4. The post hoc split of T3 by q

`a4_t3_splits.py`. The trend is robust to everything the brief listed: shifted bins (55, 60, 73, 91, 87%), quintiles
(56, 53, 72, 80, 90%), each arm separately, one camera against several, my own reduction of the ASAS-SN files (no
clipping; best camera only; cameras pooled after removing each camera's median: the 0.6 to 1.0 bin stays at 88 to 89%
and the lowest at 43 to 50%), ground S/N above 10 (53, 60, 95, 82%). It is not a ground S/N artefact: in a logistic
fit, S/N and G add nothing once |q| is in (p = 0.87, 0.40). Excluding the 229 DR3 variables leaves 19 stars, which
cannot test anything (0 of 4, 5 of 7, 7 of 8).

It is, however, not a dose-response in q:

- Within this sample |r| hardly varies (it was selected on z), so q is the reciprocal of amplitude: rho(|q|, A) =
  -0.71. Amplitude alone predicts agreement better than q (log-likelihood -133.1 against -139.8), and with both in
  the fit q adds nothing (p = 0.38; amplitude p = 0.0003). In the lowest third of amplitude, agreement is 93 to 100%
  at every q.
- By DR3 class: 65 RS CVn stars, median |q| 0.81, agree 97%; 131 RR Lyrae and eclipsing binaries, median |q| 0.33,
  agree 57%. **Within a class there is no trend**: eclipsing binaries 60%, 38%, 64% across |q| < 0.4, 0.4 to 0.6,
  above 0.6 (47, 8, 11 stars); RR Lyrae 55%, 62%, 60% (44, 16, 5); long-period variables 67%, 86%, 75% (3, 7, 12).

So the table says: among the 300 most extreme stars, spotted stars keep the mean the ground sees and pulsators and
eclipsers do not, and DR3's own class label or the amplitude says the same without q. That is a real separation of
slow from fast, which is what q was built for, but it is one contrast between two groups, on stars with published
classes. It is not evidence that q ranks unflagged stars.

### Attack 5. Preregistration integrity

- Failures are reported as failures in the status line, the summary and every heading. T4b is voided although it
  passed the registered criterion (`measure.json: pass_b` = true), which is against the investigator's interest.
  Amendment 2 did not rescue anything: every test fails under `z_prereg` too.
- **One selective omission.** Amendment 3 fixed two checks for T4b. (i) came out for calibration and is reported.
  (ii), "among M dwarfs the rank correlation between |r| and the excess scatter ... below 0.2", came out at **0.61**
  (`diagnose.json: m_dwarfs.spearman_abs_r_vs_excess_scatter`), which is the "real" side of the registered check.
  The README does not mention it and instead cites a correlation with absolute magnitude (-0.52) that was not
  registered. The "or" in the amendment still voids T4b; the number must be printed.
- "Four dated amendments, each written before the step it changes" is too strong for amendments 3 and 4: both were
  written after a development run on 79 of the final 583 pixels had computed r, z and the T4b fraction. The
  amendment says so; the README header should too.
- The "main sequence" line in `02_measure.py` and the choice to run T2 on unclean stars are not in the
  preregistration. Neither changes a verdict (T2 on clean stars only: 1.76).
- File times: `t3.json` 00:40:00, `dr4_targets.csv` and `dr4_rules.json` 00:41:26 to 00:41:28, `explore.json`
  00:43:37. The arm boundaries (0.5, 0.6, 1.2, 0.7) were therefore fixed within ninety seconds of T3's grading and
  before the split they are said to rest on was written to disk. Either the split was looked at interactively first
  or the boundaries came from elsewhere; the forecast should say which. From measurement to forecast took 36 minutes.
- Stronger than the evidence: "it is a dose-response over four bins" (attack 4); "The ground measurement is sound"
  (controls show it is unbiased at the 2 mmag level, not that its errors are right for large-amplitude variables,
  whose `se_ground` assumes independent nights); "A by-product became the most useful thing here" (a signature with
  2,306 false alarms per million that found nothing in 30 vetted stars); "`q` ... tells which stars went on changing"
  (attack 6).

### Attack 6. The forecast

**Arms.** Rebuilt from `stars.parquet`: population 448,859, changed 2,771, arms 670 / 270 / 1,497 / 273,078; my
redraw with seed 21 returns exactly the ids in `dr4_targets.csv`; r, z, q in the file equal the parquet values.
**Survives.** 334 changed stars with allowed scatter fall in no arm (|q| in 0.5 to 0.6 or 1.2 to 1.43, or no q);
say so in the table.

**The grader.** The dry run separates its three worlds and every rule resolves to a number without judgment.
Problems, in order of weight:

1. **F5 and F6 measure a shared baseline, not persistence.** `late` and `r` both subtract the DR2-era mean. For
   independent variations their correlation is Var(a)/sqrt((Var(a)+Var(b))(Var(a)+Var(c))), about 0.46, so 65% of
   all stars "persist", and among stars selected for a large |r| far more. With the grader's own `reduce()` on 55
   transits (`a6_persistence_baseline.out`), stars selected with |r4| > 5 mmag:

   | world (nothing lasts in the first four) | slow-arm q: persistence | fast-arm q: persistence | slow - fast |
   |---|---|---|---|
   | heavy-tailed white noise | (12 stars) | 0.86 | |
   | damped random walk, 30 d | 0.88 | 0.79 | +0.09 |
   | one 150-day dip at a random time | 0.58 | 0.83 | -0.25 |
   | a dip inside the DR2 era | | 1.00 | |
   | damped random walk, 300 d | 0.83 | 0.69 | +0.14 |
   | sinusoid, 900 d | 0.96 | 0.82 | +0.14 |
   | step at a random time | 1.00 | | |
   | excursion in the added year only | 0.49 | | |

   F5's bar of 0.70 is cleared by a star with 30-day memory. "If q means nothing 0.15" is not defensible; it is
   nearer 0.8. F6's +0.10 sits at what short-memory noise gives. A statistic that does separate them
   (`a6c_ratio.out`): the median of `late / r4`. Independent or 30-day variations give 0.84 to 0.97; a 900-day
   sinusoid 0.8; a 300-day random walk 1.45; a 3000-day one, a 2500-day sinusoid or a lasting step 2.5 to 2.7; a
   trend 6; an excursion confined to the added year 0.
2. **The slow arm includes the slice E1 says is artefact** (attack 2c): 64 of 300 with |q| in 1.0 to 1.2.
3. **Cutoffs are half a day early.** DR2 ended 23 May 2016 11:35 UTC (MJD 57531.48) and DR3 28 May 2017 08:44 UTC
   (MJD 57901.36); the grader uses 57531.0 and 57901.0, as `05_epochs.py` used 2334.0. None of my ten refetched
   stars has a transit in the half day, so E1 is unaffected, but the constants are wrong and free to fix. The time
   system is otherwise right: `gaia_epoch` adds 55197.0 to BJD(TCB) - 2455197.5; TCB against UTC is about a minute.
4. **Nothing checks DR4's time zero point or row unit.** If DR4 changes the origin of `g_obs_time`, or publishes G
   per CCD and not per transit, `reduce()` silently puts every row in one bin or counts nine rows as nine transits
   (the "8 transits" rule would be met by one). The transit id is already carried in the `camera` column.
5. **"those not rejected by the photometry"** cannot be applied: by the repository's own notes
   (`gaia_epoch.py`, `docs/mandate/digests/code_baseline.md` line 420) DR4's table has no such column, and if
   rejected values come back as numbers they are graded as good. The document should say what happens.
6. **All-or-nothing fetch.** 24 requests of 50 ids; an error in any one discards the rest, and with
   `releases=("Gaia DR4",)` `fetch_report` raises before the grader's own "did not answer" message. Cache each
   chunk as it arrives.
7. NaN magnitudes are dropped twice (by `series.normalize`, then `reduce`); harmless. One star per arm has fewer
   than 4 expected transits in the added year; the 150 / 100 minimums are safe. If any one arm falls short, no
   forecast is graded, including F7, which needs only the controls.

**Probabilities.** F1 is, as the document says, E1 repeated on unflagged stars: it tests that the catalogue
difference is in the fluxes, and it passes whether that comes from the star, a blend at changing scan angles, or
sampled fast variability. If E1 carried over unchanged, the arms as drawn would give about 87% (slow, 104 analogues)
and 89% (fast, 124), so 0.75 for a bar at 75% is fair; the slow arm's 63% positive signs against the controls' 49%
suggest a quarter to a half of it is the impossible arm's artefact, which lowers that to roughly 0.75 to 0.80
expected agreement. I would put F1 at 0.6. F2 (E1 analogue 60%, 70 stars) and F4 (analogue medians 0.82 to 0.84) are
reasonable. F7 is near certain; 0.85 is cautious. F5 at 0.60 with the statistic as written is too low for the wrong
reason: it will probably pass and mean nothing.

### Attack 7. Anything else

- The module docstring of `releasediff.py` states as fact what E1 failed ("that separates three things for stars that
  have no published light curve"). The README says the module should carry a warning "if the forecast fails"; the
  preregistered test already failed.
- "Reviewed by one agent of the same model family" should not read as assurance. EPISTEMICS.md: "Model consensus is
  never validation."

## 3. Most plausible mundane explanation remaining

Most |z| > 5 differences among unflagged stars are the two pipelines disagreeing (70% of the "changed" stars have
r > 0; 54% are impossible by the bound). The catalogue difference carries a star's sampled variability when
|q| <= 1, mostly for stars whose variability DR3 already measured. The T3 trend in q is the difference between RS CVn
stars and pulsators or eclipsers. Nothing yet shows that q finds a slowly changing star that DR3 did not flag.

## 4. Required wording changes

README:

1. Status. Replace "A forecast for Gaia DR4 is sealed in `predictions/`. Reviewed by one agent of the same model
   family (`reviews/`); no person has read it." with "A forecast for Gaia DR4 is in `predictions/` (sealed at commit
   `<hash>`). One referee of the same model family attacked it (`reviews/claude-referee-2026-11-29.md`), which is
   not independent review; no person has read it."
2. Header. Replace "(four dated amendments, each written before the step it changes)" with "(four dated amendments;
   the first two were written before anything was measured, the last two after a development run on 79 of the 583
   pixels, which each amendment describes)".
3. Summary, fourth bullet. Replace "Ground agreement rises with |q| from 48% to 89%." with "Ground agreement rises
   with |q| from 48% to 89% and falls to 78% above 1. The referee found that this is a contrast between classes (65
   RS CVn stars agree 97%, 131 RR Lyrae and eclipsing binaries 57%), that amplitude alone predicts it better, and
   that there is no trend within a class."
4. Summary, third bullet. Replace "the 248 most significant stars agree in sign 70% of the time and show a seventh of
   the change" with "of the 300 most significant stars, the 248 the ground could measure agree in sign 70% of the
   time and show about an eighth of the change (slope 0.13)".
5. Summary, last bullet. Replace "A by-product became the most useful thing here." with "A by-product gave one
   usable fact."
6. Statistic. Replace "a linear trend 0.87" with "a linear trend 0.83" (also in `releasediff.py` and the comment in
   `tests/test_releasediff.py`), and add: "The catalogue means are weighted means and DR3's flux error behaves like a
   clipped estimate: for 15% of the E1 variables `A` is less than half the rms of the star's own transits. CCD counts
   understate the added fraction by about 10%, so |q| is about 5% high."
7. E1 exploratory table. Add the row "| 1.0 < \|q\| <= 1.43 and \|r\| > 5 mmag | 45 | 51% | 0.05 |" and the
   sentence "The break is at |q| = 1, not at 1.43."
8. T2. Add: "With the statistic as first registered the ratio is 1.93, also a failure."
9. T3. Replace "The ground measurement is sound." with "The ground measurement is unbiased for quiet stars." Replace
   "This is what `q` was derived to do, and it is a dose-response over four bins." with "This is the separation `q`
   was derived to make, but it is carried by class: see the referee report, attack 4." Replace "median |r| of
   42 mmag" with "43 mmag".
10. T4b. After "(rank correlation -0.52)" add: "The second registered check went the other way: among the M dwarfs
    |r| and excess scatter correlate at 0.61, above the 0.2 that would have indicated calibration alone. The first
    check voids the test under the amendment's rule; the M dwarfs are not shown to be quiet."
11. Limits. Replace "One sample, |b| > 20 degrees, G < 15." with "One sample of pixels whose first star lies at
    |b| > 20 degrees (4% of the matched stars lie below 20; the primary sample reaches 17.8), G < 15."
12. Forecast. Replace "Two of them say that `q` predicts which stars went on changing after May 2017." with the
    statement of the revised F5 and F6 below.

`releasediff.py`, first lines of the docstring: add "Tested in H-0021 and failed its preregistered check against
transits (rho 0.63 where 0.8 was required). Usable only for |q| <= 1, and unproven for stars without a published
light curve until the DR4 forecast is graded."

## 5. The forecast: seal with these changes, not as is

The target list need not change. In order:

1. `dr4_release_difference.md`: "45% of the fast arm" becomes "48% of the fast arm"; add "(of the stars drawn; the
   populations are 78%, 63%, 48% and 49%)".
2. Same file: replace "the stars that satisfy this bound agreed in sign 90% of the time, and those that violate it
   showed almost no relation to their transits (rho 0.22, 87 stars)" with "stars with |q| <= 1 agreed in sign 90% of
   the time (230 stars); those with 1 < |q| <= 1.43, which this forecast still counts as possible, agreed 51% (45
   stars); those beyond 1.43 showed almost no relation (rho 0.22, 87 stars). 185 of the 300 impossible-arm stars have
   no detectable excess scatter at all, a kind E1 could not test."
3. Add a sub-arm without redrawing: in `grade()`, `core = ok[(ok.arm == "slow") & (ok.q.abs() < 1.0)]` (236 stars,
   minimum 120), reported as `arms.slow_core`, and state in the document that F5 and F6 are graded on it. Report the
   64 stars with |q| in 1.0 to 1.2 as `arms.slow_edge`, with a forecast if the investigator wants one (mine: sign
   agreement at most 65%, probability 0.6).
4. Replace F5 with: "Slow core: the median of `late / r` is at least 1.8." Rule: `"value":
   "arms.slow_core.median_late_over_r", "at_least": 1.8`; add `"median_late_over_r": float(np.median(x.late / x.r))`
   to `arm_stats`. Rival worlds: independent or short-memory variability 0.02; every change lasts 0.95. The
   investigator sets the probability; mine is 0.3.
5. Replace F6 with: "The median of `late / r` in the slow core exceeds that of the fast arm by at least 0.8."
   Rival: q means nothing 0.05. Keep the old sign-persistence numbers in the output as unscored diagnostics, with the
   sentence: "Sign persistence is about 0.65 for any star and 0.8 to 0.9 for stars selected on |r|, because `late`
   and `r` share the DR2-era mean; it is reported, not forecast."
6. Grader constants: `T2, T3 = 57531.48, 57901.36`, with the UTC times in the comment; the document's "MJD 57531" and
   "MJD 57901" likewise.
7. Grader, in `reduce()` before anything else: collapse to one row per transit (`groupby("camera")`, mean flux, mean
   time; rows without an id are grouped when closer than 0.01 d) and count transits, not rows. In `main()` after
   reading: fail with a message if any G time lies outside MJD 56860 to 58880, or if fewer than 90% of the control
   stars have between 10 and 400 transits.
8. Document, "From a DR4 light curve": replace "(those not rejected by the photometry)" with "(every transit with a
   finite G magnitude; DR4's table is expected to carry no rejection flag, and if it does, flagged transits are
   dropped and the grade is given both ways)".
9. Grader: write each chunk to the cache as it arrives; catch a failed request and return 2 with the message.
10. Add to the document's "What a pass would and would not show": "F1 to F4 pass equally if the difference comes from
    fast variability sampled differently by the two intervals. Only the revised F5 and F6 concern slow change."
11. Lower F1 to what the investigator believes after reading attack 2c; say in one line where the arm boundaries came
    from, given that `explore.json` was written after the targets.
12. Rerun `--dry-run` after the changes, and add a fourth simulated world, independent variations selected on |r|,
    in which the revised F5 and F6 must come out false. Record the sha256 of the four files in the commit message.

## 6. Decisive follow-up

DR4, in three days. Before it: nothing that is public can test q on unflagged stars except ground photometry of the
slow and fast arms, and at |r| of 7 mmag ASAS-SN (controls scatter 1.8 mmag) could measure the sign for the slow core.
That is one evening of fetching and would be a preregistered T3 on the right stars.

## 7. Tool fixes

- `releasediff.slowness`: take transit counts where a release publishes them; document the 5% bias otherwise.
- `releasediff.py`: the trend constant, and a `q` upper validity limit of 1.0 named in code.
- `paper-check` has no claims file for this README. The 45/48, 42/43 and 0.87/0.83 errors are of the kind it exists to
  catch; a hunt write-up with a sealed forecast should not be exempt.
- Sealed graders: a shared helper that asserts the time range and the row unit of an epoch table before reducing it,
  so each forecast does not have to remember.
- A forecast template line: "for each statistic, its value in a world where the selected quantity is noise", with a
  simulated world in the dry run. F5's flaw is regression to a shared baseline, the same family as H-0016's wrong
  denominator.
- `10_explore.py` should refuse to write a "trend" without the within-class and partial checks beside it.

## 8. What I could not check, and why

- How DR3 defines `phot_g_mean_flux_error` and its outlier rejection: the ESA documentation is offline. My statements
  are inferences from 1,386 stars' transits.
- DR4's data model (per-transit or per-CCD G rows, time origin, flags): not published; items 7 and 8 above are
  insurance, not knowledge.
- Whether DR2 and DR3 clipped the same transits: needs DR2's per-transit photometry, which was never published for
  these stars.
- The amendments' "before" claims: I have file modification times only, and nothing is committed.
- The ASAS-SN light curves, the class table and the pixel tables were taken from the hunt's disk; only 16 catalogue
  rows and 10 epoch tables were refetched.
- The missing-transits section: I checked `missing_transits.json` and the vetted table (28 of 30 covered, no faint
  night) against the text and did not recompute the neighbour comparison. The figures were not inspected. "87,000
  real ids" was not traced.
- The full test suite was not run, by instruction; `tests/test_releasediff.py` passes (6 tests).
