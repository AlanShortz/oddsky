# H-0021 preregistration: a superseded catalogue is an epoch

Written 2026-11-28, before the sample was fetched. What had been looked at by then: one sky pixel (HEALPix level 5, nested
index 5000, 939 stars with G < 15), for which the catalogue difference G(DR3) - G(DR2) had median -0.011 mag and an
interquartile range of 3.7 mmag. Nothing else.

## Question

Gaia DR2 publishes one mean G magnitude per star from observations of 25 July 2014 to 23 May 2016. Gaia DR3 publishes one
from 25 July 2014 to 28 May 2017. The second interval contains the first, so the difference of the two means is a measurement
of how the star's mean brightness in the added year differs from the first 22 months. For a star that changes linearly at
s mag/yr the difference is s x (1038 - 668)/2 d = 0.51 yr x s; for a star whose variations are fast and unrelated from one
transit to the next it is small and its size is predictable from the scatter that DR3 itself reports.

DR3 published light curves for about 12 million of 1.8 billion stars. For the rest, the catalogue everyone stopped using when
DR3 appeared is the only public timing information. Does the difference of the two releases measure real, slow brightness
changes of stars that have no published light curve, and what does it say about which kinds of star change slowly?

Gaia DR4 (2 December 2026) publishes the transit photometry of every source, so this particular measurement becomes
unnecessary for Gaia in four days. That is the reason to do it now: it is a method that can be graded exactly, once, by the
data it tried to anticipate. If it works it applies wherever only successive catalogues exist and no light curves do.

## Data and cuts (fixed in `scripts/01_fetch.py` and `scripts/02_measure.py`)

- Sample: 600 HEALPix level-5 pixels drawn without replacement by `numpy.random.default_rng(21)`, in that order (any prefix is
  a random sample of the sky). All Gaia DR3 sources with G < 15 in them, with their DR2 match from `dr2_neighbourhood`.
  Fetched from the ARI Heidelberg mirror, because the ESA archive is closed until DR4.
- One-to-one matches only: the DR3 source has exactly one DR2 neighbour, that DR2 source has exactly one DR3 neighbour in the
  sample, and they lie within 0.25 arcsec after proper-motion propagation.
- Clean stars: RUWE < 1.4 (DR3), `ipd_frac_multi_peak` <= 2, `duplicated_source` false in both releases, a BP-RP colour, and
  a corrected flux excess |C*| < 3 sigma_C*(G) (Riello et al. 2021, eqs. 6 and 18).
- Coverage: at least 70 G observations in DR2 and at least 30 more in DR3 than in DR2.
- Primary sample: 12 <= G < 15. Secondary (reported separately; gates and saturation make calibration harder): G < 12.

## Statistic

- `m = G3 - G2`.
- Calibration: `c` = the median of `m` over clean stars in cells of 0.1 mag in G3 and 0.1 mag in BP-RP (cells with fewer than
  50 stars are merged along colour), plus the median of the remainder in each sky pixel. `r = m - c`.
- Per-observation scatter from DR3 alone: `s3 = 1.0857 x sqrt(n3) x flux_error3 / flux3`.
- White expectation: `v_white = s3^2 x (1/n2 - 1/n3)`: what the difference of the two means would scatter by if the DR2
  observations were a subset of the DR3 ones and a star's deviations were independent from transit to transit.
- Floor: in each 0.5-mag bin, `f^2` = (robust scatter of `r` among the third of stars with the smallest `s3`)^2 minus their
  median `v_white`. It absorbs what changed in the processing between the releases.
- `z = r / sqrt(v_white + f^2)`. For white variability z is of order 1 whatever the amplitude. For a linear trend,
  `v_white` is about (0.82 s)^2 x (1/n2 - 1/n3) while r = 0.51 s, so z is of order 10 once the trend exceeds the floor.

## Tests

- **T1, precision.** In the primary sample the robust scatter of `r` among the quiet third is below 5 mmag in every 0.5-mag
  bin. Above 8 mmag anywhere: every result is reported as calibration-limited.
- **T2, timescale.** Among sources that DR3 classifies, the median |z| of long-period variables is at least twice the median
  |z| of RR Lyrae stars and eclipsing binaries taken together. If not, z does not separate slow from fast and no "slow"
  reading is made.
- **T3, the sky agrees.** Take the 150 clean primary stars with the largest z and the 150 with the smallest (most negative),
  and 150 controls with |z| < 1 matched in magnitude. From ground-based photometry that covers both intervals (ASAS-SN, ATLAS;
  whichever answers), compute the same quantity: mean magnitude over July 2014 to May 2017 minus mean over July 2014 to May
  2016. Among stars where the ground value has a standard error below 0.4 |r|: the sign agrees with r for at least 80%.
  Controls are reported; they should scatter about zero. Fewer than 40 usable stars: T3 is "not tested", not passed.
- **T4, where slow change lives.** Among clean primary stars that DR3 does not flag as variable, the fraction with |z| > 5 is
  larger (one-sided p < 0.01 each, binomial) for
  (a) giants more luminous than M_G = -1 than for clump-like giants with 0 < M_G < 1.5, both with 1.0 < BP-RP_0;
  (b) main-sequence stars with BP-RP > 1.8 than for main-sequence stars with 0.5 < BP-RP < 0.8.
  Absolute magnitudes from parallaxes with parallax/error > 10, no extinction correction (|b| > 20 degrees only).
  The reasons: pulsation and long secondary periods on the upper giant branch; spots and activity cycles in M dwarfs.

Everything else is exploratory and labelled so: maps over the colour-magnitude diagram, individual candidates, the secondary
sample, dependence on sky position.

## What is not claimed

- No individual star is called a fader or a brightener on z alone. With a million stars, 5-sigma tails of a distribution that
  is not Gaussian mean nothing by themselves. A star is a candidate only with ground-based confirmation, and nothing here is
  called new without the Librarian.
- The forecast for DR4 is written and sealed separately, after T1-T3, before 2 December 2026.

## What would make me drop the interpretation

T1 or T2 failing. A sign-agreement in T3 that is no better for the selected stars than chance. A dependence of `r` on the
number of observations or on ecliptic latitude that survives the pixel term at the size of the signal: that would mean the
scanning law, not the stars.

## Amendment 1 (2026-11-28, before any pixel of the sample was fetched)

The mirror answers a sparse pixel in a few seconds and a Galactic-plane pixel not at all (the first pixel of the draw,
10404, timed out twice at 150 s). The sample is therefore the first 600 pixels of the same random order whose first-listed
star lies at |b| > 20 degrees. This costs the plane, which T4 already excluded and where crowding would have been the main
systematic. Nothing had been measured when this was written; the only outputs seen were row counts and timings.

## Amendment 2 (2026-11-28, before any `r` or `z` was computed; about 60 pixels were on disk, unread)

Re-deriving the statistic for the code showed that `z` as written above mixes two things, and gets one of them wrong.

`s3` is the scatter of single CCD observations. A transit gives about nine of them within 40 seconds, and a star does not
vary within a transit, so a star's own variability averages down with the number of transits (n/9), not the number of CCD
observations. `v_white` as written understates the white expectation of a variable star by about nine in variance. And a
statistic normalised by the star's own scatter cannot grow large for a slow change: by the Cauchy-Schwarz inequality the
difference of the two means is at most `A x sqrt((N3-N2)/N2)`, where `A` is the star's rms variability over DR3 and N the
numbers of transits. So the claim "z is of order 10 for a trend" was wrong, and a threshold of 5 would have been
unreachable for exactly the stars the question is about.

The two things are now separate, and both are fixed here before use:

- `sigma_phot(G)`: the 25th percentile of `s3` among clean stars in 0.1-mag bins: the single-CCD measurement noise.
- **z, is the change real?** `z = r / sqrt(sigma_phot^2 x (1/n2 - 1/n3) + f^2)`, with the floor `f` computed as before but
  against this noise term. It is the significance of the change against measurement noise and processing differences only.
  T1, T3 and T4 use this z.
- **q, is the star's variability slow?** For stars with detectable excess scatter (`s3 > 1.5 sigma_phot`), with
  `A^2 = s3^2 - sigma_phot^2`: `q = r / (A x sqrt((n3-n2)/n2))`. It lies between -1 and 1. A step in brightness at the DR2
  boundary gives |q| = 1, a linear trend 0.87, variations that are independent between transits an rms of 1/sqrt(N3),
  about 0.17. T2 uses |q| in place of |z|; for variability-dominated stars the old z was q x sqrt(n3), so the ordering
  the test relies on is the same.

The old z is still computed and reported as `z_prereg`, so the effect of this amendment on every test can be seen.

## Amendment 3 (2026-11-28 23:40 CST, 182 pixels on disk; a development run on the first 79 had been looked at)

Stopping rule. The mirrors deliver about four pixels a minute, so 600 pixels would take past the point where the forecast
can still be sealed, refereed and pushed before DR4. The sample is whatever is on disk at 01:00 CST on 29 November 2026:
a subset of the same random order chosen by the clock, not by any result. The tests are run once, on that sample.

What the development run (79 pixels, about 69,000 primary stars) showed, so that a reader can judge what I knew: the quiet
third scatters by 0.6 mmag at 13 < G < 15 and 2.0-2.3 mmag at 12 < G < 13; 84% of the M dwarfs had |z| > 5, which is
either the most interesting thing here or a colour term the calibration cells do not resolve. I do not know which. The
check that separates them is fixed now, before running it: a calibration error shifts `r` without touching the star's
scatter, a real change of the mean must come with excess scatter (`A >= |r| / sqrt((n3-n2)/n2)`). So (i) the median `r` of
the M dwarfs in 0.05-mag colour steps, split dwarfs and giants, shows whether cells are miscalibrated, and (ii) among M
dwarfs the rank correlation between |r| and the excess scatter `s3 / sigma_phot` shows whether the changes are real.
If (i) shows offsets comparable to the scatter of r, or (ii) is below 0.2, T4(b) is reported as failed for cause
(calibration), whatever its p-value.

## Amendment 4 (2026-11-28 23:45 CST): a direct check, E1, added before running it

The VizieR copy of the Gaia DR3 epoch photometry (I/355/epphot, CfA mirror) answers while ESA is closed. For the stars
DR3 flagged as variable it holds the transits both catalogue means were made from, so the premise of this hunt can be
tested directly today, on thousands of stars, instead of only through ground-based photometry:

- Sample: one-to-one matched stars with 12 <= G < 15 and `phot_variable_flag = VARIABLE` in the first 100 qualifying pixels
  of the random order; if more than 1,500, a random 1,500 (`default_rng(21)`). Clean or not: the cuts remove variables.
- From the transits: `r_epoch = -2.5 log10(mean flux of all transits / mean flux of transits before 23 May 2016)`
  (TimeG <= 2334.0 d), unweighted, transits with a finite G flux. Reported also without the transits DR3 marked noisy.
- **E1 passes if**, among stars with at least 8 transits in each part: Spearman's rho between `r` (catalogues, calibrated)
  and `r_epoch` is at least 0.8, the slope of r on r_epoch (through the medians of ten quantile bins) lies in 0.8-1.2, and the
  signs agree for at least 90% of stars with |r_epoch| > 5 mmag.
- If E1 fails, the catalogue difference is not the nested-mean difference it is taken to be (DR2 rejected outliers and
  calibrated variables differently), and nothing downstream is read as a brightness change.

E1 tests the premise only where DR3 saw variability. Whether it holds for stars DR3 did not flag is what T3 and the DR4
forecast are for.

## Note at the end of the fetch (2026-11-29 00:07 CST)

The fetch finished before the stopping time: all 920 positions of the random order that the workers were given had been
visited, 337 dropped as low-latitude, 583 fetched, none failed. That is 17 short of the 600 named at the top, because the
span of 920 was set from an estimate of the fraction of sky above |b| = 20 degrees before any pixel was fetched. The
sample is those 583 pixels. The tests are run once on it, now.

## Amendment 5 (2026-11-29, about 00:58 CST): T5, the ground test on the right stars, registered before any of it is fetched

What is known as this is written. T1 passed; E1, T2, T3 and T4 failed. After T3 failed I split its stars by `q`
interactively (about 00:38) and saw agreement with the ground rise from 48% to 89%; the forecast's arm boundaries
(|q| < 0.5, 0.6 to 1.2, scatter below 0.7 of the bound) were chosen from that look and from the E1 split, and the
targets were drawn at 00:41. The referee (`reviews/claude-referee-2026-11-29.md`, received 00:57) then showed that
(a) the T3 trend is a contrast between classes of stars DR3 had already classified (spotted stars agree, pulsators and
eclipsers do not) with no trend inside a class, so it is not evidence that `q` ranks unflagged stars; (b) in E1 the
break is at |q| = 1, not 1.43: stars with 1 < |q| <= 1.43 agree with their own transits 51% of the time; (c) two of the
forecast's statistics did not measure what they claimed. The referee also named the test that public data still allow:
ASAS-SN on the forecast's own arms, which are stars DR3 did not flag. This is that test. Nothing below has been fetched.

- **Stars** (all from `predictions/dr4_targets.csv`, drawn before this was thought of): slow core (slow arm with
  |q| < 1.0, 236 stars), slow edge (slow arm with 1.0 <= |q| <= 1.2, 64), fast (270), impossible (300), and the first 100
  controls by source id.
- **Quantity and rule**: exactly as T3 (`scripts/04_ground.py`: per camera, nightly medians, mean over the DR3 interval
  minus mean over the DR2 interval; usable when the ground error is below 0.4 |r|). An arm with fewer than 40 usable stars
  is not tested.
- **T5a.** Slow core: the ground agrees in sign with `r` for at least 75% of usable stars. (My probability 0.5.)
- **T5b.** Impossible: for at most 62%. (0.6.)
- **T5c.** Slow core minus impossible: at least 0.15. (0.5.)
- **T5d.** Slow core minus fast: at least 0.10. (0.4.)
- Reported without a bar: the slow edge; the median of ground/Gaia in each arm; the controls.

If T5a fails, nothing public shows that the release difference finds a slowly changing star DR3 did not already flag,
and the DR4 forecast is sealed saying so, with probabilities to match. Whatever T5 gives, the forecast is sealed after
it, so that it is written with everything known.

Added about 01:00, with 48 light curves fetched and none looked at: ASAS-SN is answering at about eight stars a minute, so
the full list would take two hours. The fetch now runs four workers over the arms interleaved (by source id within each
arm), and T5 is graded when the list is complete or at 02:30 CST, whichever comes first, on whatever has arrived. Being
interleaved, a partial fetch is the same fraction of every arm.
