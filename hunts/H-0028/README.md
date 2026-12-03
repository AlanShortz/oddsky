# H-0028: every star that went dark

**Status (2026-12-03, gate b): the search has run on 1% of Gaia DR4's epoch photometry (21 sky regions, 75 GB, 17.7
million searched stars). It recovered both known events without being told where they were, and the planted events
were recovered as often as predicted. One registered failure happened (F3): as written, the candidate list is mostly
chance pairs of faint visits, so the cuts need an amendment before the whole sky is run. Nothing is vetted, nothing
new is claimed, nothing has been sent anywhere. The whole-sky run (estimated $8 to $15) waits for Alan.**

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

## Results on the 1% slice

Every number is in `work/slice_a_summary.json` (first pass, with planted events), `work/slice_b_summary.json` (second
pass, clean), `work/plants_summary.json` and `work/slice_b_efficiency_summary.json`, made by `scripts/02_slice.py`,
`04_unseal.py` and `05_efficiency.py` from the outputs of `infra/gcp/gaia_dark_job.py`.

**The data.** 355 files, 75.26 GB, 1,288,638,846 transits of 29,012,177 sources; 17,701,916 are searched stars (at
least 20 valid transits in 10 visits). 9% of searched stars are brighter than G = 17 and 17.5% brighter than G = 18.

**The two controls, found blind (the task is given no ids).**

| | tier | deep transits | visits | depth (median) | faintest | closed | K1 to K4 | shuffle |
|---|---|---|---|---|---|---|---|---|
| OS-0014 | M, dark | 3 | 2, 16.3 d apart | 0.3% | 0.3% | yes | pass | 0 of 20 |
| Josh's star, Gaia DR4 420785642573832576, found by Josh (x.com/joshuawolk) | M, deep | 8 | 2, 16.8 d apart | 13% | 6.3% | no (open) | pass | 0 of 20 |

Josh's star in Gaia's own photometry: normal until MJD 58715.7 (20 August 2019); 14% to 23% on MJD 58760; 6% to 13%
on MJD 58777; 58% to 65% on MJD 58828 and 75% at the last DR4 transit, MJD 58855 (7 January 2020). So Gaia saw it go
down and most of the way back, and DR4 ends before it is quiet again: it is an open event by our rule. Its depth by
the registered definition (the median of its down transits) is 13%, which puts it in the "deep" class, not "dark",
although its faintest transits are at 6%. Neither control has a catalogued DR4 neighbour within 2 arcsec.

**Planted events (blind, key unsealed after the candidate list was written).** The salt matches the hash in the
prediction document. 330 stars were planted; 22 were recovered as candidates passing K1 to K4. Of the 244 in cells
with enough same-rule injections to predict, 17 were recovered where 14.0 were expected (chance of 17 or fewer:
0.91). F2 did not happen. Most planted events are unrecoverable by construction: 91 fell between transits, and most
of the rest are on stars so faint that every dimmed transit is below Gaia's limit. The planted stars are listed in
`work/planted_ids.txt`; the second pass has none.

**Efficiency (second pass: 220,420 injected events in 44,084 real light curves).** Share recovered as a candidate
passing K1 to K4; `work/slice_b_efficiency.csv` has every cell with its 68% interval, by magnitude, latitude, number
of visits, crowding and region.

![efficiency map](work/slice_b_efficiency.png)

| light remaining | 20 d | 50 d | 100 d | 200 d | 400 d | 800 d |
|---|---|---|---|---|---|---|
| G 13 to 17: 3% | 0.01 | 0.19 | 0.51 | 0.77 | 0.83 | 0.65 |
| G 13 to 17: 0.3% | 0.00 | 0.02 | 0.09 | 0.23 | 0.36 | 0.46 |
| G 17 to 18: 3% | 0.00 | 0.01 | 0.09 | 0.27 | 0.47 | 0.57 |
| all searched stars: 3% | 0.00 | 0.02 | 0.06 | 0.10 | 0.13 | 0.13 |

- **This search is nearly blind to dark events on faint stars, which are most stars.** A star at G = 18 that loses 97%
  of its light is at G = 21.8, below Gaia's limit: its transits vanish and the rule, which needs measured dark
  transits, has nothing to hold. For the reference event (3% for 100 days) the efficiency is 0.69 at G < 13 (26
  trials), 0.62 at G 13-15, 0.48 at 15-17, 0.09 at 17-18, 0.01 at 18-19 and zero beyond. In 29% of all injections
  every dimmed transit was lost. A 0.3% event (OS-0014's depth) is recovered a fifth as often as a 3% one even at
  G 13-17, for the same reason.
- Events of 20 days or less are not found (two visits a week apart are required).
- The null row (30% remaining) is recovered in 0.16% of trials; worst magnitude cell 0.27%. F7 did not happen.
- Checks: K1 and K2 removed no injection; K3 removed 107; **K4 removed 4,509 of 19,059**, nearly all in crowded cells.
  Of events injected as dark and recovered, 73% are measured as dark, 15% as deep and 11% shallower.
- The detection curve (`work/detection_curve.json`): a source has a row in 95% of expected scans to G = 19.5, 82% at
  20.1, 52% at 20.6, 27% at 20.9.

**The candidate list (second pass), and the failure.** 524 candidate blocks on 465 stars (523 tier M, 1 tier X; 31
dark, 436 deep, 57 shallower by the median rule); 236 pass K1 to K4. **The shuffle control expects 495 chance tier M
candidates. That is failure F3**: most of this list is stars with several unrelated faint visits (eclipsing binaries,
pairs resolved at some scan angles, long-period variables), two of which fell next to each other. Only 22 of the
236 passing blocks, on 15 stars, come from a star whose 20 shuffles never produce a candidate; both controls are among
them, 7 of the other 13 stars have a variable baseline, and one closed dark event on a steady star remains: OS-0014.
None of these has had the candidate-level checks (K5 to K8), an outside survey or the critic. They are not findings.
`work/slice_b_candidates.csv` lists all 524 as what they are: unvetted output of cuts that failed a registered test.

**Forecasts.** Both controls pass on the first run: forecast 0.45, happened. Efficiency for the reference event at
G < 17 and |b| > 15°: forecast 0.5 to 0.9, measured 0.58 (158 trials). Below 0.2 for 20-day events: yes (0.01).
Whole-sky candidates before K5 to K8: forecast 3,000 to 100,000; the slice scales to about 49,000.

**Not done at this gate:** the named controls (82 Gaia alerts and 33 names) have not been matched to DR4 source ids
and scored; checks K5 to K8, the outside surveys and the critic have not run on any candidate; the efficiency has no
sky map beyond the 21 regions.

## Decisions for Alan

1. **Launch the whole sky?** Estimated $8 to $15, cap $60, 4 to 6 hours, 32 connections to ESA (`COST.md`).
   Recommended only after 2.
2. **Amend the cuts after F3.** Recommended: require that none of a star's shuffles (100, not 20) gives a candidate,
   applied to injections as well, and make K4 ask for a significant gain. On the slice the first leaves 22 blocks of
   236; both controls survive it. This would be recorded as an amendment made after a failure.
3. **The faint-star blind spot.** Recommended: add a channel for a run of absences on a star that Gaia otherwise
   detects at 95%, bracketed by measured transits and confirmed in ZTF or ATLAS before it counts, with its own
   efficiency and its own false-alarm control. H-0024 says such lists are mostly artifacts, which is why it was left
   out; the efficiency map says that without it the answer covers under a fifth of the stars.
4. **Depth by the median or by the faintest transits?** By the registered rule Josh's star is "deep", not "dark".

## Where things are

| | |
|---|---|
| [`PREREGISTRATION.md`](PREREGISTRATION.md) | the prediction document, merged before any DR4 light curve was read, with amendments A1 (a code fix before the slice) and A2 (the record of the slice and of failure F3) |
| [`COST.md`](COST.md) | measured cost of the slice and the whole-sky estimate |
| `scripts/00_layout.py`, `work/layout.json`, `work/regions.csv`, `work/slice_regions.txt` | ESA's bulk layout and the 1% slice |
| `scripts/01_controls.py`, `work/controls_*.csv` | the named controls |
| `scripts/02_slice.py` to `05_efficiency.py`, `scripts/tap.py` | summaries, the detection curve, unsealing, the efficiency map, catalogue queries |
| `src/oddsky/sky/gaia_dark.py`, `infra/gcp/gaia_dark_job.py`, `infra/gcp/make_dark_job.py` | the rules as code, the cloud task, the job spec |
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
