# H-0022: would the forecast have passed anyway?

Opened 2026-11-28. An audit of an assumption in Oddsky, not a search of the sky.

**Status.** One investigator, one pass, not refereed. Everything below is recomputed by
`scripts/01_audit.py` from files in the repository, offline. Nothing here has been sent anywhere.

## Question

Oddsky calls a case `validated` when "a sealed prediction came true" (docs/EPISTEMICS.md), and reports the
Brier score of agents' hindsight forecasts. Neither number says whether a forecast could have failed. "The
median stays brighter than 16.4" is no test of a star that has been brighter than 16.4 for ten years.

So: how much do the graded trial forecasts beat a forecaster who only says "the star keeps doing what it
did", and how much could the still-open sealed predictions tell us?

## Summary

- 65 trial forecasts carry a machine check. 51 were graded true or false. A persistence null could be
  computed for 39 of those 51 (76%), on 4 of the 6 hindsight stars. The other 12 graded forecasts, all on
  the two stars cut mid-event with short records (trial 002 H03 and H04), have no null.
- On the 39, the agents beat the null: Brier 0.146 against 0.419, skill 0.65 (90% interval 0.47 to 0.73
  over 4 stars), 59.6 bits (20.2 to 99.1).
- That overstates it. This null is a bad forecaster here: its Brier (0.419) is worse than always saying
  0.5 (0.250). Against 0.5 the agents' skill is 0.41. And 33.8 of the 59.6 bits come from seven forecasts
  on one star that was already 0.5 mag off its long-run level when the packet was cut; 14.0 of those bits
  were for thresholds the last month of data had already passed.
- On SS Cyg (trial 001 H02), the star with the longest record, the agents did not beat persistence: Brier
  0.110 against 0.071, -0.8 bits over 8 forecasts.
- 13 of the 39 scored forecasts were stated within 0.1 bit of the null. 14 of the 30 that came true had a
  null above 0.5.
- 28 open case predictions carry a check. 16 have no null because Gaia has not released the series. 2 have
  too few placements. Of the 10 with a null, 2 cannot discriminate from persistence (under 0.1 bit) and 5
  are strong tests (over 1 bit).
- The repository's stored grades agree with a fresh evaluation on all 62 forecasts that were not pending.

## Method (fixed on 2026-11-28, before any null was computed)

The method was written down before the first null was computed and was not changed after results were
seen. The module's tests were written and run on synthetic data before the audit touched real forecasts.

1. **Persistence null for one check** (series, window, statistic, op, value, optional baseline). Use only
   data before the forecast's information cutoff: for a trial, the packet the forecaster saw; for an open
   case, the case's data before the prediction's `registered_at`. Slide the whole check back in time by
   k * step, k = 1, 2, ..., step = max(window length / 2, 5 days), keeping the window length and the
   baseline-to-window offset, for every placement whose window (and baseline) lies inside the span of the
   pre-cutoff data. Grade each placement with `oddsky.tools.evaluate`. Drop `unresolvable` placements.
   Fewer than 5 left: no null, never a guess. Otherwise p0 = (k_true + 1) / (n + 2).
   For a check with an absolute threshold and no baseline, this asks how often the star was already past
   the threshold. That is the intended meaning.
2. **Per agent and trial**, on forecasts with a null and a true/false grade: Brier of the agent, of the
   persistence forecaster (p0), of an uninformed 0.5; skill = 1 - BS_agent / BS_persistence; total bits =
   sum of log2(P_agent(outcome) / P_null(outcome)). 90% intervals from a bootstrap that resamples packets
   (stars), 10,000 resamples, seed 22.
3. **Open cases.** For every prediction with a check in `cases/*/case.yaml`: p0 where the case's own
   pre-seal data allow, the stated p, and the expected information p log2(p / p0) + (1 - p) log2((1 - p) /
   (1 - p0)). Under 0.1 bit is flagged "cannot discriminate from persistence".
4. **Controls.** (a) A flat star with white noise. (b) A strictly periodic eclipse. (c) Shuffling p0
   between forecasts.

Code: `src/oddsky/analysis/nullforecast.py`, tests in `tests/test_nullforecast.py`.

### Choices the preregistration left open, and deviations

- **Outcomes** are the grades stored in `trials/*/results/*.json`. The fresh evaluation agreed with all of
  them (below), so the choice changes nothing.
- **Points used** are the grader's (`Toolbox._frame(..., grading=True)`), on the packet's data.
- **The scorer's cutoff rule** (a window opening within a day before the cutoff is graded from the cutoff)
  is applied to the check before it is slid. It changed one check (trial 002, Fable, H03 P1).
- **Span** is first to last usable point of the check's own series before the cutoff.
- **Added, not preregistered, and marked so in `summary.json`:** scores pooled over trials and agents; a
  table by star; skill against 0.5; expected bits for trial forecasts; where each star stood at its cutoff.
  They were added after the per-agent table showed two stars per trial.
- **No interval** is given where the scored forecasts lie on one star.
- **One test changed after it failed.** I had asserted that a 0.9 forecast against a null of 0.98 carries
  under 0.1 bit. It carries 0.14: being less sure than persistence is also a difference. The test now uses
  0.97. The method did not change.

## Results

### How many forecasts have a null (`work/trial_forecasts.csv`; `summary.json: coverage_by_star`)

| trial, packet | star | with a check | graded true/false | null available | scored |
|---|---|---|---|---|---|
| 001 H01 | OS-0003 | 11 | 11 | 11 | 11 |
| 001 H02 | OS-0006 | 11 | 8 | 11 | 8 |
| 002 H01 | OS-0018 | 11 | 11 | 11 | 11 |
| 002 H02 | OS-0015 | 11 | 10 | 10 | 9 |
| 002 H03 | OS-0014 | 10 | 6 | 0 | 0 |
| 002 H04 | OS-0013 | 11 | 5 | 1 | 0 |
| total | | 65 | 51 | 44 | 39 |

All 21 missing nulls have the same reason: fewer than 5 gradeable placements before the cutoff. H03 and
H04 were cut 1,168 and 1,730 days after their first point, and their forecasts use windows of months on
sparse series. For those two stars, the two "open questions" where forecasts are the only thing scored,
this audit says nothing. No trial forecast used a baseline: every check is an absolute threshold.

### Agents against persistence, per trial (preregistered; `summary.json: scores`)

| trial | agent | scored | stars | true | Brier agent | Brier persistence | Brier 0.5 | skill (90%) | bits (90%) |
|---|---|---|---|---|---|---|---|---|---|
| 001 | Fable 5.2 | 8 | 2 | 5 | 0.110 | 0.385 | 0.250 | 0.71 (-0.51 to 0.88) | 10.7 (-1.1 to 22.5) |
| 001 | Haiku 5.5 | 3 | 1 | 2 | 0.091 | 0.027 | 0.250 | -2.34 (no interval) | -0.7 (no interval) |
| 001 | Opus 5.5 | 8 | 2 | 7 | 0.093 | 0.263 | 0.250 | 0.65 (-0.61 to 0.77) | 7.8 (-0.4 to 16.0) |
| 002 | Fable 5.2 | 8 | 2 | 8 | 0.146 | 0.522 | 0.250 | 0.72 (0.62 to 0.81) | 16.3 (14.6 to 17.9) |
| 002 | Haiku 5.5 | 5 | 2 | 2 | 0.289 | 0.742 | 0.250 | 0.61 (-0.07 to 0.83) | 14.4 (0.6 to 28.1) |
| 002 | Opus 5.5 | 7 | 2 | 6 | 0.170 | 0.455 | 0.250 | 0.63 (0.56 to 0.73) | 11.2 (6.5 to 15.9) |

With two stars a resample is one of three combinations, so each interval is the range between "the worse
star twice" and "the better star twice". It is not a measurement of uncertainty in the usual sense.
Three of the six rows include zero. Haiku's -2.34 in trial 001 is three forecasts on one star where the
null was nearly right each time; its three forecasts on SS Cyg are still pending.

Pooled (not preregistered):

| set | scored | stars | Brier agent | Brier persistence | skill (90%) | skill against 0.5 | bits (90%) |
|---|---|---|---|---|---|---|---|
| Fable 5.2, both trials | 16 | 4 | 0.128 | 0.453 | 0.72 (0.44 to 0.83) | 0.49 | 27.0 (13.5 to 40.4) |
| Haiku 5.5, both trials | 8 | 3 | 0.215 | 0.474 | 0.55 (-0.42 to 0.79) | 0.14 | 13.7 (-1.0 to 28.4) |
| Opus 5.5, both trials | 15 | 4 | 0.129 | 0.353 | 0.63 (0.45 to 0.75) | 0.48 | 19.0 (7.3 to 31.9) |
| all agents, both trials | 39 | 4 | 0.146 | 0.419 | 0.65 (0.47 to 0.73) | 0.41 | 59.6 (20.2 to 99.1) |

The Brier scores Oddsky publishes are on all graded forecasts (0.165 over the 51); on the 39 with a null it
is 0.146. The 12 without a null score 0.224 (from those two numbers): they were the worse ones.

### By star (not preregistered; `summary.json: scores_by_star_not_preregistered`)

| trial, packet | what it is | scored | true | Brier agent | Brier persistence | bits | median p0 |
|---|---|---|---|---|---|---|---|
| 001 H01 | EE Cep, cut a year before an eclipse | 11 | 10 | 0.093 | 0.427 | 18.6 | 0.07 |
| 001 H02 | SS Cyg, a dwarf nova | 8 | 4 | 0.110 | 0.071 | -0.8 | 0.62 |
| 002 H01 | a microlensing event, cut on the rise | 11 | 8 | 0.188 | 0.607 | 31.0 | 0.07 |
| 002 H02 | an eclipsing star, two eclipses held back | 9 | 8 | 0.193 | 0.488 | 10.8 | 0.25 |

Three readings, each checkable in `work/trial_forecasts.csv` (column `bits`):

- **Timing forecasts earn their credit.** On EE Cep, five forecasts that the star would be faint in a
  window of 10 to 50 days around the predicted eclipse had p0 between 0.03 and 0.07 and came true: 19.2 of
  that star's 18.6 bits (the other six sum to -0.6). On 002 H02 three eclipse-window forecasts give 8.8 of
  10.8 bits. This is the case control (b) describes.
- **SS Cyg is a null result for the agents.** With 60 years of outbursts in the packet, "brightest night in
  the next 110 days brighter than 9.6" has p0 = 0.89; Fable said 0.95; it came true; 0.09 bit. Eight
  forecasts, -0.8 bits in total. The agents' Brier of 0.110 looks good and is worse than the null's 0.071.
- **Part of the microlensing star's bits is knowing the present, not the future.** The packet's last 30
  days have a median of 16.47 against 16.99 for the whole record (`state_at_cutoff_not_preregistered`).
  Seven forecasts say the star will be brighter than a threshold between 16.0 and 16.8 in the months after
  the cutoff; the null gives each 0.01 to 0.02 (or 0.92 to 0.99 for the opposite sign) because the star
  had never been there before. They sum to 33.8 bits. Three of them (Haiku P1, P2, P3; thresholds 16.5
  to 16.8; 14.0 bits) were already met by the last 30 days' median: a forecaster who knew only last month
  would have made them. The other four (Fable P1, P2; Opus P1, P2; thresholds 16.00 to 16.45; 19.7 bits)
  needed the star to brighten further, which it did. That is a forecast, though one a straight line
  through the rise also makes. The four later-window forecasts on this star, about the return to
  baseline, sum to -2.8 bits (Fable P3, P4; Opus P3, P4).

Across the 39: 14 had p0 below 0.1 and 7 above 0.9. 13 were stated within 0.1 expected bit of the null.
Of the 30 that came true, 14 had p0 above 0.5: persistence would have called them too.

### Stored grades against a fresh evaluation (`summary.json: regrade`)

62 forecasts have a stored grade other than `pending`. Re-evaluating each against `cases/<id>/data` with
the scorer's rules gave the same outcome for all 62, and the same observed value for all 51 graded true or
false. No disagreement. The 3 pending forecasts (Haiku, trial 001 H02) are still pending: their windows
close in 2027 or later.

### Open case predictions (`work/case_predictions.csv`; `summary.json: case_predictions`)

28 predictions in 14 cases carry a check. None is resolved. No prediction lacks a check.

| null | count |
|---|---|
| no null available: series not yet released (GAIA:G, no Gaia epoch data in the case) | 16 |
| no null available: too few placements (OS-0001 P3; OS-0036 P2 on GAIA:G) | 2 |
| null computed | 10 |

17 of the 28 are on GAIA:G. For 16 of them the case holds no Gaia epoch series at all, so nothing can be
said about how discriminating they are. That is 57% of Oddsky's open sealed predictions.

The 10 with a null:

| case | id | series | stated p | p0 | placements (true / n) | expected bits | |
|---|---|---|---|---|---|---|---|
| OS-0001 | P1 | AAVSO:V | 0.88 | 0.929 | 12 / 12 | 0.02 | cannot discriminate from persistence |
| OS-0001 | P2 | AAVSO:V | 0.40 | 0.786 | 10 / 12 | 0.50 | |
| OS-0003 | P1 | AAVSO:V | 0.85 | 0.024 | 11 / 490 | 3.95 | |
| OS-0003 | P2 | AAVSO:V | 0.55 | 0.016 | 3 / 243 | 2.28 | |
| OS-0003 | P3 | AAVSO:V | 0.25 | 0.004 | 0 / 243 | 1.18 | |
| OS-0015 | P1 | ZTF:ZTF_r | 0.75 | 0.101 | 8 / 87 | 1.71 | |
| OS-0015 | P2 | ZTF:ZTF_r | 0.70 | 0.400 | 5 / 13 | 0.27 | |
| OS-0036 | P1 | AAVSO:V | 0.70 | 0.017 | 0 / 57 | 3.24 | |
| OS-0036 | P3 | AAVSO:I | 0.60 | 0.379 | 10 / 27 | 0.14 | |
| OS-0036 | P4 | AAVSO:I | 0.65 | 0.481 | 12 / 25 | 0.08 | cannot discriminate from persistence |

- OS-0001 P1 ("no renewed fading": the 2027 median less than 0.05 mag fainter than the 2026 one, p =
  0.88): all 12 earlier placements passed. If it comes true it should not move the case.
- OS-0003 (the next EE Cep eclipse) and OS-0015 P1 are real tests: timed windows where the star is
  rarely found.
- OS-0036 P1 has p0 = 0.02 with 0 of 57 placements true. Its own statement gives the level at sealing as
  13.18 and the threshold is 13.35: the star was already fading, and the test is whether it fades 0.17 mag
  more. As with the microlensing packet, the 3.2 bits are measured against the star's whole history and
  overstate the test.
- OS-0001 P2 says 0.40 where persistence says 0.79: its information is in expecting the check to fail.

## Controls (`summary.json: controls`; (a) and (b) also in `tests/test_nullforecast.py`)

**(a) Flat star.** Constant, white noise sigma 0.02 mag, 4 points a night, 2,000 nights, 30-day windows.
"Median fainter than baseline by more than 3 sigma": 0 of 127 placements, p0 = 0.008. "Amplitude under
5 sigma": 132 of 132, p0 = 0.993. As required. (With one point a night the amplitude control would be
lower: the range of 30 single points reaches 5 sigma now and then. The grader's nightly medians of 4
points do not.)

**(b) Periodic eclipse.** One point a night for 3,000 days, a 0.5 mag eclipse 4 days wide every 100 days.
Check: "faintest night fainter than 12.25 in a window centred on the next eclipse".

| window | p0 | placements (true / n) | bits if a 0.9 forecast comes true |
|---|---|---|---|
| 10 days | 0.147 | 87 / 595 | 2.61 |
| 20 days | 0.295 | 87 / 296 | 1.61 |
| 50 days | 0.740 | 87 / 117 | 0.28 |
| 100 days | 0.983 | 57 / 57 | -0.13 |

A short window earns credit; a window as long as the period earns none. As required. The 10-day value is
about (window + eclipse) / period = 0.14.

**(c) Shuffle.** Give each of the 39 scored forecasts the p0 of a random other one, 10,000 times. The
persistence Brier goes from 0.419 to a mean of 0.447 (5th to 95th percentile 0.341 to 0.551). 67% of
shuffles are worse than the real assignment. So the control passes on average and only weakly: a third of
random assignments do as well or better. The null's p0 carries little information about these outcomes.
That agrees with its Brier being worse than 0.5, and it is the main reason not to lean on the skill
numbers above.

## Limitations

- **One run per agent.** Each agent ran each trial once. Nothing here separates an agent from its luck.
- **The null is one of many, and here a weak one.** It is a climatology of the star's whole record, not
  "the same as last month". The hindsight stars were chosen because something was about to happen or was
  happening, which is when the long-run record misleads most. A last-value null, a periodic null (fold on
  the star's own period) and a 0.5 null would each give different skill. Against 0.5, the one alternative
  computed here, pooled skill falls from 0.65 to 0.41.
- **Small n.** 39 forecasts on 4 stars; 2 stars per trial. The intervals are ranges over a handful of
  star combinations.
- **Correlated forecasts.** Forecasts on one star share its fate, and agents wrote near-duplicates (Fable's
  P1 and P3 on EE Cep differ by a threshold). Bits add across them as if they were independent. They are
  not: 59.6 bits is an upper reading.
- **Sliding windows overlap.** The step is half a window, so neighbouring placements share data, and n is
  not a count of independent trials. p0 is less certain than (k + 1) / (n + 2) suggests. A null of 0.004
  from 0 of 243 should be read as "rare", not as 1 in 250.
- **Selection.** A null exists only where the series is long and dense. The 12 graded forecasts without
  one have a worse Brier than the 39 with one, and they sit on the two stars nobody has classified.
- **Uneven sampling.** Placements with fewer than 3 points are dropped. For AAVSO series most placements
  are dropped (for EE Cep, 3,214 dropped against 542 kept for one check), and the kept ones favour epochs
  when observers were watching, which for an eclipsing star means eclipses. This pushes p0 up for
  "faint in the window" checks, against the agents.
- **Expected bits assume the forecaster is right.** A stated 0.9 against a null of 0.98 scores 0.14 bit.
  The 0.1-bit flag catches forecasts that agree with persistence, not forecasts that are merely timid.
- **Not refereed.** No second investigator has re-derived these numbers.

## What should change in Oddsky

1. **Report p0 next to every graded forecast.** `trials/score.py` should store p0, n and the bits for each
   prediction, and the scorecard should show the agent's Brier beside the persistence Brier and 0.5, on
   the same forecasts. A Brier score alone should not be printed. "Null not available" is a value, with its
   count.
2. **Compute the null at registration.** `register_prediction` can compute p0 from the case's data at that
   moment and store it in the Prediction with the expected bits. A prediction under 0.1 bit is still
   allowed, and is labelled "cannot discriminate from persistence".
3. **Change the definition of `validated`.** "A sealed prediction came true" becomes: a sealed prediction
   came true whose persistence null, computed at sealing, was at most 0.2 (or, for a prediction that the
   check will fail, at least 0.8). A prediction with no null does not validate by itself; the case page
   says "came true; could not be tested against persistence". The threshold of 0.2 is a proposal, not a
   result of this audit.
4. **Add a last-value null before trusting any skill number.** The microlensing star shows the
   climatological null gives credit for knowing the present (14.0 bits there). A second null (the check evaluated on the
   last window of the same length before the cutoff) should be preregistered and run on the same 39
   forecasts before the first is adopted. A forecast should be scored against the stronger of the two.
5. **Ask for one timed forecast per hindsight packet.** The forecasts that beat the null were windows of
   10 to 50 days on a predicted event. The investigator prompt should ask for at least one check whose
   window is short against the star's own timescale.
6. **The 16 Gaia predictions need a null on release day.** When the series arrives, compute p0 from the
   part of it outside each prediction's window and baseline before reading the outcome, and publish both.
   Until then the casebook should say that 16 of its 28 sealed predictions have unknown discriminating
   power.
7. **Count stars, not forecasts.** Any summary of forecast skill should state the number of stars and
   resample stars. Two hindsight stars per trial cannot support a per-trial claim; a trial meant to
   measure forecasting needs on the order of ten, with records long enough for a null.

## Files

- `scripts/01_audit.py`: the whole audit. `uv run python hunts/H-0022/scripts/01_audit.py`, about 20
  seconds, no network. Two runs give byte-identical outputs.
- `work/trial_forecasts.csv`: one row per trial forecast with a check (65).
- `work/case_predictions.csv`: one row per open case prediction with a check (28).
- `work/summary.json`: every table above.
- `src/oddsky/analysis/nullforecast.py`, `tests/test_nullforecast.py` (8 tests, pass).
