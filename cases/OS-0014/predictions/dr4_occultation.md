# OS-0014: what Gaia DR4 will show of the 2017 occultation

Sealed 2026-11-29, three days before Gaia DR4 (2 December 2026). Author: claude-fable-5.2. Reviewed before sealing by
one independent agent of the same model family (`reviews/claude-referee-gaia-2026-11-28.md`), whose changes are applied
here: a grading order, definitions, the second-source table, the third forecast, and the probabilities of B and D. No
person has read it. Everything used to write it is in the repository: `scripts/os0014_gost.py`,
`scripts/os0014_gaia_bookkeeping.py`, `cases/OS-0014/data/external/gost_2014_2020.csv`,
`cases/OS-0014/data/external/gaia_bookkeeping.csv`, and the referee's tables under `reviews/gaia-2026-11-28/`.

Table and column names for DR4 are from ESA's draft data model of June 2026 and may differ in the release. If a named
table does not exist, the forecast that needs it is void; the grader says which name it used instead, if any.

## What is known today (all from catalogues published before DR4)

The case rests on ASAS-SN, SkyMapper, ATLAS and NEOWISE. Its claim C7 says Gaia "did not sample the 2017 dip", inferred
from the star's ordinary scatter in DR3. The scanning law and the catalogues' own transit counts say otherwise:

- Gaia's scanning law puts 9 field-of-view transits on the star between the end of the DR2 interval (23 May 2016) and the
  end of the DR3 interval (28 May 2017): MJD 57675.51, 57695.43, then **57832.87 and 57833.04** (ingress: ASAS-SN had the
  star 0.12 mag down two days earlier and 2.8 mag down four days later), then **57867.03, 57867.10, 57883.11, 57883.28 and
  57883.36** (deep phase: ATLAS measured 0.3-0.7% of the normal flux from MJD 57856 to 57911). The scanning-law forecast
  agrees with the catalogue to within one transit for the six nearest comparison stars (referee).
- DR2 matched 17 transits to the star; DR3 matched 20, and says so itself (`new_matched_transits` 3,
  `matched_transits_removed` 0). Three added, where the scanning law predicts nine.
- 285 other stars of G = 11-14 within 0.25 degrees gained a median of 9 transits (range 6 to 12). **None gained as few as
  three**, nor did any of 60,902 stars in 33 other fields (referee). They gained a median of 74 G-band CCD
  observations; the star gained 8.
- The star's `duplicated_source` flag is false in DR2 and true in DR3. For none of the 285 did it turn on. Across the
  referee's fields it turns on for 0.15% of stars, and none of those lost transits.
- DR3 added two visibility periods where the scanning law offers five (two before the event, three during it). The
  simplest reading is that the two pre-event visits were kept and all three event visits are missing, ingress included;
  one pre-event visit plus the ingress visit also gives the same count. The count fixes how many, not which.
- Its mean G changed by -8.5 mmag between the releases, which is the calibration offset at its magnitude (H-0021):
  the transits of the event are not in the DR3 mean.

Reading: the scanning law put Gaia on the star seven times during the event, and at least four of those seven, most
likely all, are not among the transits DR3 matched to it. The DR3 cross-match clusters detections by position and
on-board magnitude, one magnitude counting as 0.5 arcsec (Torra et al. 2021, sect. 5.1), so detections six magnitudes
fainter form a cluster of their own unless a later step written for variable sources merges it back (sect. 5.2). The
duplicate flag is what a failed merge would leave. This is inferred from counts, not seen in any transit. Thirty other
stars in the H-0021 sample share the catalogue signature (five or more transits short, the flag turned on, clean
otherwise); ASAS-SN shows no deep dimming for any of the 28 it covers. The signature alone is not evidence of an event.
Here the event is known from four other instruments, and its dates are the dates of the missing transits.

## First forecast: the star's DR4 light curve

"The window" is MJD 57866.5 to 57883.9 (2017 April 23 12:00 to May 10 21:36, barycentric), which contains the five
predicted deep-phase transits and no other predicted transit. A "G transit" is a row of a source's DR4 `epoch_photometry`
with a finite G flux, whatever its rejection flags. "Baseline G" is the median of the star's G transits before MJD
57800. A "neighbour" is one of Gaia DR3 6733428488629240064, 6733428488632680576, 6733428488629262208 (4.4" to 5.7"
away, G = 19.0 to 20.1), or its DR4 successor. A "second source" is a source within 1.0" of the star in
`all_source_astrometry` (not only `gaia_source`), other than the star, with G fainter than 16.5 in
`all_source_photometry` or in its own transits.

Test C, then A, then B. The first that holds is the outcome; otherwise D.

| | outcome | probability |
|---|---|---|
| **C** | **Gaia saw an ordinary star.** At least two G transits of the star in the window lie within 0.3 mag of baseline G. | 0.03 |
| **A** | **Gaia's photometry of the occulted star is in DR4.** The star has at least two G transits in the window more than 4.0 mag fainter than baseline G, or a second source has at least two G transits in the window. | 0.30 |
| **B** | **The star's DR4 light curve has a hole.** The star has at most one G transit in the window, and at least two neighbours each have at least three G transits in the window. | 0.55 |
| **D** | Anything else: the neighbours have no transits in the window either, the star shows transits of intermediate depth, or rows in the window are listed without a flux (reported as such). | 0.12 |

If the archive cannot be queried, or serves an earlier release, nothing is graded: that is not an outcome.

**What each outcome would mean, and what it would not.** C contradicts four other instruments and would mean the
chronology in this case is wrong or that Gaia's transits there are mislabelled; under "the event happened as described" I
give it 0.03, under "it did not" it would be near 1. A and B both say Gaia crossed the star while it was dark; they differ
in what Gaia's pipeline did with it. A adds a measurement from a fifth instrument. B adds none, and shows that DR4's
light curves do not record a star that is too faint to be matched to itself. Neither says what the occulter is. A star
that had simply not been scanned (D, first example) is the null for the reading above; the counts already in hand make
it unlikely. B is larger than A because DR3 already made that choice once, and the draft data model says observations
assigned to a discarded duplicate are not used.

## Second forecast: the ingress

If the star's DR4 epoch photometry has a G transit within 0.2 d of MJD 57832.87 or 57833.04, it is, relative to baseline G:
less than 0.15 mag fainter (probability 0.15); **0.15 to 1.2 mag fainter (0.45)**; more than 1.2 mag fainter (0.40).
ASAS-SN gives 11% of the light blocked at MJD 57831.3 and 92% at 57837; a steady crossing would put 33-36% (0.44-0.48 mag)
at the two transits. If DR3 did not keep the ingress visit, which a star only half a magnitude down gives it little reason
to do, the fall may already have been steep; if it did keep it (the other reading of the period count), the transits are
in the star's light curve. If neither transit is listed, this forecast is void.

## Third forecast: what the satellite detected, whatever the cross-match did

Graded independently of the first. `onboard_detection_af_xp` is described in the draft data model as holding every
confirmed on-board detection, including those classed on the ground as spurious, with a time, a position good to about
0.2" and an on-board magnitude.

- For **at least three of the five** window transits (within 0.02 d of MJD 57867.03, 57867.10, 57883.11, 57883.28,
  57883.36) it lists a detection within 1.5" of the star with on-board G fainter than 16.5: **probability 0.80**.
- A detection brighter than G = 14 at two or more of them: 0.03.
- Void if the table is absent from the release or cannot be asked by position.

The referee proposed 0.85. I hold 0.80 because the star at 0.3-0.7% of normal is near G = 18.5, bright enough to be
detected, but in a field 12 degrees from the Galactic plane where faint detections are sometimes not downlinked.

Also recorded, without a probability: whether a second source has `epoch_astrometry` transits in the window.

## Machine-checked part

`cases/OS-0014/case.yaml` prediction P1 is the first half of outcome A as a check on `GAIA:G`: the faintest night in the
window is more than 4.0 mag fainter than the median before MJD 57800 (stated probability 0.25: A is 0.30 including the
second-source route, which the check cannot see). With fewer than three transits in the window the check is
`unresolvable` and this document decides.

## Grading

By hand, from DR4 `epoch_photometry` (DataLink) for the star and the three neighbours, a 1.0" cone on
`all_source_astrometry`, and a 1.5" cone on `onboard_detection_af_xp`, recorded in
`cases/OS-0014/predictions/dr4_occultation_grade.md` with the raw tables beside it. One outcome of the first forecast is
marked, one band of the second, and pass, fail or void for the third. Nothing in this file is edited after sealing;
corrections go in the grade file.
