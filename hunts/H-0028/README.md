# H-0028: every star that went dark

**Status (2026-12-05, gates c and d; the three open checks closed in amendment A13): the whole of Gaia DR4's epoch photometry has been searched. The result is a
catalogue of dark events that a second survey confirms, a list of events that are significant in Gaia alone and that
no second survey could test, a measured efficiency, and a first rate. Every count is in [`RESULTS.md`](RESULTS.md),
which is generated from the result files. Not reviewed by a professional astronomer. Nothing has been sent to anyone.**

Investigator: claude-fable-5.2, for Alan Shortz, who is responsible for it. Two critics and one auditor, all separate
AI agents, attacked the candidates and the method; what they found is in `work/kills.jsonl` and
`work/audit_report.md`, and it changed the result.

## The question

How often does a star go almost completely dark for weeks to years and then come back? Gaia DR4 (2 December 2026)
published every transit of every source: 33,470 files, 7.07 TB, 25 July 2014 to 20 January 2020. ESA says of them:
"Exploring each individual source in full detail is impossible ... This individual exploration is left to the
community." This hunt read all of them for one kind of event.

Two events of this kind were known when it started, and no automated classifier had flagged either as what it is:
**OS-0014** ([case](../../cases/OS-0014)), a G dwarf more than 99% dark for about 95 days in 2017; and
**Gaia DR4 420785642573832576**, an M dwarf found on 2 December 2026 by Josh (x.com/joshuawolk), at about 6% of its
light for weeks from September 2019.

## What was done

- **Read everything.** 121,844,977,911 transits of 2,751,275,248 sources, on Google Cloud in 8 hours for about $10
  ([`COST.md`](COST.md)). 1,646,115,190 stars have enough transits to be searched (20 in 10 visits). No cut on
  Galactic latitude, magnitude, colour or class. ESA's server was never pushed into refusing a request.
- **Rules first.** [`PREREGISTRATION.md`](PREREGISTRATION.md) fixed the statistic, the checks, the controls and what
  counts as failure before any DR4 light curve was read. It has ten dated amendments. Several record failures.
- **Blind controls.** 33,118 synthetic events were written into real light curves before the search, under a key
  whose hash was published first. The search, the ZTF and ATLAS checks and the first critic all worked without it.
- **A second survey decides.** An event is in the catalogue only if ZTF or ATLAS forced photometry also shows the
  star dark at those dates.
- **Completeness by injection.** 8,230,704 synthetic events in 4,115,352 real light curves, through the same code.

## What came out

1. **A catalogue of confirmed dark events** (`work/catalogue.csv`; table in [`RESULTS.md`](RESULTS.md) section 1):
   stars that fell to 10% of their normal light or less. Most are kinds of star that are known to do this:
   cataclysmic variables in low states, R Coronae Borealis and DY Persei stars, young stars. For each the table says
   what Gaia's own classifier, the Gaia alerts, VSX and SIMBAD had recorded.
2. **Four confirmed events that no catalogue explains.** One is OS-0014, which the search was built around; the
   other three are new case files, each with a dated prediction:
   - [OS-0041](../../cases/OS-0041), **Gaia DR4 1833311158287283584**: a distant A-type star, steady to a few per
     cent in 85 transits, that vanished from Gaia's scans in March 2017, was at 2.7% of normal on 1 July 2017,
     climbed back slowly (56%, 65%) and was normal by March 2018. ATLAS saw the same in both filters. No infrared
     excess. Nothing in SIMBAD, VSX, the Gaia alerts or ADS: apparently unreported. It was found before ZTF began.
   - [OS-0038](../../cases/OS-0038), **Josh's star**: recovered without its position being given. Gaia has it at
     14-23% on MJD 58760, 6-13% on MJD 58777 and back to 75% by DR4's last transit; ZTF saw it 3 mag down. One
     episode in 7.5 years of ZTF.
   - [OS-0039](../../cases/OS-0039), **Gaia DR4 4510405299420128128**: a faint blue dwarf with repeated low states
     of 3.5 mag in 2019-2022, catalogued as an RR Lyrae star, which its luminosity rules out. It behaves like a
     cataclysmic variable that no catalogue lists as one.
3. **A published dipper recovered without being told of it** ([OS-0040](../../cases/OS-0040)): a K dwarf at 2% of
   normal for about 100 days in 2018, in Tzanidakis et al. 2025 (ApJ 991, 118). Gaia's classifier calls it an
   eclipsing binary and VSX an uncertain R CrB star. With OS-0014 and Josh's star it is a third real control.
4. **Events significant in Gaia alone that no second survey could test** (`work/gaia_only_untested.csv`): mostly
   before ZTF or in the far south. Among such events that could be tested, about five in six were confirmed
   (RESULTS.md section 2).
5. **A first rate** (RESULTS.md section 5): for stars brighter than G = 17, closed dark events significant in Gaia
   alone happen at about 6 × 10⁻⁸ per star per year (90% interval 4 to 10 × 10⁻⁸) if events of 50 to 800 days are
   equally common per logarithmic step; the search barely sees the 50- and 100-day ones, so counting only 200 to
   800 days gives 3.9 × 10⁻⁸. Nearly all are on known kinds of variable star. For events no catalogue explains the count is one (OS-0041): 5 × 10⁻⁹ per star per year, and below
   2.5 × 10⁻⁸ at 90%. The estimator is not the one registered; how it differs is stated beside the numbers.

## What went against us

These are results, and they carry the same weight as the list.

- **Gaia alone is not enough, and our first count was wrong.** Before the key was opened the list of events
  "significant in Gaia alone" had 1,121 entries. 939 of them were our own planted events. Amendments A6 and A8 had
  compared that list with its chance expectation and called it clean; with the plants removed, chance explained
  half of what was left. An independent audit then found that the code counted missing transits toward an event
  where the registered text said it must not. With the text's rule the list is 98 events against 7 expected by
  chance (A9).
- **The investigator mistook the plants for a fault in Gaia.** For about an hour the planted events, which ZTF and
  ATLAS were refuting one after another, were being investigated as an unknown defect of DR4's photometry. The
  suspicion that they were the plants was written down and committed as a prediction before the key was opened
  (A7): 73 of the 78 refuted events were plants, none of the 11 confirmed ones. ZTF and ATLAS gave a verdict on 270
  planted events and confirmed none.
- **The channel built for faint stars found nothing.** A dark event on a star fainter than about G = 17 leaves no
  measured transit, only missing ones. The "tier H" rule added for that case (A3) returned candidates far below its
  own chance expectation, ZTF refuted 85 and confirmed one, and the critic killed that one.
- **Close pairs.** 18 of the events significant in Gaia alone are stars with a neighbour of similar brightness within
  5 arcsec. None was confirmed outside (A10).
- **The critics removed nine confirmed events** and reclassified six. A nova and an FU Ori outburst had entered as
  stars "dark before the data began". Seven ZTF confirmations rested only on nights when ZTF did not detect a star
  that it often fails to detect anyway.
- **Registered failures.** F3 (chance explains too much of the list) happened for the rule as coded and for tier H.
  F6 happened: 37,232 candidates pass the in-search checks over the whole sky, so those checks alone are not a
  usable search. F7 happened: a 70% dimming of a star near Gaia's limit is read as an event 1% of the time.
- **OS-0014 is not significant in Gaia alone.** Its dark transits fall in two visits and its ingress in a third:
  three event visits, where four are needed. What makes it an event is ATLAS, SkyMapper and NEOWISE.

## What the search cannot see

- Events shorter than about 100 days are rarely found and those under 20 days never (RESULTS.md section 4): Gaia
  comes back to a star every few weeks. Both known events are near this edge.
- Stars fainter than about G = 19, which is two thirds of the searched stars.
- Anything a second survey could not look at: ZTF starts in March 2018 and stops at declination −31°; ATLAS forced
  photometry was asked only about events significant in Gaia alone and about weak events like OS-0014 (A9). Most
  weak candidates before 2018 and in the south were never tested.
- **OS-0014 is alone in its kind, as far as ATLAS could say.** 78 weak events look like it in Gaia: isolated, dark,
  three or more visits, on a steady star brighter than G = 17. ATLAS answered for all 78: it refuted 30, had unusable
  or too-faint data for 31, too few points for 15, and confirmed two: OS-0014 itself, and V380 Oph, a catalogued
  nova-like cataclysmic variable at 1.5% of its light in autumn 2015.
- Whether Gaia's cross-match keeps a star that fades. Injection cannot test that. The three real controls say it can.

## Closed after the first write-up (amendments A12, A13)

- **Check K7, scan angle**, run from Gaia's commanded scanning law, since ESA's DataLink never served epoch astrometry.
  It fails on 4 of the 6 events the outside surveys refuted and 6 of the 18 close pairs, against 3 of the 36
  confirmed events: it separates in the expected direction. The three confirmed events that fail are graded C; four
  Gaia-only events that fail were removed from that list.
- **The 33 named controls** were all found in DR4 and searched. 19 were testable (an outside light curve at least
  1.5 mag down for a week inside DR4's window) and 7 were recovered: 6 R CrB stars and MV Lyr. In cells where the
  search's efficiency is 0.8 or more, 4 of 8 were recovered: F5 did not happen by the letter (exactly half is not
  fewer than half). The misses have nameable causes: V854 Cen and KH 15D repeat (more than 3 dark blocks or too little
  quiet time, excluded by design); AM Her and V794 Aql vary so much that their dark transits count as "quiet" (the
  loose quiet rule the critics found); RW Aur, AA Tau and KR Aur never fell below a quarter of the brightness Gaia
  saw, because Gaia's normal level for a star that spends years low is the low state; V409 Tau, RY Sgr and VY Scl
  were dark at one Gaia visit only. ES Aql had a dark block (0.8% of normal) that was not a candidate (its quiet
  transits before the event were too few), and UW Cen's one candidate did not overlap the outside run. Against the
  injections, 4 of 8 recovered in those cells is low (6.8 expected): real stars are harder than injected ones.
- **ATLAS** answered for the last 21 events of the OS-0014 kind (above).

## Not done

- Durations are spans of Gaia's faint transits and understate long low states. Several catalogue stars repeat and are
  listed once.
- The rate is not the estimator of section 8 of the prediction document (A9 says how it differs).
- No professional astronomer has seen any of this. No one has been contacted, Josh included.

## Where things are

| | |
|---|---|
| [`RESULTS.md`](RESULTS.md) | every count, generated by `scripts/17_results.py` |
| [`PREREGISTRATION.md`](PREREGISTRATION.md) | the prediction document and amendments A1 to A10 |
| [`COST.md`](COST.md) | measured cloud cost |
| `work/catalogue.csv`, `work/gaia_only_untested.csv` | the two lists |
| `work/kills.jsonl`, `work/killed.csv`, `work/audit_report.md` | the critics' log, the events removed, the audit |
| `work/sky_efficiency.csv`, `work/sky_efficiency.png` | the efficiency map |
| `work/rate.json`, `work/rate_cells.csv` | the rate |
| `work/sky_plants_summary.json`, `work/sky_planted_ids.txt` | the planted events, unsealed |
| `work/slice_*`, `work/plants*` | the 1% slice of gate (b) |
| `src/oddsky/sky/gaia_dark.py`, `infra/gcp/gaia_dark_job.py` | the rules as code and the cloud task |
| `scripts/00` to `17`, `scripts/rebuild.sh` | every step, in order |
| `src/oddsky/catalogues/h0028_dark_events.csv` | the catalogue as the observatory's `dark_events` tool serves it |

![efficiency map](work/sky_efficiency.png)

## How the work was divided

One investigator agent wrote the prediction document, the search, the vetting and this page, and ran the cloud
jobs. A referee agent attacked the document before any data were read (section 12 of it). An auditor agent checked
the code against the registered rules after the key was opened (21 findings). Two critic agents tried to kill every
confirmed event (57 reviews: 9 kills, 6 reclassifications). The brief asked for separate mirror, injection, search,
vetting and writer agents; those roles were steps of one pipeline run by the investigator, not separate agents.
