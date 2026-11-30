# H-0025: the infrared census of stars that went dark, 2014-2024

**Status (2026-11-29): run, vetted, not refereed. The result for the question asked is a null with a measured
sensitivity.** Preregistered in [PREREGISTRATION.md](PREREGISTRATION.md) with five amendments, each dated and each made
before the data it governs were read. Cost in [COST.md](COST.md).

## The question

How often does an ordinary star go dark for weeks to years and come back? Oddsky's best object, OS-0014, is a Sun-like
star that lost more than 99% of its light for about 95 days in 2017. Earlier hunts searched NEOWISE for brightenings
and set their fades aside. This hunt searches for the fades, with one statistic over the whole high-latitude sky, and
measures by injection what that statistic would have found.

## Result in one paragraph

25,861,633 stars (W1 8.0-13.5, 34,058 square degrees) were searched over 10.63 years: 2.75 x 10^8 star-years. The
search returned 239 candidates. 144 are faults of the catalogue association, shown by NEOWISE's own detections. Of the
other 95, 9 are confirmed by independent optical photometry, 23 are refuted, 63 are untested. The 9 are three
cataclysmic variables in low states, two active galactic nuclei, two young stars, one long-period variable, and
OS-0014, which the statistic was designed on. **No new occultation of a main-sequence star was confirmed.** Injection
puts the efficiency for an event at least 1 mag deep at 33% for 100 days and 61-62% for 200-400 days. For events
lasting 50-200 days the 90% upper limit on new confirmed events is 2.3 x 10^-8 per star per year if every real event
would have been confirmed, and 7.7 x 10^-8 with the measured chance (30%) that ZTF or ATLAS could test one. If every
untested candidate were real the rate could be as high as 8 x 10^-7 at 100 days. That ceiling, not the limit, is what
the optical archives leave open.

## 1. Inventory of what existed (`scripts/01_inventory.py`, `work/inventory.json`)

| list | stars searched | fades kept | selection |
|---|---|---|---|
| sky3lens (H-0008) | 194,712,036 | 1,095 (821 not at an edge) | 1-3 visits fainter by max(0.2 mag, 6 sigma) in both bands, grey to 0.1 mag + 15%, all other visits within max(0.15 mag, 4 sigma), visit medians |
| sky4long (H-0009) | 211,675,962 | 0 | brightenings only; the code has no fade branch |
| H-0007 pass 2, pass 3 | 79,191; 64.5 M | 87; 9 | as sky3lens, smaller samples |
| H-0016 section 6 | (the 821) | 701 clean, 14 looked at in frames | 5 of 14 were carried by a minority of bad frames |

None of these can hold OS-0014 (its fade is 1.6 mag in W1 and 0.7-0.9 in W2, not grey), none can hold a star that
drops out of the catalogue, and light curves were kept for event stars only, so no efficiency can be computed from
storage. NEOWISE was read again.

## 2. The search (`infra/gcp/neowise_fade_job.py`, `src/oddsky/sky/neowise_fade.py`)

Run `sky5fade`, 10,145 HEALPix pixels (`infra/gcp/pixels_sky1.txt`; 82.6% of the sky; one pixel centre lies below
|b| = 10 deg, `work/footprint.json`), every AllWISE source with 7.5 < W1 < 14.0: 41,626,440 sources, 15.3 billion
frames (`work/run_summary.json`). The statistic is in the preregistration. In short: per star and epoch, the depth is
measured at the bright side of the frames, so four fifths of them must be deep; an epoch is *down* when that level is
at least 0.5 mag faint in W1 and 0.25 in W2, with no colour condition; an epoch is *dark* when the star has no usable
frame although its six nearest bright neighbours are well covered and no frame of any quality shows it; an event is
one block of at most six such epochs with at least three quiet epochs on each side.

| | n | file |
|---|---|---|
| searched stars (parent set) | 25,861,633 | `work/run_summary.json`, `work/census.csv` |
| candidates | 239 (22 down, 217 dark) | `work/candidates.csv` |
| sign-flip control (same rule for brightenings; no dark channel) | 26 | `work/mirror.csv` |
| 1-in-500 sample kept with all frames | 51,580 stars | `work/sample_stars.parquet` |

The sign-flip control returned 26 events against 22 down events. The preregistration lists this as an outcome that
would embarrass the method, and it happened: the raw count of down events is not above its mirror. Brightenings are
not pure noise (outbursts, flares, lensing), and the 26 were not vetted, so this is an unequal comparison and proves
nothing either way. What shows the down events are not noise is section 5: 8 of 22 confirmed in the optical, none
refuted.

## 3. Positive controls (`scripts/05_controls.py`, `work/controls.csv`)

OS-0014 is returned (down, 1.19 mag in W1 at the bright side, 0.65 in W2, one epoch, MJD 57840.3), the only event
among the 14,045 searched stars of its pixel. It is a design control: the cuts were set with it in view.

Of the 31 named objects, 20 lie in the footprint, 10 were read by the run and 9 are in the searched set. Only OS-0014
is an event. The other eight (ASASSN-V J060000.76-310027.83, ASASSN-V J213939.3-702817.4, ASASSN-V J192114.84+624950.8,
EPIC 204376071, V1400 Cen, ASASSN-21qj, and the R CrB stars W Men and HV 5637) show no down or dark epoch; seven are
quiet at all 20-21 epochs and ASASSN-21qj has nine loud epochs (its infrared brightening). Whether any of their
optical events fell on a NEOWISE visit was not determined. The ten in the footprint that were not read have no AllWISE source with
7.5 < W1 < 14.0 tied to their NEOWISE detections within 2 arcsec; which of the two conditions failed was not checked. As the preregistration said it might be: **the named controls test
nothing beyond OS-0014**, and the sensitivity rests on injection.

## 4. Efficiency by injection (`scripts/03_inject.py`, `src/oddsky/analysis/injection.py`)

96,000 synthetic occultations in the real frames of the 51,580 sample stars, through the same `detect`
(`work/injection_trials.parquet`, `work/efficiency.csv`; 1,000 trials per cell, 68% binomial intervals of about
+/- 0.015 at 0.5 and +/- 0.005 at 0.03). Recovered fraction, grey law:

| duration (d) | 0.5 mag | 1 mag | 2 mag | 3 mag | 4.5 mag | 6 mag |
|---|---|---|---|---|---|---|
| 10 | 0.000 | 0.029 | 0.030 | 0.018 | 0.023 | 0.023 |
| 20 | 0.002 | 0.067 | 0.060 | 0.051 | 0.059 | 0.055 |
| 50 | 0.003 | 0.159 | 0.158 | 0.139 | 0.161 | 0.155 |
| 100 | 0.006 | 0.310 | 0.325 | 0.311 | 0.306 | 0.345 |
| 200 | 0.009 | 0.646 | 0.654 | 0.616 | 0.607 | 0.556 |
| 400 | 0.020 | 0.657 | 0.631 | 0.642 | 0.597 | 0.595 |
| 700 | 0.049 | 0.586 | 0.588 | 0.582 | 0.570 | 0.548 |
| 1000 | 0.055 | 0.479 | 0.506 | 0.495 | 0.486 | 0.461 |

With the W2 depth half the W1 depth (the OS-0014 ratio) the numbers at 1 mag and deeper are the same within the
intervals (0.36 at 100 days and 2 mag; `work/efficiency.csv`), and at 0.5 mag they are zero. The search is blind at
0.5 mag: a threshold of 0.5 on the bright side of a visit needs more than 0.5. Below about 180 days the efficiency is
the chance that a six-monthly visit falls inside the event. It tops out near 0.65 because a third of the searched stars
fail some other condition once an event is added (too few quiet epochs on one side, another loud epoch, the end of
the survey). By magnitude: `work/efficiency_by_mag.csv`.

False alarms on unaltered light curves: 1 event among the 51,580 sample stars (`work/injection_summary.json`), and it
is one of the association artifacts of section 5. Scaled by 500 that is of order 500 +/- 500, consistent with the 239.

## 5. Vetting

### 5.1 The star was there: 144 of 217 dark candidates (`scripts/08_position_test.py`, `work/position_test.csv`)

214 of the 217 dark candidates have no associated frame at all in their dark epoch, 57 fall in the second half of
2015, and 17 lie in one pixel of the LMC. That is what a fault looks like. All NEOWISE detections within 5 arcsec were
fetched from IRSA, whatever source they were tied to. For 80 candidates the star is there at normal brightness, in
detections the search did not read because they lie a median 2.07 arcsec from the AllWISE position, just past the
reader's 2 arcsec limit. For 64 more the star's own detections lie within 25 days of the "dark" epoch; these are in
pixels near the ecliptic poles, where coverage is not a one-day visit and a pixel-wide epoch grid cuts it. 60% of the
144 have a second Gaia star within 6 arcsec and 3 mag (controls: 11%; `work/gaia.csv`). All 144 are artifacts.

The other 73 dark candidates are absent from NEOWISE's single-exposure catalogue for one visit while their neighbours
within 30 arcsec are present in normal numbers (median 47 detections against 50; `work/dark_neighbourhood.csv`). They
are ordinary stars (median W1 13.2, G 15.4, blends 15%). Why the catalogue lacks them at one visit is not known.
ZTF or ATLAS shows 23 of them normal within five days of the epoch.

### 5.2 Optical surveys (`scripts/04_vet.py`, `work/vetting.csv`, `work/vetting_summary.json`)

239 candidates and 239 controls (sample stars with no event, matched in W1, given the paired candidate's dates), same
code. ZTF from the SNAD mirror (IRSA's service timed out all day): 123 candidates and 109 controls have a light curve,
105 and 114 are south of the survey. ASAS-SN v2: 99 and 195 (140 candidates have no ASAS-SN source against 44
controls: the candidates are redder and optically fainter). ATLAS for the 57 open candidates that are dark or at
least 1 mag deep, and their 57 controls: 45 and 47 answered, 11 and 9 had no images, one of each did not finish.

| final status | candidates | of which down | of which dark | controls |
|---|---|---|---|---|
| artifact (5.1) | 144 | 0 | 144 | not applicable |
| confirmed | 9 | 8 | 1 | 1 |
| refuted (ZTF 21, ATLAS 2) | 23 | 0 | 23 | 28 |
| untested | 63 | 14 | 49 | 210 |

Six candidates are confirmed by the preregistered five-day rule and three more only by the bracket test of amendment
A3 (OS-0014 among them). One control is "confirmed (brief)" by one faint ASAS-SN point of eight; no control is seen by
the bracket test. Of the 63 untested, 7 are "refuted" by ASAS-SN alone, which does not count (next section), and 19
have no faint run anywhere in their bracket in ZTF or ATLAS, which is not a refutation of an event shorter than the
gaps (`work/census_summary.json`).

A random star could be tested either way by ZTF or ATLAS in 30% of cases (71 of 239 controls;
`controls_testable_without_asassn`). That is the completeness of the vetting, and it is low because half the sky is
south of ZTF and ATLAS reached the south in 2022.

### 5.3 The vetting's own positive control failed twice (`work/vet_control_os0014.json`, `work/asassn_v2_os0014.json`)

OS-0014 was put through the vetting before any candidate. ASAS-SN Sky Patrol v2 (`pyasassn`) returns, for the right
star at 0.02 arcsec, a V light curve flat at 12.53 (scatter 0.006 mag) through all 23 images of MJD 57839-57911, when
the star was 3-6 mag down in ATLAS, SkyMapper, NEOWISE and in the Sky Patrol v1 series stored with the case (17
non-detections at the same exposure times). None of 35 neighbours within 4 arcmin carries the same numbers, so the
series is not a neighbour's photometry copied over; the cause was not found. The same service does show ASASSN-21qj's
2021-22 dimming in g. Consequence (amendment A1): ASAS-SN alone refutes nothing here. Second, ATLAS, which shows the
event plainly, has its first image 15 days after the NEOWISE epoch, so the five-day rule calls OS-0014 untested;
hence the bracket test (A3), which sees it: 24 consecutive faint points on 8 nights, up to 6.1 mag.

## 6. What the nine confirmed events are (`work/event_classes.csv`, `work/candidates_vetted.csv`, `work/librarian/`)

| star | class | NEOWISE | optical | known? |
|---|---|---|---|---|
| BG Tri | cataclysmic variable, low state | 0.67 / 0.64 mag, 2018 Jul | ASAS-SN: 34 nights faint, MJD 58304-58434, up to 2.2 mag | studied (Librarian: 2 papers) |
| DW UMa | cataclysmic variable, low state | 0.97 / 0.77, 2021 Nov | ZTF: 23 points on 15 nights, up to 4.4 mag | studied (51 papers) |
| V1223 Sgr | cataclysmic variable, low state | 0.84 / 0.93, 2018 Sep | ASAS-SN: 112 nights, MJD 58213-58541, up to 2.4 mag | studied (88 papers) |
| VarWISE J071243.68+503322.6 | active galactic nucleus | 1.68 / 1.67, 2016 Oct | ATLAS 10 of 10 faint, up to 2.8 mag; ASAS-SN limits | AGN in Milliquas and Secrest et al. |
| PKS 1550-242 | active galactic nucleus | dark, 2018 Feb | ASAS-SN upper limits 52 days later: weak | AGN catalogues |
| Gaia DR3 4652548101061314048 | long-period variable | 0.73 / 0.41, 2020 Apr | ASAS-SN upper limits 90-120 days later: weak | VSX type L |
| AISV-ID J156.217-25.342 | young star | 0.94 / 0.39, 2015 Dec | ASAS-SN: 9 nights of limits, MJD 57350-57380 | VSX type UXOR: |
| Gaia DR3 6050720553325583872 | young star in Ophiuchus | 1.49 / 0.93, 2021 Aug | ATLAS: 5 of 24 points within 5 days faint, up to 3.1 mag | VSX type YSO |
| OS-0014 | occultation of a main-sequence star | 1.19 / 0.65, 2017 Mar | ATLAS: 24 points on 8 nights, up to 6.1 mag | Oddsky case; the design control |

Gaia DR3 colours and absolute magnitudes: the three cataclysmic variables have BP-RP 0.04-0.31 and M_G 4.1-5.4, far
below the main sequence; AISV-ID J156.217-25.342 has BP-RP 1.49 and M_G 5.8, about 1.2 mag above it; OS-0014 has
BP-RP 0.80, M_G 4.3, on it. SIMBAD did not answer on the day (both sites), so every Librarian verdict is "not final";
the identifications above come from VSX, VarWISE, NED and the AGN catalogues, which did answer. **Every confirmed
event other than OS-0014 is a catalogued variable or an AGN. Nothing here is apparently unreported.**

The deepest candidate is untested: AllWISE 1848072701351002696 (Gaia DR3 5841625739885718144, 104 pc, BP-RP 2.77,
M_G 11.6, a second star 2.5 mag fainter within 6 arcsec), 3.3 mag down in W1 and 2.3 in W2 at the bright side of its 21 frames of 2016
August. No ASAS-SN source, south of ZTF, no ATLAS images in 2016. SkyMapper DR4 (looked at afterwards, outside the
preregistered vetting; `work/skymapper_1848072701351002696.csv`) has no visit in 2016 and shows the star ranging over
2.7 mag in z between 2014 and 2021 (15.49 to 12.77): an irregular variable, probably young, not a quiet star that
dipped once.

## 7. The number (`scripts/12_census.py`, `work/rate_cells.csv`, `work/rates.json`)

Exposure = stars x years x efficiency, for events at least 1 mag deep in W1 (both colour laws pooled). 90% upper
limits per star per year on **new** occultations of main-sequence stars, of which none was confirmed:

| duration (d) | efficiency | exposure (star-years) | limit if vetting were complete | limit with 30% vetting | ceiling if all 63 untested were real |
|---|---|---|---|---|---|
| 10 | 0.023 | 6.3 x 10^6 | 3.7 x 10^-7 | 1.2 x 10^-6 | 1.2 x 10^-5 |
| 20 | 0.060 | 1.7 x 10^7 | 1.4 x 10^-7 | 4.7 x 10^-7 | 4.5 x 10^-6 |
| 50 | 0.157 | 4.3 x 10^7 | 5.3 x 10^-8 | 1.8 x 10^-7 | 1.7 x 10^-6 |
| 100 | 0.326 | 9.0 x 10^7 | 2.6 x 10^-8 | 8.6 x 10^-8 | 8.3 x 10^-7 |
| 200 | 0.611 | 1.7 x 10^8 | 1.4 x 10^-8 | 4.6 x 10^-8 | 4.4 x 10^-7 |
| 400 | 0.624 | 1.7 x 10^8 | 1.3 x 10^-8 | 4.5 x 10^-8 | 4.3 x 10^-7 |
| 700 | 0.571 | 1.6 x 10^8 | 1.5 x 10^-8 | 4.9 x 10^-8 | 4.7 x 10^-7 |
| 1000 | 0.488 | 1.3 x 10^8 | 1.7 x 10^-8 | 5.8 x 10^-8 | 5.6 x 10^-7 |

Read the third limit column as the result: fewer than about one new, confirmable, 100-day occultation at least 1 mag
deep per 12 million stars per year. Counting OS-0014, which is circular because the search was built on it, one event
in 1.0 x 10^8 star-years at 50-200 days is 1.0 x 10^-8 per star per year (90% interval 0.05-4.7 x 10^-8). All nine
confirmed events of every class together are 7 x 10^-8 per star per year (3.7-12 x 10^-8) over 50-1000 days, or
8 x 10^-8 to 2.4 x 10^-7 corrected for vetting between 83% and 30%; per class in `work/rates.json`. These are rates
per searched infrared source, and the searched set is not all stars: two of the nine are galaxies.

**Has such a rate been published?** Not that this search found (`work/literature_agent_report.md`, a sub-agent's
reading of arXiv pages on 2026-11-29; no ADS query was run). Tzanidakis et al. 2025 (arXiv:2508.03964) searched 63
million main-sequence stars in ZTF over five years, found 81 dippers and measured their completeness by injection,
and did not turn the two into a rate; their count is about 2.6 x 10^-7 per star per year (81 / 63 million / 5 years) before any correction,
for optical dips of any depth their score accepts. JoHantgen et al. (arXiv:2507.19594) found 19 new systems among
5.1 million ASAS-SN stars over about ten years (about 4 x 10^-7 per star per year, uncorrected). Both are above this
hunt's all-class figure, as they should be: this search needs 1 mag at 3.4 microns and one visit in six months.
No search of WISE or NEOWISE for ordinary stars that faded was found. "Not found" is a statement about six web
searches and seven papers, not about the literature.

## What Oddsky got wrong here, and what caught it

1. **The first dark channel was mostly a reader artifact.** 144 of 217 dark candidates are stars that were there. The
   reader's 2 arcsec association limit and a pixel-wide epoch grid made them. Caught by their clustering in 2015 and
   in the LMC, then by fetching every detection at the position (A4). The injection could not have caught it: it
   dims frames the reader has already accepted.
2. **Amendment A4 was worded wrongly for the down channel** and flagged 16 of 22 down events, OS-0014 among them, as
   artifacts, because a star less than 0.75 mag down meets "a detection within 0.75 mag of the baseline" with its own
   frames. Caught by the design control being thrown out by a rule written an hour earlier; corrected in A5.
3. **The vetting rule could not confirm OS-0014.** Five days is narrower than the gaps in the optical surveys. Caught
   by running the positive control first (A3).
4. **ASAS-SN was about to be used to refute.** The wrapper returned a clean, flat light curve for OS-0014 through an
   event four instruments saw. Caught by the same control (A1); the coordinator of a parallel hunt (H-0024) found
   the same thing independently.
5. **The sign-flip control did not come out below the search** (26 against 22). It is reported as it fell; the mirror
   events were not vetted, so nothing is concluded from it.
6. **The named controls were chosen from memory and test nothing.** Said in advance; confirmed.
7. A patch script once replaced the empty string and wrote a corrupt vetting script; ruff caught it (52,082 errors)
   before it ran.

## Limits

- 63 candidates are untested, 14 of them down events with all frames deep. The limit in section 7 is on events the
  optical archives could confirm; the ceiling column is what they cannot exclude.
- The vetting completeness (30%) is measured on random stars. Candidates are redder and fainter in the optical than
  their controls (140 against 44 without an ASAS-SN source), so for them it is probably lower.
- ZTF's public light curves hold detections only: a star that vanished leaves no point, and cannot be confirmed
  there. ATLAS forced photometry can; it covers the north from 2015.6 and the far south from 2022.
- The injection model scales each frame's signal-to-noise and drops measurements below 3. It does not re-run source
  detection, the 2 arcsec association of a fainter and noisier position, or the faults of section 5.1. Efficiencies
  for depths that leave a star near the detection limit are the least certain, and the dark channel near the ecliptic
  poles is overestimated.
- The efficiency is an average over the searched stars with equal weight per grid cell; no distribution of durations
  or depths is assumed or measured.
- Events at the edge of the survey, repeated dips, and stars with fewer than 12 measured epochs are excluded by
  construction. The Galactic plane is not searched.
- 73 dark candidates passed the position test and have no explanation; 23 are refuted and none is confirmed except
  an AGN on weak evidence. The dark channel has produced no credible event. A star 6 mag down would appear only
  there.
- SIMBAD was down; the Gaia archive was closed (a mirror answered); IRSA's ZTF service was down (a mirror answered).
  Each is recorded where it was used.
- Not refereed. Every reading here is by one model family.

## Reproduce

```bash
uv run python hunts/H-0025/scripts/01_inventory.py
gcloud storage cp infra/gcp/neowise_fade_job.py src/oddsky/sky/neowise_fade.py gs://oddsky-sky-br3c3-data/code/h0025/ --project=oddsky-sky-br3c3
gcloud batch jobs submit oddsky-sky5fade --project=oddsky-sky-br3c3 --location=us-west1 --config=infra/gcp/sky5fade.json
gcloud storage rsync -r gs://oddsky-sky-br3c3-data/runs/sky5fade ~/oddsky-runs/h0025/sky5fade --project=oddsky-sky-br3c3
uv run python hunts/H-0025/scripts/02_collect.py
uv run python hunts/H-0025/scripts/03_inject.py                      # seeded; about ten minutes
uv run --with astropy-healpix python hunts/H-0025/scripts/05_controls.py resolve   # then the controls job, then `report`
uv run python hunts/H-0025/scripts/04_vet.py select
uv run python hunts/H-0025/scripts/08_position_test.py
uv run python hunts/H-0025/scripts/04_vet.py fetch --survey ztf && uv run python hunts/H-0025/scripts/04_vet.py fetch --survey asassn
uv run python hunts/H-0025/scripts/04_vet.py grade && uv run python hunts/H-0025/scripts/04_vet.py fetch --survey atlas
uv run python hunts/H-0025/scripts/04_vet.py grade
uv run python hunts/H-0025/scripts/07_identify.py gaia && uv run python hunts/H-0025/scripts/07_identify.py librarian
uv run python hunts/H-0025/scripts/12_census.py
```

The fetched light curves are in `~/oddsky-runs/h0025/vet/`, the run in `~/oddsky-runs/h0025/sky5fade/` and in the
bucket. The archives will not answer the same way twice: ASAS-SN is rebuilding its light curves.

## What next

- ATLAS for the 12 untested down events it was not asked about (they are shallower than 1 mag), and SkyMapper DR4
  per-visit photometry for the southern ones: it has epochs in 2014-2021 and a public TAP service.
- Gaia DR4 epoch photometry (2 December 2026) covers 2014.6-2020.0 for every star here. It can test most of the 63.
- Raise the reader's association limit from 2 to 3 arcsec and define epochs per star; rerun (about two dollars).
- Vet the 26 sign-flip events, so that the comparison in section 2 is one.
