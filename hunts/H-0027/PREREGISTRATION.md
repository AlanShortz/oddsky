# H-0027 preregistration: completeness against real artificial stars

Written 2026-11-29, before any twice-seen result was compared with an artificial-star result and before any model was
fitted. Committed and pushed before the scripts that compute either.

## What had been looked at when this was written

- Directory listings and file headers (`work/probe.txt`, `work/ghosts_fields.csv`, `work/ghosts_overlaps.csv`).
- The marginal fraction of artificial stars with an output magnitude in each PHAT field and each PHATTER region (one
  number per field and band, printed while parsing the tables).
- A corner of two GHOSTS completeness cubes, printed to learn the file layout (NGC 3031 fields 1 and 3).
- H-0020's committed twice-seen numbers for five ANGST pairs (`hunts/H-0020/work/shallow_deep.csv`).
- Not looked at: ANGST's published artificial-star limits; any completeness curve from PHAT or PHATTER; any GHOSTS cube
  as a function of sky or exposure; any density at an artificial star's position.

## Data (all public, no account)

| set | what | where |
|---|---|---|
| PHAT, M31 | 299,998 artificial stars in six fields (bricks 21, 9, 5, 3, 1, 1), input and output magnitude in six bands | Williams et al. 2014, VizieR J/ApJS/215/9 table6 |
| PHATTER, M33 | 187,116 artificial stars in four regions, input magnitude, output minus input, S/N and good-star flag in six bands | Williams et al. 2021, VizieR J/ApJS/253/53 table3 |
| GHOSTS | completeness from about 3 million artificial stars per field in bins of sky level, F606W magnitude and F606W−F814W, 76 ACS fields in 14 galaxies | Radburn-Smith et al. 2011, MAST `hlsp/ghosts` |
| ANGST | 50% completeness limits per field from artificial stars | Dalcanton et al. 2009, Table 4 |

Bands modelled in PHAT and PHATTER: F475W, F814W (ACS) and F160W (WFC3/IR). An artificial star counts as recovered in a
band when the survey kept it in that band (PHAT: an output magnitude is given; PHATTER: the good-star flag is true) and
its output is within 1.0 mag of its input. The same rule is used for both surveys.

## A design fact that changes Test A

An artificial-star test grades the catalogue the stars were injected into. Twice-seen grades a shallow catalogue
against a deeper one. The two can only be compared when the catalogue that has artificial stars is the *shallow* one
and a deeper catalogue covers the same sky. PHAT's artificial stars belong to PHAT, which is the deepest public optical
catalogue of its six fields: grading the Hubble Source Catalog against PHAT would measure the Hubble Source Catalog's
completeness, for which no artificial stars exist, and comparing that with PHAT's own completeness would compare two
different catalogues. So Test A is run where the condition holds, and it is stated here, in advance, that this leaves
M31-like crowding untested.

## Test A: is twice-seen right?

**A1, five ANGST fields, half-recovery magnitude only.** The five short visits H-0020 graded against long visits
(Garland, KKH 37, NGC 4163, M81 field 2, IC 2574) each have a 50% completeness magnitude in F814W from ANGST's own
artificial stars, if Table 4 of Dalcanton et al. 2009 lists that visit. Statistic: D = m50(twice-seen) − m50(artificial
stars), with twice-seen run by the tool as it stands at the end of this hunt (matching with a 0.75 mag tolerance) on the
"all" class. H-0020's committed values are reported beside it. A field whose visit is not in Table 4 is reported as
untested, not dropped silently.

**A2, GHOSTS fields with a deeper overlapping GHOSTS field, the whole curve.** From `work/ghosts_overlaps.csv`: NGC 891
field 3 (700 s) inside field 2 (7,712 s), and M83 field 2 (890 s) inside field 1 (3,000 s). The test catalogue is the
shallow field's SPARSE star list; the truth is the deep field's. For every truth star in the common sky the artificial
stars' completeness is read from the shallow field's cube at the star's F606W magnitude, colour and local sky (the
shallow field's sky image), and averaged over the truth stars of each 0.25 mag F606W bin: the same stars, weighted the
same way, on both sides. Statistics, over bins the truth can judge (truth S/N of 10 or more): D50 = difference in the
50% magnitude; P = mean of twice-seen minus artificial-star completeness over bins more than 0.5 mag brighter than the
artificial stars' 50% magnitude; R = rms difference over all valid bins. Intervals: 1,000 bootstrap resamples of the
truth stars. The M83 pair is counted only if the truth's median S/N at the shallow field's 50% magnitude is 10 or more;
otherwise it is reported and marked not countable.

**Bars.** Twice-seen "agrees with artificial stars" if, in A1, every |D| is 0.20 mag or less and |mean D| is 0.10 or
less, and in every countable A2 field |D50| ≤ 0.20, |P| ≤ 0.05 and R ≤ 0.10. Anything else is a fail, reported with the
size and sign. Fewer than three testable fields in total is "not tested".

**Predicted** (from the H-0020 referee's simulations): twice-seen reads completeness too high where both catalogues
have the same resolution (P between +0.02 and +0.08) and D50 is positive (twice-seen fainter).

**Tool changes to be tested, not assumed.** The H-0020 referee asked for a magnitude tolerance in the match and a
colour axis. Both are added as options; each is switched on and off on the A2 fields and the change in D50, P and R is
reported. The default changes only if the change moves the result toward the artificial stars in every field.

## Test B: can completeness be predicted?

**Target.** For an artificial star: recovered or not; and for the recovered, output minus input.

**Inputs allowed.** Input magnitude and colour; the band; and, from the survey's own star catalogue around the
position (cells of 2 arcsec smoothed over 3 × 3 cells): n(<m), the surface density of catalogued good stars brighter
than the star; V(>m), the sum of squared fluxes of catalogued good stars fainter than it, per arcsec²; F, their summed
flux per arcsec². For GHOSTS, whose cubes are indexed by sky level and not position: the sky level, the two exposure
times, and the galaxy's distance modulus (typed from memory of Radburn-Smith et al. 2011 Table 1 and marked as such; a
run without it is reported beside).

**M0, the transparent model** (fitted by maximum likelihood, per band):

    noise²(f) = s0² + c1·F + Ac·V(>m)          sky and read noise; photon noise of starlight; confusion by fainter stars
    P(recovered) = p0 · exp(−Ab·n(<m)) · Φ( ln( f / (k·noise) ) / w )

with Φ the normal distribution function, and for recovered stars scatter = a·1.086·noise/f (plus a floor) and median
offset = −b·1.086·(noise/f)². Seven numbers per band for recovery (s0, c1, Ac, Ab, p0, w; k is fixed at 4), two more
each for offset and scatter. For GHOSTS the same form in counts: noise² = N + ne·(Sky + r) + Ac·S·N̄, with S the sky
above a fitted background, N̄ the counts of a star at the fluctuation magnitude M̄ + distance modulus, both bands
required, k = 5.

**M1, gradient boosting** (scikit-learn `HistGradientBoostingClassifier`, default settings, fixed seed), on magnitude,
colour and the densities of good stars brighter than fixed magnitudes, without the derived quantities above. M1 "earns
it" only if it lowers the median |e| below by 0.03 mag or more, or the calibration error by 0.01 or more, in both B1 and
B2. Otherwise M0 is what is packaged. A network is not tried unless M1 earns it and still fails a bar.

**Cells and error.** A cell is one held-out field × band × tercile of local density n(<F814W 23) within the field.
The artificial stars' m50 in a cell is where completeness in 0.25 mag bins of input magnitude first falls through one
half (linear interpolation); a model's m50 is the same reading of its mean predicted probability over the same stars.
e = model minus artificial stars. Cells where the artificial stars' completeness never exceeds 0.6 or never falls
below 0.4 have no m50 and are counted and listed. Calibration error: mean |predicted − observed| over ten equal-count
bins of predicted probability, pooled over held-out stars within 3 mag of the cell's m50.

**Baselines that must be beaten.**
- *Nearest field.* The held-out field is given the completeness-against-magnitude curve (and offset and scatter) of
  the training field whose median n(<F814W 23) is closest in the logarithm.
- *Published rule of thumb.* Olsen, Blum & Rigaut (2003): a star is lost to crowding where the fluctuation of fainter
  stars in one resolution element reaches 0.1 mag, i.e. 1.086·sqrt((π/4)·a²·V(>m))/f = 0.1, with a the PSF's full
  width at half maximum (0.09, 0.10 and 0.15 arcsec for the three bands), no fitted number; where that limit is
  fainter than the photon limit of the least crowded training field, the photon limit is used. It predicts a limit, so
  it is scored on m50 only (0.2 mag reported beside 0.1).

**Splits and bars.**

| | train | test | pass if |
|---|---|---|---|
| B1 held-out field | five PHAT fields | the sixth, six times | median \|e\| ≤ 0.15 mag, 90th percentile ≤ 0.40, calibration error ≤ 0.03, and median \|e\| below both baselines' |
| B2 held-out galaxy | all six PHAT fields (M31) | the four PHATTER regions (M33), no refitting, no exposure correction | median \|e\| ≤ 0.25 mag, calibration error ≤ 0.05, and below both baselines |
| B3 held-out galaxy, other survey | GHOSTS, 13 galaxies | the 14th, fourteen times; cells are field × sky tercile × two colour halves, m50 in F606W | median \|e\| ≤ 0.25 mag and below both baselines (nearest field in log exposure and log median sky; and pure exposure scaling, Δm50 = 1.25·log10 of the exposure ratio, with no crowding term) |
| offset and scatter (B1, B2) | as above | bins of 0.5 mag × density tercile with 200 or more recovered stars | median \|error in median offset\| ≤ 0.02 mag; predicted over observed scatter between 0.8 and 1.25 in the median; and better than nearest field |

A PHAT-trained model is **not** carried to GHOSTS: the bands differ (F475W against F606W), GHOSTS requires both bands
at S/N 5 and its cubes are indexed by sky, not by position. "Held-out survey" is therefore tested only as far as M31 to
M33 (same team, same code, different galaxy and exposure) and across GHOSTS galaxies at 2 to 17 Mpc. That gap is a
limit of this hunt, stated now.

**Degradation with distance.** For each test cell, d = the distance of its median log n(<F814W 23) from the nearest
training field's (and for GHOSTS, of log exposure and log sky from the nearest training field's range). |e| is
reported against d, and the card marks a prediction "extrapolated: do not trust" whenever a cell's inputs lie outside
the range the training stars covered. Whether the flagged cells are in fact the bad ones is reported.

**Seeds and resampling.** Seed 20261129 everywhere. Intervals on medians: bootstrap over cells (2,000).

## What would change my mind, either way

- If M0 passes B1 and fails B2, the formula describes M31 and not crowding in general; the tool is then a PHAT
  interpolator and will be described as that.
- If nearest-field beats M0, the honest advice is "borrow the artificial stars of a similar field", and the package
  ships that rule with its measured error instead of a model.
- If Test A fails, the sentence "the part of an artificial-star test the sky has already run" comes out of the
  twice-seen module and the H-0020 page is marked.
