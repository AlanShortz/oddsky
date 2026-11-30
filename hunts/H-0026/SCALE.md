# H-0026: the all-sky absence survey, costed

Written 2026-11-29, three days before Gaia DR4. Nothing here has been run against DR4. Every number is in
`work/scale.json` (`scripts/03_scale.py`), split into what ESA publishes, what this hunt measured on DR3, and what is
assumed. Prices are from memory and one aggregator page and are marked UNVERIFIED in the script: Google's pricing pages
could not be read on the day.

## The question

For every star brighter than G = 15 (about 37 million: the brief's figure, to be replaced by the release-day query
below), at every time Gaia's scanning law crossed it between July 2014 and January 2020: was it matched at its normal
brightness, matched faint, detected on board and matched to nothing, or absent? Then list the runs of absences.

## What it needs from DR4

| product | served how (ESA DR4 page, 2026-11-29) | rows | volume | needed |
|---|---|---|---|---|
| `epoch_photometry` | DataLink only | 121,845,163,512 | 7.2 TB | the G rows of 37 M stars: about 2.8 billion rows, 2.3% of the table |
| `onboard_detection_af_xp` | TAP | 154,760,472,468 | 1.9 TB | detections within 1.5 arcsec of the candidates only |
| `all_source_astrometry` + `all_source_photometry` | TAP | 2,793,009,568 each | 610 GB + 755 GB | id, position, G of the 37 M; and of every source within 1.5 arcsec of a candidate |
| `commanded_scan_law` | TAP | 17,327,341 | 985 MB | optional: a forecast for candidates without GOST |
| `gaia_gap` | TAP | 30,162 | 346 kB | all of it: scans the pipelines excluded |

2.8 billion rows assumes 75 transits per star (5.5 years at about 14.6 a year, 94% observed as in the rehearsal).
Kept as transit id, time, magnitude and error in Parquet that is about 67 GB.

**The on-board table is not needed in bulk.** The first pass uses epoch photometry alone: the comparison stars are
the other bright stars of the same sky pixel (at G < 15 the nearest dozen are within a few arcminutes almost
everywhere), and a transit they have and the star lacks is an absence. The on-board table is then asked, by cone, only
where a run of absences was found.

**GOST is not needed in bulk either, and could not be had** (its form takes 10,000 positions; 37 M is 3,700 uploads).
In the rehearsal the field clock alone vouched for 95.4% of GOST's forecasts and added 1,129 transits GOST did not
forecast. The all-sky pass runs on the clock; GOST (or `commanded_scan_law`) is fetched for candidates.

## How many false candidates

If DR4 loses transits of ordinary stars as DR3 did (4.65% of expected transits, the next one lost 4.2% of the time:
losses did not cluster), mundane losses alone give, over 37 M stars with 75 transits each:

| run of at least | per star | all sky |
|---|---|---|
| 2 absences | 0.14 | 5.3 million |
| 3 | 0.0060 | 221,000 |
| 4 | 0.00025 | 9,100 |
| 5 | 0.000010 | 380 |
| 6 | 4e-7 | 16 |

These multiply a rate measured on 309 stars far beyond what 309 stars can support: no run of three was seen in 16,146
transits, so the rate of runs of three is below 1.9e-4 per transit (95%), and the table's 8e-5 is a model, not a
measurement. The first thing the all-sky run produces is the real table. Requiring the absences to fall in at least two
visits (days apart, different scan directions) is the cut that matters; OS-0014 has seven in three.

## Two ways to get the epoch photometry

How DR4 is served in bulk is **not announced**. ESA's DR4 page names the archive (TAP and DataLink) and partner data
centres (CDS, ASDC, ARI, AIP, Flatiron) for "the data (or a subset thereof)". On 2026-11-29 the bulk-download host
(`cdn.gea.esac.esa.int/Gaia/`) had directories for DR1 to DR3 and the focused product release and none for DR4 (from
a delegated reading, not re-fetched here). DR3's epoch photometry was there as 3,386 gzipped CSV files by HEALPix
range, 74 GB. A HATS copy of DR3's source table is on AWS (STScI/LINCC); no DR4 copy, and no copy of any epoch
table, has been announced by anyone that was found.

**Path A, DataLink (exists for certain).** 5,000 ids per request for a logged-in user: 7,400 requests. At an assumed
four minutes a request and two at a time that is 10 days (2.6 days at one minute, 38 at fifteen). About 500 GB of CSV
passes through one small VM that keeps 67 GB. Cloud cost: about $5 of VM and $1.30 a month of storage. The cost is
ESA's patience, not dollars: this is 7,400 heavy requests in release fortnight, and should be asked of the helpdesk
first.

**Path B, bulk files (if they exist).** The whole 7.2 TB streamed once and filtered to 37 M ids: 20 hours at an
assumed 100 MB/s, 50 core-hours of parsing at 40 MB/s a core, about 25 VM-hours of `n2d-standard-4` spot: $1.25, or
$12.50 if parsing is ten times slower. Nothing but the 67 GB is stored. Storing all 7.2 TB for a month would be $144
and is not needed.

Either way the analysis itself is about 206 core-hours (20 ms a star: the rehearsal's 6.4 s for 309 stars, file
reading included) and under $3.

**So the all-sky run is under $50 on either path and nowhere near $500.** What decides feasibility is wall time and
ESA's limits. The $500 line would only be crossed by storing the raw tables for months or by a bulk copy that has to
be pulled out of another cloud at about $0.12/GB (7.2 TB: $860). Do not do either.

## The on-board follow-up

By cone, one candidate at a time, at an assumed 20 s a query: 380 candidates (runs of five) is two hours; 9,100 (runs
of four) is two days; 221,000 (runs of three) is 51 days and is not feasible by cone. If the on-board table appears
as bulk files, all 1.9 TB (12 bytes a row) is 13 core-hours and the follow-up is free at any threshold. Whether the
TAP server answers a cone on `ra_low_precision, dec_low_precision` in seconds or scans 155 billion rows is **unknown**;
`scripts/dr4_absence.py --stages probe` times it on one position.

## Google Cloud Batch design (as `infra/gcp/`)

Same project, bucket, service account and worker shape as the NEOWISE passes (`infra/gcp/README.md`). Not written as
code: the input format is unknown until the release.

| | |
|---|---|
| unit | one task = one HEALPix level-5 pixel (12,288; the existing `pixels_*.txt` lists) |
| inputs | `runs/absence/ids/pixel=N.parquet`: DR4 id, position, G of every star with G < 15 in the pixel, made once from one TAP query per level-2 pixel (192 queries of about 190,000 rows). Path B: the bulk files whose HEALPix range overlaps the pixel, streamed, never stored. Path A: the pixel's ids in DataLink chunks of 5,000, from a single queue VM, not from Batch |
| task | read the pixel's transits; for each star take the 12 nearest stars within 2.5 mag as its clock; `oddsky.analysis.absence.classify` with no on-board table; `events`; write `runs/absence/{lightcurves,events,reports}/pixel=N.parquet|json` |
| output | per star: counts per class, completeness; per event: bounds, transits, visits, depth limit; per pixel: the measured loss rate and its clustering, which is the false-alarm model for that pixel |
| idempotent | a pixel with a report is skipped; resubmit after preemption |
| workers | `n2d-standard-4` spot, 2 tasks a VM, parallelism 25 (path B: the CDN sets the pace, start at 8) |
| memory | a pixel holds about 3,000 stars and 230,000 transits on average and about 50 times that in the plane: under 1 GB |
| then | candidates with a run in two or more visits: `scripts/dr4_absence.py --targets candidates.csv` (the on-board table, the all-source tables, GOST) |

A border effect to handle: a star at a pixel's edge has its comparison stars in the next pixel. Level-5 pixels are 1.8
degrees across and the clock uses stars within arcminutes, so read a 3 arcminute rim from the neighbours or accept
losing the clock for under 1% of stars; decide after timing.

## What cannot be known until the release

1. Whether bulk files of epoch photometry exist, where, in what partitioning, and how fast the host serves them.
2. How long one 5,000-id DataLink request takes on release week, and how many may run at once.
3. Whether `onboard_detection_af_xp` answers a cone query in seconds.
4. DR4's own mundane loss rate and whether its losses cluster (the table above is DR3's).
5. Whether DR4's cross-match still drops faint transits of bright stars at all. If OS-0014's light curve has its
   five deep transits in DR4, the survey is still a completeness measurement but most "absences" will be mundane.
6. Rows per bright star, and so everything that scales with 2.8 billion.

## The release-day query

One ADQL job, about a minute if the magnitude column is indexed:

```sql
SELECT COUNT(*) AS n_stars, SUM(a.matched_transits) AS n_transits
FROM gaiadr4.all_source_photometry AS p
JOIN gaiadr4.all_source_astrometry AS a ON a.source_id = p.source_id
WHERE p.phot_g_mean_mag < 15
```

`n_stars` fixes the DataLink request count (`n_stars / 5000`) and `n_transits` the rows; with those `03_scale.py`
gives the dollars on both paths (change `n_stars` and `transits_per_star` in `ASSUMED`). **It answers the dollar
question: under $500 unless `n_transits` comes back above about 100 billion, which it cannot (the whole table has 122
billion).** It does not answer the wall-time question. That takes one timed request, to be made the same hour: the
epoch photometry of 5,000 of those stars through DataLink (one call of `oddsky.dr4day.absence.datalink` with a
logged-in session, timed by hand). Under two minutes: path A finishes in a week. Over fifteen: wait for
bulk files or ask the helpdesk.

## Not done

- No scanning-law forecast from `commanded_scan_law` exists in Oddsky (GOST is used through its web form). The all-sky
  pass does not need one; a candidate list above 10,000 would.
- The Batch task and job spec are a design. `infra/gcp/` has no file for this.
- No timing of `classify` at scale: 20 ms a star is one laptop run on 309 stars. Time one pixel first.
