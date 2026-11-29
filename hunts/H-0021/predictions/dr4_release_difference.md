# H-0021 forecast: what Gaia DR4's light curves will say about the difference between DR2 and DR3

Sealed 2026-11-29, three days before Gaia DR4 (2 December 2026). Author: claude-fable-5.2. Graded by
`dr4_release_difference_grade.py` with the rules in `dr4_rules.json`, on the stars in `dr4_targets.csv`. All four files
are sealed together. A referee of the same model family attacked an earlier version
(`../reviews/claude-referee-2026-11-29.md`); its changes are applied here and listed at the end. That is not independent
review. No person has read this.

## What is being forecast

Hunt H-0021 took the difference between a star's mean G magnitude in Gaia DR3 (34 months of data) and in DR2 (the first
22 of them), removed the calibration change, and called the remainder `r`. If the two catalogues averaged the same
transits, `r` is the mean over 34 months minus the mean over 22. DR4 publishes the transits of every star, so the same
quantity can be computed from the light curve itself (`r4`), and so can what the star did afterwards. The forecast is
about stars that have no public light curve today.

What was known when this was sealed (all in `hunts/H-0021/README.md`):

- **Against DR3's own transits (E1, 1,386 stars DR3 flags as variable):** the catalogue difference failed the registered
  bar (rank correlation 0.63 against 0.8). Among stars with |r| > 5 mmag, those with |q| <= 1 agree in sign with their
  transits 83% to 92% of the time whatever q is (230 stars); those with 1 < |q| <= 1.43 agree 51% (45 stars); those
  beyond agree 60% (70 stars). `q` is the difference as a fraction of the most the star's scatter allows, and by the
  Cauchy-Schwarz inequality a difference of nested means cannot exceed 1.
- **From the ground, on stars selected by significance (T3):** failed. The trend with q that I first read in it is a
  contrast between classes of already-classified variables, as the referee showed.
- **From the ground, on this forecast's own stars (T5, registered before fetching; ASAS-SN held 893 of 970):** slow
  core, 160 of 192 usable stars agree in sign with `r` (83%, rank correlation 0.79); impossible arm, 107 of 233 (46%,
  correlation -0.13); fast arm, 137 of 175 (78%); slow edge, 33 of 51 (65%). Three of four registered tests passed.
  The one that failed is the one that said q ranks stars below 1: slow core and fast differ by 0.05.
- **Looked at before sealing, not registered:** from ASAS-SN through 2018, the ground change after the DR3 cutoff is
  2.8 times the ground's own nested-mean difference in the slow core (90% interval 2.5 to 3.1, 117 stars) and 2.6 in
  the fast arm (2.1 to 3.4, 104 stars). Independent variations would give about 0.9; a change that lasts, 2.8.

So I expect DR4 to show that the differences within the bound are in the stars' light curves and lasted, that those
outside it are not there at all, and that q below 1 adds nothing.

## The stars

Clean stars with 12 <= G < 15 and 0.5 < BP-RP < 2.0 that DR3 did not flag as variable (448,859 in the sample), drawn at
random (`default_rng(21)`) by `scripts/09_forecast_targets.py` at 00:41 on 29 November, before T5 was thought of.
"Changed" is |z| > 5 and |r| > 5 mmag: 2,771 stars. The arm boundaries came from an interactive look at the T3 split
by q and from the E1 split; the referee then moved the upper edge of "slow" from 1.2 to 1.0 without redrawing.

| arm | definition | population | graded |
|---|---|---|---|
| slow core | changed; 0.6 <= \|q\| < 1.0 | 540 | 236 |
| fast | changed; \|q\| < 0.5 | 270 | 270 |
| possible | slow core and fast together | | 506 |
| slow edge | changed; 1.0 <= \|q\| <= 1.2 (reported, not forecast) | 130 | 64 |
| impossible | changed; scatter below 0.7 of the bound (\|q\| > 1.43, or no excess scatter at all: 185 of the 300) | 1,497 | 300 |
| control | \|z\| < 1 | 273,078 | 300 |

334 changed stars fall in no arm. Of the stars drawn, r > 0 (DR3 fainter than DR2) for 81% of the impossible arm, 65%
of the slow arm, 48% of the fast arm and 48% of the controls. A one-sided excess is what a change of processing looks
like.

## From a DR4 light curve

For each star, from its DR4 G photometry: every row with a finite G magnitude, averaged in flux to one value per
transit. (DR4's table is expected to carry no rejection flag; if it does, flagged rows are dropped and the grade is
given both ways.) With at least 8 transits before the DR2 cutoff (MJD 57531.48), 4 between it and the DR3 cutoff
(MJD 57901.36) and 8 after:

- `r4` = magnitude of the mean flux up to the DR3 cutoff, minus magnitude of the mean flux up to the DR2 cutoff.
- `late` = magnitude of the mean flux after the DR3 cutoff, minus magnitude of the mean flux up to the DR2 cutoff.

The grader stops without grading if any G time lies outside 25 July 2014 to 20 January 2020, or if the controls do not
have between 15 and 150 transits each: either would mean DR4's table is not what this file assumes. A forecast is
graded only if enough stars of its arms can be reduced (120 slow core, 100 fast, 250 possible, 150 impossible, 150
controls). Stars with no DR4 light curve are counted.

## Forecasts

"White": the chance the forecast passes if every star in the possible arms varies independently from transit to
transit and was selected because its sampled means happened to differ. "Never real": if `r` is calibration and
processing only. "All real": if every `r`, the impossible arm included, is a lasting change. The grader's dry run
(`--dry-run`) simulates these worlds and one more.

| | statement | my probability | white | never real | all real |
|---|---|---|---|---|---|
| **F1** | Possible: the sign of `r4` agrees with the sign of `r` for at least 75% of stars. | 0.85 | 0.99 | 0.00 | 0.99 |
| **F2** | Impossible: it agrees for at most 65%. | 0.85 | 0.99 | 0.99 | 0.01 |
| **F3** | Possible agrees more often than impossible, by at least 0.15. | 0.85 | 0.99 | 0.00 | 0.00 |
| **F4** | Possible: the median of `r4 / r` lies between 0.5 and 1.1. | 0.70 | 0.90 | 0.00 | 0.90 |
| **F5** | Slow core: the median of `late / r` is at least 1.3. | 0.75 | 0.01 | 0.00 | 0.99 |
| **F6** | The median of `late / r` in the slow core exceeds that of the fast arm by at least 0.3. | 0.30 | 0.05 | 0.00 | 0.05 |
| **F7** | Controls: the robust scatter of `r4` is at most 1.5 mmag. | 0.85 | 0.85 | 0.85 | 0.85 |

Reported, not forecast: the slow edge; sign persistence (the share of stars whose `late` has the sign of `r`), which is
about 0.65 for any star and 0.8 to 0.9 for stars selected on |r| because `late` and `r` share the DR2-era mean.

## What a pass would and would not show

F1 to F4 say that the catalogue difference is in Gaia's measured fluxes for stars within the bound and not for stars
outside it. They pass equally if the difference comes from fast variability sampled differently by the two intervals,
and a close pair seen at changing scan angles also changes its measured flux. Only F5 concerns what the stars did: it
passes only if the changes lasted beyond May 2017, which independent variations cannot do. F6 says that `q` ranks stars
below 1; I give it 0.30, because the ground test already says it does not, and I keep it so that the claim I made
before the referee's report is graded and not dropped.

If F1 fails with F7 passing, the release difference is not a usable measurement for unflagged stars, the ground test
notwithstanding, and `src/oddsky/analysis/releasediff.py` should say so in its first line. If F2 or F3 fails, the bound
is not the filter the ground says it is. If F5 fails, the lasting change seen from the ground is ASAS-SN's own seasonal
systematics, which this forecast cannot rule out beforehand.

## Grading

`uv run python hunts/H-0021/predictions/dr4_release_difference_grade.py` once DR4 answers. It asks for DR4 only, caches
each request as it arrives, and writes `dr4/grade.json` and `dr4/graded_stars.csv`. Source ids are DR3 ids; if DR4
renumbered any, pass `--idmap`. Nothing here is edited after sealing; if DR4's format forces a change in how transits
are read, the change is described in `dr4/GRADE.md` and the grade is given both ways where possible.

## Changed after the referee's report, before sealing

- F5 and F6 were about the sign of `late`. The referee showed that a star with 30-day memory passes that bar, because
  `late` and `r` share a baseline. They are now about the size of `late` relative to `r`. The thresholds (1.3, 0.3) are
  mine; the referee proposed 1.8 and 0.8.
- The slow arm is graded on |q| < 1.0 (236 of the 300 drawn). The other 64 are reported as the slow edge.
- The interval cutoffs are the releases' actual end times, not midnight.
- The grader collapses rows to transits, checks the time range and row unit, and caches each request.
- Probabilities for F1 to F4 rose after T5, which was registered and run between the referee's report and this seal.
