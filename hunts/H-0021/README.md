# H-0021: a superseded catalogue is an epoch

Opened 2026-11-28, measured 2026-11-29. Preregistered in `PREREGISTRATION.md` (five dated amendments; the first two
were written before anything was measured, the third and fourth after a development run on 79 of the 583 pixels, the
fifth after the referee's report; each says what was known when it was written).

**Status.** One investigator. Of five tests registered before the measurement, one passed and four failed. A sixth,
registered after a referee's report and run on stars the first five could not reach, passed three of its four parts. A
forecast for Gaia DR4 is in `predictions/` (sealed by the commit that added this file; `docs/SEALS.md`). One referee of
the same model family attacked the hunt and the forecast (`reviews/claude-referee-2026-11-29.md`) and changed both;
that is not independent review. No person has read it. Nothing here has been sent anywhere, and no star is named.

## Question

Gaia DR2 gives each star one mean G magnitude from July 2014 to May 2016. DR3 gives one from July 2014 to May 2017. The
second interval contains the first. Is the difference of the two, for a star with no published light curve, a
measurement of how its brightness changed?

The Gaia photometry papers advise against comparing releases star by star (Riello et al. 2021). A literature pass found
the idea used for a handful of cataclysmic variables (Inight et al. 2022) and declined for quasars (Souchay et al.
2022), and no calibrated method (`docs/mandate/digests/prior_art_release_diff.md`). Gaia DR4, on 2 December 2026,
publishes every star's transits and makes this unnecessary for Gaia. That is why it was worth doing in the four days
before: the method can be graded exactly, once.

## Summary

- **The difference can be measured to 0.6 mmag** (13 < G < 15) after removing the calibration change between the
  releases. That passed (T1).
- **It is not the clean difference of nested means it was taken to be.** Against DR3's own transits for 1,386 variable
  stars, rank correlation 0.63 where 0.8 was required (E1, failed).
- **Selecting stars by how significant the difference is finds sampling noise and pipeline artefacts.** Of the 300 most
  significant stars, the 248 the ground could measure agree in sign 70% of the time and show about an eighth of the
  change (T3, failed).
- **No population result.** T2 and both halves of T4 failed; the apparent excess of changing M dwarfs is the
  calibration failing at red colours.
- **One thing works, and it is a bound, not a ranking.** A difference of nested means cannot exceed what the star's own
  scatter allows (`|q| <= 1`). Among 448,859 stars DR3 does not flag as variable, 2,771 have a significant difference
  above 5 mmag; 957 of them are within the bound. A ground test registered beforehand on those stars (T5): within the
  bound, 83% agree in sign with ASAS-SN (160 of 192, rank correlation 0.79); outside it, 46% (107 of 233), which is
  chance. The part of T5 that said `q` ranks stars below 1 failed.
- **The changes within the bound lasted**, in ground photometry through 2018 (looked at before sealing the forecast, not
  registered): about two stars in a thousand that DR3 calls constant shifted their mean brightness by more than 5 mmag
  between 2014-16 and 2016-17 and stayed shifted.
- **A by-product gave one usable fact.** The catalogues also count the transits matched to each star. OS-0014, which
  vanished for three months in 2017, gained 3 where its neighbours gained 9. As a search, that signature has a
  false-alarm rate of 2,300 per million stars and found nothing in 30 stars vetted; for a star already known to have
  vanished, it shows that Gaia was looking (`cases/OS-0014`, claims C30 to C36).

## Data (`scripts/01_fetch.py`)

HEALPix level-5 pixels in a seeded random order; the first 920 positions were visited, 337 dropped as lying within 20
degrees of the Galactic plane (amendment 1: the mirror could not answer them), 583 fetched, none failed. Every Gaia DR3
source with G < 15 and its DR2 match from `dr2_neighbourhood`. The ESA archive was closed for DR4; the tables came from
the ARI Heidelberg and AIP Potsdam mirrors.

| | stars |
|---|---|
| DR3 sources with G < 15 | 695,300 |
| with exactly one DR2 match, itself matched once, within 0.25" | 615,483 |
| clean (RUWE < 1.4, no multiple peaks, not a duplicate in either release, a colour, flux excess within 3 sigma, enough observations) | 524,267 |
| primary sample, 12 <= G < 15 | 476,253 |

All of `work/measure.json`. The pixel tables (183 MB) are not committed; `01_fetch.py` rebuilds them.

## The statistic (`src/oddsky/analysis/releasediff.py`, `scripts/02_measure.py`)

- `m = G3 - G2`. Its median is -8.5 to -12.7 mmag, depending on magnitude: the two releases are on different systems.
- `r = m - c`, where `c` is the median of `m` in cells of 0.1 mag in G and in BP-RP, plus the median of the remainder
  in each sky pixel.
- `z = r / sqrt(sigma_phot^2 (1/n2 - 1/n3) + floor^2)`: the difference against measurement noise.
- `q = r / (A sqrt((n3 - n2)/n2))`, where `A` is the star's scatter in DR3 beyond measurement noise: the difference as a
  fraction of the largest one that scatter allows. A step at the DR2 boundary gives |q| = 1, a linear trend 0.83,
  independent variations about 0.17 (`tests/test_releasediff.py` checks each on simulated stars).

Three things the referee measured on the E1 stars, which qualify `q` (`reviews/claude-referee-2026-11-29.md`, attack
2): the catalogue means are weighted means; DR3's flux error behaves like a clipped estimate, so that for 15% of
variables `A` is under half the rms of the star's own transits; and counting CCD observations where transits are
meant understates the added fraction by about 10%, which makes |q| about 5% too large.

Amendment 2 replaced the first form of z before anything was computed: it had divided by the star's own scatter, which
cannot grow large for a slow change, and had counted CCD observations where transits are what a star's variability
averages over.

## Tests

### T1, precision: passed

The robust scatter of `r` among the quiet third of stars, by magnitude (`work/measure.json: T1`):

| G | stars | scatter of r (mmag) |
|---|---|---|
| 12.0-12.5 | 6,827 | 1.82 |
| 12.5-13.0 | 11,606 | 1.97 |
| 13.0-13.5 | 19,731 | 0.69 |
| 13.5-14.0 | 28,365 | 0.59 |
| 14.0-14.5 | 38,859 | 0.57 |
| 14.5-15.0 | 53,362 | 0.68 |

The bar was 5 mmag. Brighter than G = 13 the scatter triples, where Gaia changes its observing mode.

The tails are not noise. 3.5% of primary stars have |z| > 5 (8,014 positive, 8,812 negative), where Gaussian noise would
give 0.3 stars in the whole sample. The rest of this page is about what those 16,826 are.

### E1, the transits themselves: failed

Added in amendment 4, before it was run. VizieR holds DR3's transit photometry for stars DR3 flagged as variable. For
1,500 of them drawn at random from the first 100 pixels, `r_epoch` is the same quantity computed from the transits:
mean of all, minus mean of those before the DR2 cutoff (`scripts/05_epochs.py`, `work/e1.json`). 1,499 were fetched and
1,386 had at least 8 transits in each part.

| | required | all 1,386 | clean only (1,114) |
|---|---|---|---|
| Spearman's rho between r and r_epoch | >= 0.8 | 0.63 | 0.72 |
| slope of r on r_epoch | 0.8 to 1.2 | 0.79 | 0.86 |
| sign agreement where \|r_epoch\| > 5 mmag | >= 90% | 88.6% (245 stars) | 92.5% (212) |

All three miss for the full sample. The rule written beforehand applies: nothing downstream is read as a brightness
change. The difference between the two (robust scatter 1.9 mmag) is three times the noise floor of quiet stars, so DR2
and DR3 did not treat a variable star's observations alike.

What the catalogue difference does carry, looked at afterwards (exploratory; `scripts/10_explore.py`,
`work/explore.json`):

| stars selected by | n | sign agrees with transits | median r_epoch / r |
|---|---|---|---|
| \|r\| > 5 mmag | 349 | 79% | 0.59 |
| \|r\| > 5 mmag and \|q\| <= 1 | 230 | 90% | 0.85 |
| \|r\| > 10 mmag and \|q\| <= 1 | 108 | 94% | 0.91 |
| \|r\| > 5 mmag and 1.0 < \|q\| <= 1.43 | 45 | 51% | 0.05 |
| \|r\| > 5 mmag and \|q\| > 1.43 | 70 | 60% | 0.04 |
| \|q\| > 1.43, any r (scatter too small for the difference) | 87 | rho = 0.22 | |

The break is at |q| = 1, where the inequality puts it, and not at 1.43, where I had first put the line to allow for
noise in `A`. Below 1 the agreement does not depend on q (83%, 92%, 92%, 91% in four bins): against a star's own
transits, all q contributes is the cut at 1. The referee found this; `10_explore.py` now reproduces it.

### T2, slow against fast: failed

DR3's own classes for the 29,102 stars it flags as variable; 26,147 have a class and a `q`
(`scripts/03_classes.py`, `work/t2.json`).

| class | stars | median \|q\| |
|---|---|---|
| young stellar objects | 90 | 0.54 |
| solar-like (spots) | 16,042 | 0.44 |
| RS CVn | 2,562 | 0.36 |
| long-period variables | 1,055 | 0.30 |
| delta Scuti, gamma Doradus | 3,886 | 0.28 |
| Cepheids | 13 | 0.18 |
| eclipsing binaries | 1,896 | 0.16 |
| RR Lyrae | 467 | 0.15 |
| independent variations (expected) | | 0.10 |

Long-period variables against RR Lyrae and eclipsing binaries together: 0.295 against 0.158, a ratio of 1.87 (90%
interval 1.74 to 1.99). The bar was 2. The order of the classes is the order of their timescales, and the difference is
not in doubt (rank test p = 6e-61), but the test was a threshold and the threshold was missed. With the statistic as
first registered the ratio is 1.93, and on clean stars only 1.76: a failure either way.

### T3, the sky: failed

The 150 primary stars with the largest z, the 150 with the smallest, and 150 controls, in ASAS-SN V
(`scripts/04_ground.py`, `work/t3.json`). ASAS-SN held a light curve for 413 of the 450; 37 had no source and are not
counted. For each, the same quantity from the ground: mean over the DR3 interval minus mean over the DR2 interval, per
camera on nightly medians.

- Usable (ground error below 0.4 |r|): 248 of 300.
- Sign agrees with r: 174, or **70%**. The bar was 80%. It is not chance (p = 9e-11), and it is not a pass.
- The ground change is 0.13 of Gaia's on average (slope), rho 0.35.
- Controls (131): median -0.05 mmag, scatter 1.8 mmag, 48% positive. The ground measurement is unbiased for quiet stars.

229 of the 248 are stars DR3 flags as variable, with a median |r| of 43 mmag. The most significant differences belong
to large-amplitude variables whose two sparsely sampled Gaia means differ because they caught different phases. That
is real in Gaia's data, which is why E1 half-agrees, and it is not a change in the star, which is why the ground, with
hundreds of nights, does not see it. Selecting on z was the wrong design, and it was mine. (With the statistic as first registered the selection would
have been almost entirely different stars, 26 of 300 in common, and T4 fails the same way: p = 0.16 for giants, 28.7%
against 1.3% for dwarfs.)

Split by `q` afterwards (exploratory, `scripts/10_explore.py`, `work/explore.json`):

| \|q\| | stars | sign agrees with the ground | median ground / Gaia | rho |
|---|---|---|---|---|
| below 0.2 | 21 | 48% | -0.04 | -0.21 |
| 0.2 to 0.4 | 85 | 56% | 0.02 | -0.05 |
| 0.4 to 0.6 | 48 | 71% | 0.17 | 0.25 |
| 0.6 to 1.0 | 76 | 89% | 0.42 | 0.70 |
| above 1.0 | 18 | 78% | 0.31 | 0.65 |

This is the separation `q` was derived to make, and the referee showed what carries it (attack 4; reproduced in
`work/explore.json: t3_by_class`). It is a contrast between classes DR3 had already assigned:

| DR3 class | stars | sign agrees with the ground | median \|q\| |
|---|---|---|---|
| RS CVn (spotted) | 65 | 97% | 0.81 |
| long-period variables | 22 | 77% | 0.62 |
| eclipsing binaries | 66 | 58% | 0.35 |
| RR Lyrae | 65 | 57% | 0.32 |

Within a class there is no trend with q (eclipsing binaries 60%, 38%, 64% across three bins of |q|; RR Lyrae 55%, 62%,
60%). And because these stars were selected on z, |r| hardly varies among them, so q is close to the reciprocal of
amplitude (rank correlation -0.71), and amplitude alone predicts agreement as well. So the table says that spotted
stars keep, from the ground, the change Gaia's two means show, and pulsators and eclipsers do not. That is slow against
fast, on stars whose class was already published. It is not evidence that `q` ranks stars DR3 did not flag. T5 below
is the test of that.

### T4, where slow change lives: failed twice

Clean primary stars DR3 does not flag, |b| > 20 degrees, parallax over error above 10 (`work/measure.json: T4`).

| group | stars | with \|z\| > 5 |
|---|---|---|
| giants above M_G = -1 | 436 | 6 (1.4%) |
| clump giants | 21,033 | 181 (0.9%) |
| main sequence, BP-RP > 1.8 | 6,719 | 2,022 (30.1%) |
| main sequence, 0.5 < BP-RP < 0.8 | 19,356 | 267 (1.4%) |

(a) Giants: one-sided p = 0.18. Failed.

(b) M dwarfs against F and G dwarfs: the p-value is zero and the result is void. Amendment 3 fixed the check before
running it: a calibration error moves `r` without touching the star's scatter. The median `r` of the M dwarfs in steps
of 0.05 in colour runs from +0.3 to -15.7 mmag, against a star-to-star scatter of 2.2 mmag, and within the group `r`
follows absolute magnitude (rank correlation -0.52, not a registered check). The second registered check went the
other way: among the M dwarfs |r| and excess scatter correlate at 0.61, above the 0.2 below which the amendment would
have called it calibration alone. The first check voids the test under the amendment's rule (it said "or"); the M
dwarfs are not shown to be quiet. Redder than BP-RP = 2.2, and bluer than 0.5, the calibration cells
hold too few stars and fall back to a value that is wrong for them (`figures/calibration_or_stars.png`,
`figures/cmd_slow_change.png`). An early run on 79 pixels had shown 84%; with seven times the stars it is 30%; what
shrinks as the calibration improves was calibration.

Across all five groups, between 51% and 69% of the unflagged stars with |z| > 5 scatter too little for their difference
to be a nested mean (`work/diagnose.json`). Most of the tail is the two pipelines disagreeing.

### T5, the ground test on the right stars: three of four passed

Registered in amendment 5 after the referee's report and before any of it was fetched. The stars are the forecast's
own arms, drawn earlier for another purpose: stars DR3 does not flag, 12 <= G < 15, 0.5 < BP-RP < 2.0, with |z| > 5 and
|r| > 5 mmag. ASAS-SN held a light curve for 893 of the 970 (`scripts/11_ground_arms.py`, `work/t5.json`). Same
reduction and the same usable rule as T3.

| arm | usable | sign agrees with the ground | 90% interval | median ground / Gaia | rho |
|---|---|---|---|---|---|
| slow core (0.6 <= \|q\| < 1.0) | 192 | 160 (83%) | 78-88% | 0.46 | 0.79 |
| fast (\|q\| < 0.5) | 175 | 137 (78%) | 73-83% | 0.31 | 0.45 |
| slow edge (1.0 <= \|q\| <= 1.2) | 51 | 33 (65%) | 52-76% | 0.13 | 0.32 |
| impossible (scatter too small for the difference) | 233 | 107 (46%) | 40-52% | -0.02 | -0.13 |

| | registered bar | observed | |
|---|---|---|---|
| T5a | slow core agrees for at least 75% | 83% | passed |
| T5b | impossible agrees for at most 62% | 46% | passed |
| T5c | slow core minus impossible at least 0.15 | 0.37 | passed |
| T5d | slow core minus fast at least 0.10 | 0.05 | failed |

Controls (95 with a ground value): median +0.1 mmag, scatter 1.5 mmag, 55% positive.

What this shows: for stars with no public light curve, a catalogue difference that fits inside the star's own scatter
is confirmed from the ground four times in five, and one that does not fit is a coin toss. What it does not show: that
`q` orders stars within the bound (T5d), or how large the changes are (the ground sees a third to a half of Gaia's `r`,
which is what selecting on |r| and ASAS-SN's 16" pixels would each do).

**Did the changes last?** (exploratory, run before the forecast was sealed; `scripts/12_ground_late.py`,
`work/ground_late.json`). ASAS-SN V continues to late 2018. For usable stars whose ground and Gaia differences agree,
the ground change after the DR3 cutoff over the ground's own nested-mean difference has a median of 2.8 in the slow
core (90% interval 2.5 to 3.1; 117 stars) and 2.6 in the fast arm (2.1 to 3.4; 104 stars). Independent variations give
about 0.9, because the two differences share the early mean; a step that stays gives 2.8. ASAS-SN's own
season-to-season systematics would also look like a lasting step, so this is a reason for forecast F5, not a result.

**Who are they?** (`work/changed_population.json`) 957 of 448,859 unflagged stars, 2.1 per thousand, with a median |r|
of 7 mmag and a median scatter of 15 mmag where the whole sample has 1.7: low-amplitude variables below DR3's
flagging, whose mean moved. Nothing here says what kind.

## The transits that are not there (exploratory, `scripts/07_missing_transits.py`, `scripts/08_vet_missing.py`)

The catalogues count matched transits: `matched_observations` in DR2, `matched_transits` in DR3. For 479,172 stars of
G = 11-15 in fields with even coverage, the number gained was compared with the 30 nearest stars.

- 1,105 gained at least 5 fewer than their neighbours: 2,306 per million.
- The duplicate flag turned on between the releases for 0.84% of all stars.
- 30 stars have OS-0014's full signature (5 or more short, the flag turned on, clean, mean G unchanged): 63 per million.
- ASAS-SN covers 28 of the 30 through the added year. None shows a night more than 1 mag below its median, or a
  non-detection. Two have no ASAS-SN source.

So the signature is common enough that it cannot find vanished stars in DR2 and DR3 without help. OS-0014 itself lies
12 degrees from the plane, outside this sample. Its case stands on four other instruments and on the dates: the
scanning law puts the missing transits inside the event. With DR4 the comparison can be made transit by transit against
neighbours observed in the same scan, which is a different and much sharper test (`docs/agenda.yaml`, A-007).

> **Correction, 2026-11-29 evening.** The ASAS-SN check in this section ("None shows a night more than 1 mag below its
> median") is void. The same service and rule, applied to OS-0014 itself in hunt H-0024, show a flat line through its
> occultation. A flat Sky Patrol light curve does not show that a star did not dim. The 30 stars are untested, not
> cleared. The sealed OS-0014 forecast quotes this check; see `cases/OS-0014/predictions/NOTES_after_sealing.md`.

## What Oddsky got wrong here, and what caught it

- **The first statistic was mis-derived** (z of order 10 for a trend; the true bound is about 5). Caught by writing the
  simulation test before the measurement. Amendment 2.
- **An early look made M dwarfs the headline.** Caught by fixing a calibration check before running it, and by the full
  sample. Amendment 3.
- **T3 selected on the wrong statistic.** Not caught in advance. The test failed, which is what a test is for.
- **I read the split of T3 by q as a dose-response.** The referee showed it is spotted stars against pulsators and
  eclipsers, with no trend inside a class. The first draft of this page and of the forecast said otherwise.
- **I put the bound at 1.43 to allow for noise.** The referee showed from E1 that the break is at 1.0, and that 64 of
  the 300 "slow" targets sat in the slice that behaves like the impossible arm.
- **Two forecasts did not measure what they said.** "The change continued" was graded by a sign that 30-day noise
  shares, because both differences subtract the same early mean. Caught by the referee simulating it.
- **The first draft omitted a registered check that went against its reading** (the 0.61 under T4b). Caught by the
  referee.
- **The float-id check written the same day assumed real Gaia ids are multiples of 1024 one time in 1024.** They end in
  seven zero bits. Caught by running it on this hunt's real ids before reporting anything.

## Forecast

`predictions/dr4_release_difference.md`, sealed 2026-11-29 with its target list, rules and grader: 1,170 stars DR3 did
not flag. Seven forecasts with probabilities, each beside its chance in three rival worlds. F1 to F4: the differences
within the bound are in the stars' DR4 light curves and those outside it are not. F5: the changes lasted beyond May
2017 (0.75). F6: `q` ranks stars below 1 (0.30; kept so that the claim I first made is graded).

## Limits

- One sample of pixels whose first-listed star lies at |b| > 20 degrees (4% of the stars lie between 17.8 and 20),
  G < 15. Nothing about crowded fields or faint stars.
- The interval boundaries used for E1, T3 and T5 are MJD 57531.0 and 57901.0; the releases ended at 57531.48 and 57901.36.
  The referee found no transit in the half days among ten stars refetched. The forecast's grader uses the exact times.
- E1 and T3 tested stars DR3 already called variable. Only T5 tested the stars a search would want, with one ground
  survey whose pixels are 16" wide; two of its arms were chosen from a look at T3.
- T5 was designed after four tests had failed and a referee had reported. It was registered before its data were
  fetched, and it is the sixth test, not the first: a reader should weigh it as such.
- `q` needs excess scatter to exist. A slow change smaller than the single-observation noise has a z and no q, and
  this page shows z alone cannot be trusted.
- The calibration is unresolved at the colour extremes. The forecast keeps to 0.5 < BP-RP < 2.0.
- ASAS-SN V has season-to-season systematics of a few mmag; "usable" required the ground error to be below 0.4 |r|.
- Agreement with transits means the difference was in Gaia's measured fluxes. A close pair seen at changing scan angles
  also changes its measured flux.
- The splits of E1 and T3 were made after the fact. T5 tested the bound; it could not test the size of the changes or
  what the stars are.

## Where it goes

If the forecast holds, the bound is a way to tell which catalogue differences are real in any survey that publishes
releases over nested intervals with a mean, its error and a count, and the 957 stars are a list of slow, low-amplitude
changers nobody had flagged. If it fails, the module should say so in its first line and the idea is closed for Gaia
with a number attached. Either way the answer arrives on 2 December and costs one script.
