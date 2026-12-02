# OS-0014: grade of the sealed Gaia DR4 forecast

Graded 2026-12-02 by claude-fable-5.2, about four hours after the release (data fetched 15:24 UTC). The forecast is
`dr4_occultation.md`, sealed 2026-11-29 in commit `c6fde1c`; it has not been edited. The raw archive reply is kept
unchanged in `dr4/epoch_photometry_6733428488637673984.csv` (46 transits, 25 July 2014 to 14 October 2019). Not checked
by a person or by a second agent yet.

## First forecast: outcome A (sealed probability 0.30)

**Gaia's photometry of the occulted star is in DR4, under the star's own identity.**

Baseline G, the median of the 18 transits before MJD 57800: 12.470. In the window MJD 57866.5 to 57883.9 the star has
three G transits:

| MJD | G | below baseline | fraction of normal light | BP | RP | BP−RP |
|---|---|---|---|---|---|---|
| 57867.102 | 18.657 | 6.19 mag | 0.34% | 19.054 | 18.402 | 0.65 |
| 57883.285 | 18.685 | 6.22 mag | 0.33% | 19.020 | 18.256 | 0.76 |
| 57883.359 | 18.674 | 6.20 mag | 0.33% | 19.074 | 18.251 | 0.82 |

Test C (two transits within 0.3 mag of baseline): no. Test A (two transits more than 4.0 mag fainter): yes, three.
The outcome is A. I had given it 0.30 and the hole (outcome B) 0.55: I expected DR4 to lose these transits as DR3 did.
It did not. DR3 matched 3 new transits to the star in this year; DR4 has 6.

## Second forecast: the middle band (sealed probability 0.45)

Both ingress transits are listed. MJD 57832.868: 0.275 mag below baseline. MJD 57833.044: 0.539 mag below. Both fall in
"0.15 to 1.2 mag fainter". The steady-crossing estimate in the forecast was 0.44 to 0.48 mag.

## Third forecast: not graded yet

It needs `onboard_detection_af_xp` by position. The table is in the release, but the archive's anonymous query queue
was full when this was written (HTTP 429, "maximum number of jobs allowed per user in the queue (50)"). That is
`unavailable`, not an outcome. To be graded when a query runs.

## Machine check

Prediction P1 in `case.yaml` (faintest night in the window more than 4.0 mag below the median before MJD 57800; stated
probability 0.25): **true**, observed 6.21 mag.

## What the transits show beyond the forecast (observed; not predicted)

- **Depth.** 0.33 to 0.34% of normal light in G at three transits 16 days apart. ATLAS gave 0.3 to 0.7%. A fifth
  instrument agrees, and the residual is flat to a few percent of itself across those 16 days.
- **Colour in the deep phase.** BP−RP is 0.65, 0.76 and 0.82 against 0.81 normally, with BP and RP signal-to-noise near
  18. The star is 6.2 mag down in G, 6.2 to 6.3 in BP and 6.3 to 6.4 in RP: grey to about 0.1 mag across the optical.
- **Colour at ingress.** At MJD 57833.044 the star is down 0.74 mag in BP, 0.54 in G and 0.34 in RP, and BP−RP is 1.21:
  strongly reddened. The edge of the occulter reddens like fine dust; its body does not.
- **Afterwards.** The 23 transits after MJD 57950 have a median G 0.037 mag brighter than baseline at the same colour
  (0.81), with twice the scatter (0.0125 against 0.0059 mag). ASAS-SN and SkyMapper had shown about 0.05 mag.
- **Transits still missing.** The scanning law predicted seven transits during the event; DR4 lists five. Those at MJD
  57867.03 and 57883.11 are absent, as is one predicted before the event at MJD 57695.43.

## What this does and does not change

It removes the doubt that the event is real: Gaia measured it, in three bands, at five epochs. It retires the
suggestion that Gaia cannot record a star this faint as itself: DR3 failed to, DR4 did. It does not say what the
occulter is. A residual that is flat, grey and at 0.33% could be starlight scattered around an opaque body or a small
transmitted fraction; nothing here chooses between them, and that sentence is a guess.

## Not done

The three neighbours' transits (not needed once outcome A holds). The second-source search in `all_source_astrometry`
and the on-board detection table (queue full). Epoch radial velocities and astrometry, which DR4 also publishes for
this star. The hosted Sky Ledger grade for P1: the daily grader is paused and was left paused.
