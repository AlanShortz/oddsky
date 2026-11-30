# Completeness card: m33_region3_f814w.parquet, F814W

226,104 stars. Predicted, not measured: no artificial stars were run on this field.

## Read this first

- These constants FAILED their preregistered tests (hunts/H-0027): on fields they were not fitted to, the 50% magnitude was wrong by 0.3 mag (same galaxy) to 0.6 mag (M33) in the median, usually too bright. Read the limits below as rough, and not at all where flagged.
- Constants trained on: PHAT (M31, Williams et al. 2014 reduction), six fields, F814W. Valid only for that camera, band, exposure and reduction.
- EXTRAPOLATED: do not trust 132 of 264 rows (crowding or magnitude outside the training stars' range); limits flagged: crowding 1 of 3 m50.
- Not validated for CMD fitting: the offset and scatter rows are medians, not the full error distribution, and bands are treated one at a time.

## How wrong these constants were on fields they were not fitted to (hunts/H-0027)

| test | cells | median error in the 50% magnitude | 90th percentile |
|---|---|---|---|
| B1 held-out field | 18 | 0.26 mag | 0.68 mag |
| B2 sister survey (M31 to M33) | 12 | 0.91 mag | 0.96 mag |

## Limits

| class | stars per arcsec² brighter than the median star | 50% | 90% | extrapolated |
|---|---|---|---|---|
| all | 7.210 | 26.09 | not reached | no |
| crowding 1 of 3 | 5.988 | 26.39 | not reached | yes: do not trust |
| crowding 2 of 3 | 7.210 | 26.06 | not reached | no |
| crowding 3 of 3 | 8.671 | 25.86 | not reached | no |

Validity: magnitudes 15.7 to 26.6 were covered by the training stars.

## Curve, whole field

| mag | completeness | median offset | scatter | extrapolated |
|---|---|---|---|---|
| 14.00 | 1.00 | -0.000 | 0.132 | yes |
| 14.50 | 1.00 | -0.000 | 0.132 | yes |
| 15.00 | 1.00 | -0.000 | 0.132 | yes |
| 15.50 | 1.00 | -0.000 | 0.132 | yes |
| 16.00 | 1.00 | -0.000 | 0.132 |  |
| 16.50 | 1.00 | -0.000 | 0.132 |  |
| 17.00 | 1.00 | -0.000 | 0.132 |  |
| 17.50 | 1.00 | -0.000 | 0.132 |  |
| 18.00 | 1.00 | -0.000 | 0.132 |  |
| 18.50 | 1.00 | -0.000 | 0.132 |  |
| 19.00 | 1.00 | -0.000 | 0.132 |  |
| 19.50 | 1.00 | -0.000 | 0.132 |  |
| 20.00 | 1.00 | -0.000 | 0.132 |  |
| 20.50 | 1.00 | -0.000 | 0.132 |  |
| 21.00 | 1.00 | -0.000 | 0.132 |  |
| 21.50 | 1.00 | -0.000 | 0.132 |  |
| 22.00 | 0.99 | -0.000 | 0.132 |  |
| 22.50 | 0.99 | -0.000 | 0.132 |  |
| 23.00 | 0.98 | -0.000 | 0.133 |  |
| 23.50 | 0.97 | -0.001 | 0.134 |  |
| 24.00 | 0.95 | -0.001 | 0.137 |  |
| 24.50 | 0.91 | -0.003 | 0.145 |  |
| 25.00 | 0.83 | -0.009 | 0.163 |  |
| 25.50 | 0.73 | -0.022 | 0.202 |  |
| 26.00 | 0.54 | -0.055 | 0.276 |  |
| 26.50 | 0.31 | -0.139 | 0.406 |  |
| 27.00 | 0.14 | -0.350 | 0.622 | yes |
| 27.50 | 0.07 | -0.879 | 0.973 | yes |
| 28.00 | 0.04 | -2.207 | 1.533 | yes |
| 28.50 | 0.04 | -5.543 | 2.424 | yes |
| 29.00 | 0.04 | -13.923 | 3.838 | yes |
| 29.50 | 0.04 | -34.974 | 6.081 | yes |
| 30.00 | 0.04 | -87.850 | 9.637 | yes |
