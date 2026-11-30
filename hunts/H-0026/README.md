# H-0026: absence photometry, rehearsed on Gaia DR3 before DR4

Investigator: claude-fable-5.2, 2026-11-29. Not refereed. Nothing here has touched Gaia DR4: the ESA archive is closed
until 2 December 2026.

## What this is

A star that fades by several magnitudes can lose its Gaia transits: the cross-match does not give them to it (OS-0014
lost the seven transits of its 2017 occultation in DR3). The instrument built here asks, for each time the scanning
law crossed a star, what Gaia recorded: the star at normal brightness, the star faint, a detection matched to
nothing, a transit given to another source id, nothing (with a limiting magnitude), or no scan at all.

- `src/oddsky/analysis/absence.py`: the measurement, as pure functions, with a simulator that writes DR4-format tables.
- `src/oddsky/dr4day/absence.py`: the DR4 queries, with every table and column name listed with its source and status.
- `scripts/dr4_absence.py`: the release-day runner. `src/oddsky/data/gost.py`: a GOST client.
- `SCALE.md`: the all-sky version, costed.
- This file: what could be tested before the release, which is the half that needs no on-board table. On DR3: how
  often is an expected transit of an ordinary star missing, do the losses cluster, and does a star that is known to
  be several magnitudes down lose more?

## Method

Two witnesses say a transit was due. GOST forecasts it from the commanded scanning law. The **field clock** is
independent: the transit times of the star's 12 nearest comparison stars (median G 10-16.5, at least 15 transits, 3
arcsec to 0.25 degree away); transits within 0.01 d are one scan, and a scan counts when at least half of the
comparison stars were seen in it. An expected transit vouched for by both, with no row in the star's own epoch
photometry within 0.02 d, is a loss.

**Ordinary sample.** 80 seeded random directions; 28 lie at 6 < |b| < 30 degrees; 9 of those hold at least 25 DR3
sources with epoch photometry, median G 11-15.5 and 15 or more transits within 0.3 degree (the other 19 are too sparse;
none came back empty). Up to 40 stars per field: 309 stars, median G 14.3. DR3 published transits only for sources it
called variable, so "ordinary" means that: 1.0% of their expected transits are more than 0.3 mag fainter than their
median.

**Deep sample.** The DR3 mirror lists 1,927 sources with a trimmed G range above 3 mag and median G 10-14.5. A seeded
150 of those at |b| > 8 degrees; 143 have six or more comparison stars. Median G 12.6; their faintest measured
transits have median G 14.2 and reach 17.4.

Transits from VizieR `I/355/epphot` (one cone per field), forecasts from GOST (one upload per field), 2014-07-25 to
2017-05-28.

## Results: ordinary stars (`work/rehearsal_fields.json`, `work/fields_transits.csv.gz`)

| | |
|---|---|
| GOST forecasts | 16,922 |
| of which the star has a row | 15,854 (93.7%; GOST's own page says "about 80%") |
| of which the comparison stars were seen (both witnesses) | 16,146 (95.4%) |
| **missing from the star's table, given both witnesses** | **750 of 16,146: 4.65% (95% interval 4.33-4.98%)** |
| listed without a G flux, given both | 290 (1.8%) |
| loss by field (nine fields) | 3.5% to 5.3% |
| loss by magnitude | 3.6% at G 11-12, 3.9% at 12-13, 4.8% at 13-15.5 |
| loss by across-scan field angle | 4.0-5.3% below 0.30 degree; 13.4% (90 of 671) at 0.30-0.33; 0.6% (10 of 1,570) beyond |
| after a loss, the next expected transit is lost too | 31 of 739: 4.2% (same as the base rate: **losses do not cluster**) |
| runs of consecutive losses | 688 single, 31 double, none longer |
| stars by number of losses | 38 with none; the worst lost 11 of 86; none lost more than a quarter |
| forecast and clock agree (under a quarter of rows from one witness only) | 306 of 309 stars |

The two witnesses are not interchangeable. 776 forecasts had the comparison stars missing; in 458 of them the star
itself has a row, so the clock was wrong, not the scan absent. The clock added 1,129 transits GOST did not forecast,
and the star has a row for only 408 of them. With comparison stars a median of 5.5 arcminutes away (DR3 has few
sources with transits), the clock mislabels the field's edge. In DR4 every source has transits and the comparison
stars will be arcseconds away; this number should fall and must be re-measured.

So for a run of k consecutive absences the mundane model is 0.0465 x 0.042^(k-1) per expected transit
(`oddsky.analysis.absence.DR3_LOSS`). It is a model: no run of three occurred in these 16,146 transits (below 1.9e-4
per transit at 95%).

## Results: transit ids (`work/transit_id_check.json`)

DR4's on-board table has no time column: the time, field of view and CCD row are packed in `transit_id`, and the
instrument decodes them. Checked on the 185,376 DR3 transits of the nine fields: the decoded time (Lindegren et al.
2018, eq. 1) differs from the barycentric epoch time by -393 to +360 s (light travel allows 500); the decoded field of
view equals GOST's for 15,854 of 15,854 matched transits and the CCD row for 15,807 (99.7%).

## Results: stars known to be faint (`work/rehearsal_deep.json`, `work/deep_transits.csv.gz`)

Each expected transit gets an estimate of the star's magnitude then, interpolated between its measured neighbours in
time (within 60 days each side; leave-one-out for transits that are present). 3,947 transits have one, 147 of them lost.

| estimated depth below the star's bright state | lost | of | rate |
|---|---|---|---|
| under 1 mag | 66 | 1,735 | 3.8% |
| 1-2 | 38 | 937 | 4.1% |
| 2-3 | 36 | 1,053 | 3.4% |
| 3-4 | 5 | 200 | 2.5% |
| over 4 | 2 | 22 | 9.1% (95% interval 2.5-28%) |
| both bracketing transits at least 3 mag down, estimate brighter than G 18.5 | 4 | 135 | 3.0% (1.2-7.4%), 25 stars |

- **The method recovers the known minima**: all 143 stars show an event measured at least 2 mag below their bright
  state and 97 one at least 3 mag below (median deepest 3.1; the catalogue's median trimmed range is 3.2).
- **It shows no cross-match hole for any of them.** A star 3 mag down loses transits no more often than at maximum.
  The whole sample lost 246 of 6,255 (3.9%).
- **This does not test OS-0014's case**, for three reasons. These stars fade over months, and the cross-match has a
  step that merges the clusters of a variable source (Torra et al. 2021, sect. 5.2). They were selected on a measured
  range above 3 mag, so a star that lost its faint transits altogether would not be in the sample. And only 22
  transits are more than 4 mag down, where OS-0014 was 6: 2 lost is consistent with 4% and with 25%.
- Two runs of three losses occurred, both mundane: Gaia DR3 4300621023463517824 at G 9.5, not faint at the time (three
  transits in eight hours, each with all 12 comparison stars seen), and Gaia DR3 2922967416664657792 at G 11-12 on its
  way down. Bright stars lose transits in runs. With the ordinary sample that is 2 runs of three in about 22,400
  transits.

## What the simulator covers and DR3 could not (`tests/test_absence.py`, `tests/test_absence_dr4day.py`)

The on-board table, second sources and the all-source tables do not exist in DR3. Those paths are tested only against
synthetic tables with the draft data model's column names, on OS-0014's real scanning pattern (51 forecast transits;
the seven of the event at MJD 57832.87, 57833.04, 57867.03, 57867.10, 57883.11, 57883.28, 57883.36): faint transits
kept, dropped to the on-board record, given to a second source with or without photometry, kept without a flux, below
the detection limit, in a gap; and the archive closed, one table failing, a table or column renamed. A wrong name in
the draft passes these tests and fails on the day; the probe is there for that.

## DR4 names

`uv run python scripts/dr4_absence.py --names` prints all 38 with their sources. Table names are on ESA's DR4 page
(fetched 2026-11-29); column names, the schema `gaiadr4` and the DataLink retrieval types are in ESA's draft data
model of 2026-06-26 (`work/dr4_draft_columns.json`, made by `scripts/00_datamodel_columns.py`), which is a draft.
Assumed, seen nowhere: that `onboard_detection_af_xp` can be asked by position in reasonable time
(`abs.onboard.cone`), and the DataLink release label `Gaia DR4`. Also unverified: the layout of DataLink CSV replies
(the code asks for `DATAMODEL_GAIA`, whose columns the data model lists; `DATAMODEL_STANDARD` puts `source_id` in the
file metadata, which the existing `dr4day.archive.epoch_raw` does not expect).

## On the day

```bash
uv run python scripts/dr4_absence.py --stages probe                 # exit 1 lists wrong names and the nearest real ones
uv run python scripts/dr4_absence.py --no-cases                     # OS-0014 and its three neighbours first
uv run python scripts/dr4_absence.py --targets candidates.csv       # then every case and the list
```

The OS-0014 run writes `os0014_grade_draft.md`: the quantities of the sealed forecast (outcome by the test order, the
ingress band, the on-board count), for a person to check and turn into the grade. Then re-measure this file's loss
rate on DR4 before quoting any false-alarm probability.

## Limits

- 309 stars in 9 low-latitude fields, all DR3 variables. Not the sky, and not constant stars.
- A "loss" is a transit missing from DR3's published epoch photometry. DR3 does not say whether it was never matched,
  or matched and not published.
- The clock's comparison stars were arcminutes away. Edge effects are in the 4.65%.
- The excess at 0.30-0.33 degree and the near-absence beyond are reported, not explained.
- The deep sample cannot see a hole that removes a star from the sample.
- Novelty: the brief says nobody has made this measurement. That was not checked against the literature here.

## Reproduce

```bash
python3 -I hunts/H-0026/scripts/00_datamodel_columns.py <pdftotext of the draft data model>
uv run python hunts/H-0026/scripts/01_fetch.py fields    # 28 cones from VizieR, 9 kept
uv run python hunts/H-0026/scripts/01_fetch.py deep      # one mirror query (200 s) and 150 cones; the slow step
uv run python hunts/H-0026/scripts/01_fetch.py gost      # 12 uploads to GOST
uv run python hunts/H-0026/scripts/02_rehearsal.py fields && uv run python hunts/H-0026/scripts/02_rehearsal.py deep
uv run python hunts/H-0026/scripts/03_scale.py
```

The raw cones and GOST exports (45 MB) are not committed; the per-transit tables are.
