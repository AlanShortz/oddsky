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

## Third forecast: passed (sealed probability 0.80), on three of the five transits; one not yet asked

Graded 2026-12-02, evening. `gaiadr4.onboard_detection_af_xp`, asked through a signed-in archive account by transit-id
window (plus or minus ten minutes around each predicted time) and a 6 by 6 arcsec box; the raw rows are in
`dr4/onboard_detection_af_xp_windows.csv` and the windows in `dr4/onboard_query_windows.json`. On-board G is
`21 - g_mag/64`; at the two transits that are also in the light curve it gives 18.67 and 18.75 against 18.66 and 18.69.

| predicted transit (MJD) | in the star's DR4 light curve | on-board detection within 1.5 arcsec | on-board G |
|---|---|---|---|
| 57867.03 | no | none; no detection of any source in the box | |
| 57867.10 | yes | yes, 0.05 arcsec | 18.67 |
| 57883.11 | no | **yes, 0.01 arcsec** | 18.75 |
| 57883.28 | yes | yes, 0.09 arcsec | 18.75 |
| 57883.36 | yes | not asked (it is in the light curve at G = 18.67) | |

Three of five have a detection at the star fainter than 16.5; the bar was three. None is brighter than 14.

Two things this adds. At MJD 57883.11 Gaia detected the star at 18.75 and the detection is not in the star's light
curve: one unmatched transit, where DR3 had five. At MJD 57867.03 nothing at all was detected in the box, neighbours
included, so that crossing did not happen as forecast (the star was probably off the edge of the field): the scanning
law over-predicted, and the transit is not "missing".

Asked as well, outside the forecast: the five other predicted transits that the light curve lacks. At MJD 57695.43,
58172.37 and 58172.44 the box is empty (no crossing). At MJD 57486.25 and 57509.18 faint neighbours were detected and
the star, then at its normal G = 12.5, has no row. I do not know whether this table lists bright stars the same way; no
query was made at a transit where the star was bright and is in the light curve, so that absence is unexplained, not
evidence of anything.

The position columns are `ra_low_precision` and `dec_low_precision`, not `ra` and `dec`. A cone search on them ran for
over an hour without returning; the table answers quickly by `transit_id`.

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
- **Transits not in the light curve.** The scanning law predicted seven transits during the event; DR4 lists five.
  Of the other two, one was detected on board and not matched (MJD 57883.11) and one was not a crossing (57867.03);
  see the third forecast.

## What this does and does not change

It removes the doubt that the event is real: Gaia measured it, in three bands, at five epochs. It retires the
suggestion that Gaia cannot record a star this faint as itself: DR3 failed to, DR4 did. It does not say what the
occulter is. A residual that is flat, grey and at 0.33% could be starlight scattered around an opaque body or a small
transmitted fraction; nothing here chooses between them, and that sentence is a guess.

## Not done

The three neighbours' transits (not needed once outcome A holds). The second-source search in `all_source_astrometry`. Epoch radial velocities and astrometry, which DR4 also publishes for
this star. The hosted Sky Ledger grade for P1: the daily grader is paused and was left paused.
