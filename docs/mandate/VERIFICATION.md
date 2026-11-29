# Verification report

For the work of 28-29 November 2026. It sorts every result into what is established, what is provisional, what failed,
what was not tested and what could not be reached, and says how each is known. Numbers are quoted from files named
beside them.

## How this work was checked, and how it was not

- **Who did it.** One Claude session (claude-fable-5.2) directed the work. It started eleven further agent sessions
  of the same model: four to read the repository and write digests, two to search the literature and archive status,
  one for prior art on the release-difference idea, two as independent investigators (hunts H-0022 and H-0023), and
  two as adversarial referees (OS-0014's Gaia inference; hunt H-0021). Each started with no knowledge of the others'
  conclusions beyond what its brief said.
- **What that is worth.** These are separate contexts, not separate minds. They share training, tools and blind spots.
  Agreement among them is not evidence. The referees here caught real errors (the wording of three claims, two
  ungradeable forecast clauses, a missed DR4 table, a trend that was a class contrast, two forecasts that could not
  fail); that shows the step is useful, not that it is sufficient.
- **No person has read any of it.** No outside astronomer, and not the maintainer before this report.
- **What is independent.** The deterministic checks (tests, `oddsky doctor`, replay), the controls (real ids, real
  outage, 285 and then 60,902 comparison stars, ASAS-SN controls), and Gaia DR4, which will grade two forecasts on
  2 December.

## Baseline, before anything was changed

| check | before | after |
|---|---|---|
| `pytest` (offline) | 293 passed | 339 passed |
| `ruff check src tests scripts` | clean | clean |
| `oddsky replay` on the one edited case (OS-0014) | every analysis call reproduced | every analysis call reproduced |
| `oddsky trial verify`, trial 001 | verified | verified |
| `oddsky trial verify`, trial 002 | not in CI | verified, now in CI |
| the four sealed forecasts in `docs/SEALS.md`, re-hashed at their commits | checked by nobody | all four match (`oddsky doctor`) |

No existing case, sealed file, trial record or hunt table was altered, with three exceptions, each additive and dated:
`cases/OS-0014` (seven claims added, three of them retracted and replaced the same day after the referee; one
prediction), `hunts/H-0001/README.md` (a correction note above a table left as written), and `docs/SEALS.md` (two rows).

## Established

**The ESA Gaia archive answered queries with a web page and HTTP 200 from 25 November.** Observed directly on
28 November (`tests/test_archive_unavailable.py` reproduces the response). Oddsky's Gaia client turned it into a CSV
parser error by the luck of the page's markup; the epoch-photometry client would have read a differently shaped page as
"no data".

**Twelve committed tables hold Gaia ids rounded by a float.** `oddsky doctor --only float_ids`; listed in
`docs/doctor_known.yaml`. Seven were unknown before. The detector's false-positive rate on 75,533 real ids is zero
findings (observed 18,163 multiples of the float spacing against 18,006 expected, p = 0.09).

**106 of 266 claims tagged observed or computed cite no tool call; 529 of 832 ledger entries were recorded with an
older version and cannot fail replay; Trial 001 packets T06 and H02 are the same star with the same day zero.**
Each recomputed from the files in this session, not taken from a digest.

**`hunts/H-0001/README.md` asserted a retracted result for a month.** Read directly; now marked.

**OS-0014: Gaia's catalogues are short of transits during the 2017 occultation.** DR3 matched 3 new transits to the
star where the scanning law predicts 9 and where 285 neighbours gained 6 to 12. A referee extended the control to
60,902 stars in 33 fields and found none as short (`cases/OS-0014/reviews/claude-referee-gaia-2026-11-28.md`). What
is established is the count. Why the transits are missing is inferred (below).

**The DR2-to-DR3 magnitude difference can be calibrated to 0.6 mmag** for quiet stars at 13 < G < 15
(`hunts/H-0021/work/measure.json`, test T1).

**The graded trial forecasts beat a persistence forecaster overall, and did not on one star.** Brier 0.146 against
0.419 on the 39 forecasts that have a null; on SS Cyg 0.110 against 0.071 (`hunts/H-0022/work/summary.json`). The
repository's stored grades agree with a fresh evaluation on all 62 graded forecasts.

**H-0012's null does not constrain the failed-supernova fraction.** 0.27 detections expected if every core collapse
failed (`hunts/H-0023/work/`). A perfect search of the same galaxies would expect 3.3.

## Provisional

**Why OS-0014's transits are missing.** The reading (a star six magnitudes fainter than its catalogue entry forms its
own cluster in the cross-match and is discarded as a duplicate) fits the counts, the flag and the published description
of the cross-match. Nobody has seen a transit. The referee puts the chance that the deficit is unrelated to the event
at about 1%; that is a judgement. Gaia DR4 decides (`cases/OS-0014/predictions/dr4_occultation.md`).

**That a catalogue difference within the star's own scatter is a real change, and one outside it is not.** For stars
DR3 does not flag: a ground test registered before its data were fetched (H-0021, T5) found 83% sign agreement with
ASAS-SN within the bound (160 of 192) and 46% outside it (107 of 233). This is the strongest positive result of the
hunt and it has three weaknesses: it is the sixth test, designed after four had failed; its arms were chosen from a
look at an earlier failed test; and one ground survey with 16" pixels is the only witness. Gaia DR4 decides
(`hunts/H-0021/predictions/`, forecasts F1 to F4).

**That those changes lasted.** ASAS-SN through 2018 gives a ratio of 2.8 where independent variations would give 0.9
(`hunts/H-0021/work/ground_late.json`). Not registered, and ASAS-SN's own seasonal systematics would look the same.
Gaia DR4 decides (forecast F5).

**The persistence null itself.** It is one of many possible nulls, it scored worse than a coin on these forecasts, and
its sliding placements overlap. H-0022 says so. The direction of its findings (many passing forecasts were cheap) does
not depend on those details; the sizes do.

**The failure classes in `docs/failures.yaml`.** The incidents were compiled from digests of the hunts. Seven were
checked against the files in this session; the rest are as the hunts' own write-ups and referee reports state them.

## Failed or disproved

All preregistered, all reported in `hunts/H-0021/README.md`:

- **E1.** The catalogue difference is not a clean difference of nested means: rho 0.63 against a required 0.8.
- **T2.** Slow variables against fast in `q`: ratio 1.87 against a required 2.
- **T3.** The ground agrees in sign for 70% of the most significant stars, against a required 80%, and sees a seventh
  of the change.
- **T4a.** Luminous giants do not change more often than clump giants (p = 0.18).
- **T4b.** M dwarfs appear to; it is the calibration failing at red colours. Void for cause.
- **T5d.** `q` does not rank stars within the bound: slow core and fast arm agree with the ground 83% and 78%.

Also wrong, and caught before it was reported:

- The first form of the z statistic (amendment 2 of the preregistration).
- The first form of the float-id detector (it would have called sound tables damaged).
- An early reading that 84% of M dwarfs had changed.
- Case OS-0014's claim C7 gave the wrong reason for a right conclusion: Gaia did cross the star during the event.
- Three of the claims added to OS-0014 in this session overstated (the visits missing were "the three during the
  event and no others"; "Gaia holds G, BP and RP"). Retracted and replaced after the referee.
- My reading of a split of T3 by `q` as a dose-response. The H-0021 referee showed it is a contrast between classes of
  already-classified variables with no trend inside a class. The first drafts of the hunt's write-up, the forecast,
  the brief and this report said otherwise.
- Two forecasts in the first draft of the H-0021 forecast graded "the change continued" by a sign that noise with
  30-day memory passes. Replaced before sealing.
- A registered check that went against my reading (0.61 under T4b) was left out of the first draft.

## Not tested

- Whether the transit-count signature can find a vanished star blind. It has one positive control, chosen because it
  was already known. Its false-alarm rate is 2,306 per million for the deficit alone and 63 per million with the full
  signature; all 28 stars with that signature that ASAS-SN covers are ordinary.
- Anything in H-0021 in the Galactic plane, fainter than G = 15, or outside 0.5 < BP-RP < 2.0. What the 957 changed
  stars are.
- The Librarian's recall. The archive-unavailable guard on clients that call `httpx` directly (ATLAS, the DR4-day
  archive client, image fetchers).
- Whether any number in a hunt write-up was computed through one of the twelve damaged id columns. The submitted
  note's claims file does not read those columns (checked by search, not by rerunning it).
- The DR4-day pipeline on real DR4 formats. Nobody can, before the release.
- Every item in the opportunity map beyond its first two.

## Evidence that could not be reached

- **ESA Gaia archive and its documentation pages**: closed until 2 December. DR2 and DR3 tables came from the ARI
  Heidelberg and AIP Potsdam mirrors; column definitions from papers and the mirrors' schema, not from ESA's pages.
- **Gaia DR3 transit photometry** for stars DR3 did not flag as variable: does not exist publicly. This is the
  population the release difference is for.
- **ASAS-SN** for 37 of 450 T3 targets, 77 of 970 T5 targets and 2 of 30 signature stars: no catalogued source in the cone. Counted as
  `empty`, never as agreement.
- **Full texts** of most of the prior-art literature: abstracts only. "No prior art found" in the opportunity map means
  the listed searches found none.
- **The live Sky Ledger and the hosted grader's schedule**: not examined (no access was used).

## Gaia DR4 day: what could go wrong with the grading

Read in the code on 28 November; none of it was run against DR4, which does not exist yet. For the maintainer to weigh
before 2 December (agenda item A-001).

1. **No id map on the grading path.** The hosted grader and the readiness check ask DR4 for DR3 source ids
   (`src/oddsky/fetch.py`, `src/oddsky/data/gaia_epoch.py`). The DR3-to-DR4 map exists only inside the DR4-day pipeline.
   A renumbered source reads as "no light curve".
2. **A grade is recorded as soon as a closed window holds three points, and it is permanent**
   (`src/oddsky/hosted/sky.py`, `grade_due`). There is no test that the archive is serving the release the prediction
   was sealed against.
3. **A failed DR4 request falls back to DR3 without stopping the grader.** The readiness script prints a hold; the
   grader has none.
4. **Every DR4 table and column name is from the June 2026 draft data model.** The probe stage exists to check them.
5. **Counts.** `site/DEPLOY.md` says 15 sealed predictions on Gaia; the cases hold 18 with the one added here.
6. **Fixed here, in the library:** a local `oddsky check` would have left four predictions pending for ever, because
   their windows end on the last calendar day of DR4 and the release stops at 22:00 that day
   (`tests/test_gaia_epoch_release.py`); a reply that is not a table is no longer "no data". The hosted service runs
   the copy of the library it was built with, so neither fix is live until someone deploys it.

**Done since (29 November, after the maintainer said to proceed):** the service was redeployed from `main`; the daily
grader is paused; the grader now holds a Gaia check answered by the wrong release (risk 3) or by a light curve whose
median is not the star's brightness (a partial guard for risk 1), and reports what it would have graded; the count in
`site/DEPLOY.md` is corrected (risk 5); six predictions sealed in git were put on the ledger. Risks 2 and 4 stand:
a grade is still permanent, and the DR4 names are still the draft's.

Seven further findings about the hosted service's sign-in and credentials were given to the maintainer directly and
are not in this repository.

## What would change these conclusions

- DR4 showing ordinary transits of OS-0014 in the event window: the Gaia reading is wrong at the root.
- DR4 failing forecasts F1 and F3 of H-0021: the ground test was wrong, the release difference is calibration, and the
  module should say so.
- A person finding an error an agent referee missed. On past evidence that is likely somewhere in this work; where is
  the open question.
