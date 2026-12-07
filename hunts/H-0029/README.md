# H-0029: Gaia DR4 checks every period in the Variable Star Index

**Status (2026-12-07): every VSX period judged; the method's own error rate measured three ways and all four
failure conditions passed; corrections table, full per-entry table, an MCP tool and a lookup page published. Every
count is in [`RESULTS.md`](RESULTS.md), generated from the result files.**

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

**4,759,634 of the 4,833,683 VSX periods were matched to a Gaia DR4 source and judged.** The headline set is the one
whose verdicts can be trusted most: 438,240 eclipsing binaries and radial pulsators (types whose period is a clock),
named by surveys other than Gaia, with no other DR4 source within 5 arcsec.

1. **98.3% of the periods DR4 could judge are confirmed** (389,870 of 396,668). VSX is, for these stars, a good
   catalogue.
2. **5,475 are contradicted (1.4%)**: DR4 sees a strong period of its own and nothing at the catalogued one. **80% of
   them (4,360) are daily aliases**: the catalogued frequency is DR4's plus or minus a whole number of cycles per day,
   the one mistake a ground survey can make and Gaia cannot. The share is 87% for Catalina, 86% for Pan-STARRS, 90%
   for ZTF and 86% for ASAS. Another 128 are whole multiples (the catalogued period is 1.5, 3 or 4 times DR4's).
3. **The error rate depends on who measured the period** (`work/wrong_by_family.png`): Pan-STARRS-named stars 7.7%
   (a few dozen visits per star), ASAS 2.7%, Catalina 2.1%, the literature 2.6%, ZTF 0.7%,
   ASAS-SN 0.2%, Kepler 0.9%. By type, **RRc stars are the most often wrong: 9.2%** (1,723 of 18,652), nearly all of
   them daily aliases; Gaia's own classifier calls 1,223 of the contradicted RRc stars RR Lyrae.
4. **1,189 periods are right but imprecise**: DR4's period sits within 10/T of the catalogued one but outside the
   precision VSX quotes. **97,123 confirmed periods are improved at least tenfold** by DR4 (`work/refined_periods.parquet`).
5. **Gaia DR3's own periods** (1.9 million coherent entries in VSX, not independent of DR4): 0.64% contradicted where
   uncrowded.
6. **Crowded fields are reported apart** (728,715 coherent entries): 1.9% wrong, including 5,128 MISIDENTIFIED (the
   catalogued period is the strongest period of a DR4 neighbour within 5 arcsec). Gaia's photometry of a star with a
   neighbour depends on the scan angle; these verdicts are less certain and nothing checked them independently.

**How often the method itself is wrong** (measured on the full run, with checks fixed before the audit pass):

| check | result |
|---|---|
| ZTF, an independent survey, referees 200 random contradictions | sides with DR4 in **145 of 149** decided (97.3%), with VSX in 4; 32 undecided |
| 40,179 planted random wrong periods on stars whose true period DR4 confirmed | confirmed anyway **0.39%**; caught 62% |
| 18,350 planted daily aliases | confirmed anyway **0.08%**; caught 65% |
| 20,321 planted whole multiples (×1.5, ×3) | confirmed anyway **1.09%**; caught 63% |
| 86,782 noise series (DR4 non-variable stars against VSX periods) | contradicted **0**; confirmed 0.03% |
| Kepler, K2, CoRoT, TESS periods (years of space photometry) | 13 contradicted of 1,562 judged (0.8%) |

**Files**: `work/corrections.csv` (26,319 coherent entries: CONTRADICTED, MISIDENTIFIED, IMPRECISE, NOT_SEEN, each
with DR4's period or source, the `crowded` and `refereed_range` flags and a link to its VSX page); every judged entry in
[`h0029_period_audit.parquet`](https://github.com/AlanShortz/oddsky/releases/download/h0029-data/h0029_period_audit.parquet)
(4.76 million rows); any star at [oddsky.ai/periods](https://oddsky.ai/periods) or through the `period_audit` tool.

## What went wrong, and what is still weak

- **A separate agent broke the first version before it ran** (amendment A2). It counted every transit as independent,
  and on real Gaia light curves random periods of 20 to 900 days came out "confirmed" 19 to 36% of the time; it called
  slightly imprecise periods wrong; it confirmed periods 1.5 to 4 times too long; it called correct narrow-eclipse
  periods "not seen". All fixed and re-tested before any star outside the pilot was judged.
- **The first look at real output changed two rules** (amendment A3, after one crowded bulge shard): 71,472 NOT_SEEN
  verdicts became INCONCLUSIVE because their light curves do vary, and crowded stars left the headline. Both changes
  are stricter; the original verdicts are kept in the table (`verdict_prereg`).
- **The noise check is weak by construction**: a star Gaia calls non-variable has no strong period, so it cannot be
  contradicted. The planted periods and ZTF carry the weight.
- **Not refereed**: contradictions brighter than G = 12 (185 in the headline set; ZTF saturates there), the southern
  crowded fields, and every MISIDENTIFIED verdict. A factor of exactly 2 is never judged (the eclipsing-binary
  convention), so an RR Lyrae listed at twice its period counts as confirmed.
- **The family is the survey that named the star**, not necessarily the one that measured the period.

Nothing has been submitted to VSX. Corrections go to its moderators only in batches they agree to, and only with
Alan Shortz's approval of the exact text.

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
