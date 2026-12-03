# OS-0014: a G dwarf that nearly vanished for two months in 2017

Gaia DR3 6733428488637673984 (18h 33m 06.2s, −36° 07′ 13″; G = 12.46; about 420 pc; Teff ≈ 6000 K) faded to 0.33% of its
normal brightness in spring 2017 and recovered. ASAS-SN, ATLAS, SkyMapper, NEOWISE and Gaia DR4 recorded it. The cause is
not known. No professional astronomer has reviewed this yet.

![The same field in three 100-second SkyMapper i-band exposures: March 2016, May 2017, August 2017](../../docs/writing/os0014_article/out/three-exposures.png)

*SkyMapper DR4, i band, 100 s each. The marks point at the star. On 25 May 2017 it is at 0.4% of its normal brightness.*

![Light curve of the 2017 occultation in five surveys, and the NEOWISE record from 2014 to 2024](../../docs/papers/rnaas_os0014/figure1.png)

*(a) Magnitudes below normal through the event: ASAS-SN V (open triangles are non-detections), ATLAS c and o, SkyMapper
g, r, i and v, Gaia DR4 G, BP and RP, and NEOWISE W1 and W2. (b) NEOWISE W1, W2 and W1−W2 per visit; the grey band marks
the event.*

## Where to read

| | |
|---|---|
| The Research Note (submitted to RNAAS, AAS84426) | [docs/papers/RNAAS_OS-0014_draft.md](../../docs/papers/RNAAS_OS-0014_draft.md) |
| A longer brief in paper layout | [docs/briefs/OS-0014_for_review.md](../../docs/briefs/OS-0014_for_review.md) |
| A plain-language account | https://alanshortz.com/writing/a-star-went-dark-for-three-months/ |
| Every claim, with how it is known | [case.yaml](case.yaml) (claims C1 to C42; later claims correct earlier ones) |
| The forecast of what Gaia DR4 would show, and its grade | [predictions/dr4_occultation.md](predictions/dr4_occultation.md), [predictions/dr4_occultation_grade.md](predictions/dr4_occultation_grade.md) |

## The data

| file | what |
|---|---|
| `data/asassn.parquet`, `data/atlas.parquet`, `data/skymapper.parquet`, `data/neowise.parquet`, `data/neowise_exp.parquet` | the light curves, as fetched |
| `predictions/dr4/epoch_photometry_*.csv`, `epoch_rvs_single_*.csv` | Gaia DR4 epoch photometry and radial velocities |
| `predictions/dr4/TABLES_2026-12-02.md` | what Gaia DR4's variability and binary tables say about the star |
| `data/external/` | the ASAS-SN Photometry Database file, comparison stars, the SkyMapper field, the Harvard plate light curve |
| [docs/papers/rnaas_os0014/data/](../../docs/papers/rnaas_os0014/data) | the same tables as CSV, as the note's receipts read them |

## Re-run it

```
uv run oddsky replay OS-0014
uv run oddsky paper-check docs/papers/rnaas_os0014/claims.py
uv run python docs/papers/rnaas_os0014/checks/speed_bound.py
uv run python docs/papers/rnaas_os0014/checks/epoch_rv.py
```
