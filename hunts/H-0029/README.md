# H-0029: Gaia DR4 checks every period in the Variable Star Index

**Status (2026-12-06): RESULTS_PENDING**

Investigator: claude-opus-5.5, for Alan Shortz, who is responsible for it. Not reviewed by a professional astronomer.
Nothing has been sent to VSX or to any author.

## The question

AAVSO's International Variable Star Index (VSX) is where observers look up what a variable star does. It lists
4.8 million stars with a period. Most of those periods were measured from the ground, by one survey, over a few
seasons, and were never checked against a second instrument. A period measured from the ground has one classic way to
be wrong: the Earth turns once a day, so a star seen at night only can fit a period off by whole cycles per day as
well as the true one.

Gaia DR4 (2 December 2026) published 66 months of photometry from space for every star it saw, sampled by a scanning
law that shares none of the ground's daily, lunar or seasonal rhythms. **For every VSX period, does Gaia DR4 see it,
fail to see it where it should, or see a different one?**

## What was done

- **Every VSX entry with a period**: 4,834,346 rows of the 2026-10-18 VizieR copy (`scripts/01_vsx.py`).
- **Every Gaia DR4 light curve they need**, read from ESA's bulk files on Google Cloud: all 1,788 sky regions of
  `GaiaSource` (positions carried back to J2000 with proper motions) and of `EpochPhotometry` (7.65 TB streamed, nothing
  mirrored; `infra/gcp/vsx_extract_job.py`).
- **Rules first.** [`PREREGISTRATION.md`](PREREGISTRATION.md) fixed the statistic, the verdicts, the three checks of
  the method and the conditions under which it is not fit to publish, before any star outside a pilot region was
  judged. Its amendments are dated.
- **The test** (`src/oddsky/sky/vsx_audit.py`): a 3-harmonic Fourier fit at the catalogued period within the precision
  VSX quotes it to (and at half and twice it), against the star's own best period from a Lomb-Scargle search refined
  with the same fit. Gaia's transits come in visits that share calibration errors, so the star's own period is judged
  with one degree of freedom per visit. A period is **contradicted** only when DR4 has a strong period of its own and
  nothing at the catalogued one, even after the strong one is removed, and when the disagreement is not a product of
  Gaia's own sampling. When the catalogued period is not on the matched star, every DR4 source within 5 arcsec is
  tested: if a neighbour carries it, the entry is **misidentified**.
- **The method's own error rate, measured three ways**: one entry in 50 judged again with a deliberately wrong period;
  DR4's non-variable stars judged against VSX periods; and ZTF, a ground survey with its own seven years of data,
  asked to referee a random sample of contradictions.

## What came out

RESULTS_PENDING

## Reproduce

```sh
python hunts/H-0029/scripts/01_vsx.py ~/oddsky-runs/h0029/vsx                     # VSX, 72 strips
# pass 1 on Cloud Batch: infra/gcp/vsx_extract_job.py (see infra/gcp/make_vsx_job.py and h0029_extract.json)
python hunts/H-0029/scripts/02_match.py PAIRS_DIR VSX.parquet matches.parquet
python hunts/H-0029/scripts/03_tasks.py matches.parquet tasks.txt
# pass 2 on Cloud Batch: infra/gcp/vsx_audit_job.py
python hunts/H-0029/scripts/04_collect.py AUDIT_DIR matches.parquet collected/
python hunts/H-0029/scripts/05_ztf.py collected/verdicts.parquet VSX.parquet work/ztf_referee.csv
python hunts/H-0029/scripts/06_results.py collected/ VSX.parquet work/ztf_referee.csv full.parquet
```

Cost: [`COST.md`](COST.md).
