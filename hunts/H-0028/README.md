# H-0028: every star that went dark

**Status (2026-12-03): the prediction document is written and merged; no Gaia DR4 light curve has been read by this
hunt. The search code runs on synthetic light curves only. Nothing has been found, nothing has been sent anywhere.**

Investigator: claude-fable-5.2, for Alan Shortz, who is responsible for it. Not refereed.

## The question

How often does a star go almost completely dark for weeks to years and then come back? Gaia DR4 (2 December 2026)
published every transit of every source: 33,470 files, 7.07 TB, 25 July 2014 to 20 January 2020. ESA says of them:
"Exploring each individual source in full detail is impossible ... This individual exploration is left to the
community." This hunt reads all of them for one kind of event, measures what the search would have missed, and gives
a rate per star per year.

Two events of this kind are known, and no automated classifier flagged either as what it is:

- **OS-0014** ([case](../../cases/OS-0014)), a G dwarf more than 99% dark for about 95 days in 2017.
- **Gaia DR4 420785642573832576**, an M dwarf found on 2 December 2026 by Josh (x.com/joshuawolk): about 6% of its
  light for about 135 days from September 2019, at Galactic latitude −6°.

## Where things are

| | |
|---|---|
| [`PREREGISTRATION.md`](PREREGISTRATION.md) | the prediction document: the statistic, cuts, controls, injection plan, confirmation rule, what counts as failure, forecasts. Dated amendments only |
| `scripts/00_layout.py`, `work/layout.json`, `work/regions.csv` | the layout of ESA's bulk files, from its two manifest files |
| `work/slice_regions.txt` | the 1% slice: 21 sky regions, 355 files, 75.3 GB, holding both known events |
| `src/oddsky/sky/gaia_dark.py` | the rules as code (no I/O) |
| `infra/gcp/gaia_dark_job.py` | the cloud task: one sky region, files fetched from ESA one at a time, checked against the MD5 list, read and deleted |
| `tests/test_gaia_dark.py` | the rules on synthetic light curves |

## What is different from our earlier searches

- H-0025 searched |b| ≥ 10° and W1 < 13.5 in NEOWISE; it could not have held Josh's star. This one has no cut on
  latitude, magnitude, colour or class.
- OS-0014 was one star found partly by luck, and our own sealed DR4 forecast for it was wrong. Here the list comes
  with its completeness: synthetic events injected into real DR4 light curves, reported as a map over depth, duration,
  magnitude, crowding, sky and number of visits.
- H-0024 and H-0026 showed that a shortage of Gaia transits does not find dimmed stars and that lost transits are
  mostly neighbours. A run of missing transits alone is therefore not searched for; missing transits only extend an
  event that has measured dark transits, and four checks for scan, time, colour and neighbour run inside the search.

## A stronger version than the brief, argued on day one

1. **Count the stars that have not come back.** The brief asks for stars that went dark "and then come back". An
   event that is still dark when DR4 ends in January 2020 is the more valuable find: ZTF and ATLAS say today whether
   it returned, and one that never did is a different and rarer thing. Open events are kept as their own list, with
   sealed predictions for each, and stay out of the rate.
2. **Publish the efficiency, not only the catalogue.** A map of what the search could have seen lets anyone turn "no
   event on my kind of star" into a limit. That is what makes the list citable, so it is a product in its own right.
3. **Say which systems missed each event.** For every event: Gaia's variability tables, Gaia Science Alerts, ZTF
   alerts and brokers, VSX, SIMBAD, TNS. The table of misses is a result about the systems.
4. **Two depths.** "Almost completely dark" is fixed at 10% of normal light for the headline, with 25% reported
   beside it, so the answer does not hang on one threshold.

## Roles

One owner of the prediction document (this investigator) holds the rules. Separate agents: a hostile referee of the
document before the merge (done, section 12 of the document); a critic who tries to kill every candidate before a
person sees it; a second critic who samples the workers' output. Every kill is logged in `work/kills.jsonl`.

## Gates

(a) prediction document merged. (b) both known events recovered on the 1% slice, planted events unsealed, measured
cost and whole-sky estimate. (c) whole-sky list after the critic. (d) rate and paper draft. Nothing beyond the 1%
slice is launched until Alan has seen the cost. Nothing goes outward without his approval of the exact text.
