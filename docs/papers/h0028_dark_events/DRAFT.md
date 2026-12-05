# Stars that went dark in Gaia DR4: a whole-sky search of the epoch photometry, its completeness, and a first rate

**Draft of 4 December 2026. Not submitted anywhere. Not reviewed by a professional astronomer.**

Author: Alan Shortz (Oddsky; alan@oddsky.ai). He is responsible for every statement here.

How it was made: the search was designed, coded, run and written up by an AI agent (Claude, Anthropic) working under
the author's direction, with separate AI agents acting as referee, auditor and critics. The author is a software
developer, not an astronomer. Every number below is produced by code in the repository
(github.com/AlanShortz/oddsky, `hunts/H-0028`); the table of record is `hunts/H-0028/RESULTS.md`, and numbers quoted
in this draft are copied from it and must be re-read from it before any submission.

Target: an AAS journal (AJ) or MNRAS. This draft is the argument and the structure; the tables are in the repository.

## Abstract

Gaia Data Release 4 publishes the photometry of every transit of every source. We searched all of it, 1.2 × 10¹¹
transits of 2.75 × 10⁹ sources, for stars that fall to a tenth of their normal light or less for weeks to years. The
rules, the controls and the criteria of failure were fixed and published before any DR4 light curve was read, and
33,118 synthetic events were hidden in the data before the search under a sealed key. An event is accepted only if
ZTF or ATLAS also shows the star dark. We give (i) a catalogue of confirmed dark events, most of them cataclysmic
variables in low states, R CrB and DY Per stars and young stars, with what Gaia's classifier and the variable-star
catalogues had recorded for each; (ii) three confirmed events that no catalogue explains, one of them, on a distant
A-type star in 2017, apparently unreported; (iii) a list of events that are statistically significant in Gaia alone
and that no second survey could test; (iv) the efficiency of the search from 8.2 million injected events; and (v) a
rate: for stars brighter than G = 17, closed dark events lasting roughly 150 to 800 days occur at a few × 10⁻⁸ per
star per year, almost all on known classes of variable. We also report what failed: Gaia's photometry alone, without
a second survey or a strict significance test, yields a list dominated by chance alignments and close pairs; a
channel built to find dark events on faint stars from missing transits found nothing; and the search is nearly blind
to events shorter than about 100 days.

## 1. Introduction

- Deep, long, aperiodic dimmings of otherwise ordinary stars are rare and are found one at a time: ε Aur-like disc
  eclipses, KH 15D, the "dipper" stars, ASASSN-21qj, VVV-WIT-08, Gaia17bpp, and the systematic ZTF search for
  main-sequence dippers of Tzanidakis et al. (2025). [To be completed with a proper literature review by someone
  who knows it; the author has not read all of these papers.]
- Gaia DR4 is the first release with epoch photometry for all sources. Its own variability classification does not
  have a class for a single deep aperiodic event.
- Two events motivated the search: OS-0014 (Shortz 2026, RNAAS, submitted), and Gaia DR4 420785642573832576, found
  by Josh (x.com/joshuawolk) on the day of the release (public post, 2 December 2026) and credited to him here.
- The question is a rate, which needs a systematic search with a measured efficiency.

## 2. Data

Gaia DR4 bulk epoch photometry (33,470 Parquet files, 7.07 TB), read from ESA's public server and verified against
its checksums. Columns used: source id, transit id, G time, G flux and error, BP and RP flux. No flag is used. A
searched star has at least 20 valid transits in 10 visits (1,646,115,190 stars).

## 3. Method

All of it is in the prediction document (`PREREGISTRATION.md`, sections 2 to 8) with ten dated amendments. In short:

- **Per-transit state.** Relative to a robust bright level, a transit is quiet, down (≤ 50%), or deep (≤ 25%).
- **Event.** A run of consecutive non-quiet transits holding deep ones in at least two visits a week apart, on a
  star that is otherwise quiet (85% of its other transits, 60% of all). Depth is the median of the fainter half of
  its down transits; "dark" is 10% or less.
- **In-search checks.** Common-mode dimming of neighbours, bad times, G-only dimming, flux moved to a neighbour.
- **Significance in Gaia alone.** Isolated (no deep transit elsewhere in the star), at least four event visits, and
  at most 2% of 100 shuffles of the star's own visits produce an event as tight. Chance expectation measured by
  shuffling every star once more and judging it as a real one.
- **Confirmation.** ZTF data-release light curves (SNAD mirror) and ATLAS forced photometry, by fixed rules.
- **Controls.** Planted events (blind), two real events recovered on a 1% slice before the whole sky was run, Gaia
  Science Alerts that faded, a critic and an auditor.
- **Completeness.** Injection into real light curves with Gaia's own error and detection curves.

## 4. Results

4.1 *Controls.* Planted events were recovered at 0.98 of the rate predicted by injection; ZTF and ATLAS judged 270
of them and confirmed none. Both real controls were recovered blind, and a third, a published main-sequence dipper,
was recovered without being targeted.

4.2 *The catalogue.* Table 1 (`work/catalogue.csv`). Classes, and for each event which of Gaia's variability flag,
Gaia's classifier, Gaia Science Alerts, VSX and SIMBAD had a record of the star.

4.3 *Three events without an explanation.* Gaia DR4 1833311158287283584 (A-type star, 2017; Fig. 2); Gaia DR4
420785642573832576 (M dwarf, 2019; found by Josh, x.com/joshuawolk); Gaia DR4 4510405299420128128 (blue dwarf with repeated low
states, probably an uncatalogued cataclysmic variable).

4.4 *Significant in Gaia alone.* Table 2 (`work/gaia_only_untested.csv`), with the share confirmed among those a
second survey could judge.

4.5 *Efficiency.* Fig. 1 and Table 3: by depth, duration, magnitude, latitude, crowding and number of visits.

4.6 *Rate.* Table 4. Two estimates, with their assumptions.

## 5. What failed, and what that says about Gaia DR4 epoch photometry

- Without the significance test, 37,232 candidates pass the in-search checks; with the test as first coded, chance
  still explained half of the list. The cause was a difference between the code and the registered rule, found by
  audit after unblinding; we report both versions.
- Missing transits are not evidence of darkness for a faint star: the channel built on them returned fewer events
  than chance predicts.
- Close pairs within 5 arcsec produce multi-visit "dark" stretches in the fainter-looking component that ATLAS does
  not see.
- A permanent brightening (a nova, an FU Ori outburst) reads as a dark event that began before the data.
- The registered quiet rule is too loose for noisy stars; durations in the catalogue are lower limits.

## 6. Discussion

- What kinds of star go dark: the confirmed list is dominated by VY Scl-type low states and R CrB-type declines. A
  main-sequence star going dark for months is, at these durations, rarer than about 10⁻⁸ per star per year.
- The three unexplained events and what would settle each (a spectrum; continued monitoring; the sealed predictions).
- What this search cannot say: anything under 100 days, anything fainter than G = 19, most of the sky before 2018.
- What would improve it: Gaia's epoch astrometry for the scan-angle check, the on-board detection table for faint
  stars, LSST for confirmation in the south.

## Acknowledgements and data

Gaia (ESA/DPAC); ZTF and the SNAD mirror; ATLAS forced photometry; SIMBAD, VizieR, VSX (AAVSO), NASA ADS. Josh
(x.com/joshuawolk) for the event he found. The catalogue, the efficiency map, the code and the full record of amendments are
public at github.com/AlanShortz/oddsky under `hunts/H-0028`.

## Before this could be submitted

1. A professional astronomer reads it. The classes in particular were assigned from catalogues by rule.
2. The literature review of section 1 is written by someone who has read the literature.
3. Check K7 (scan angle) was run from the commanded scanning law (A12, A13); confirm it against epoch astrometry
   when ESA's DataLink serves it.
4. The rate is recomputed with the estimator registered in section 8 of the prediction document, or the departure
   is defended.
5. Josh is asked how he wishes to be credited, and whether he wants to be an author. Not yet asked: nothing has
   been sent to anyone.
