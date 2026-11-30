# Scientific opportunity map

Written 2026-11-28. Each entry says what the question is, why Oddsky in particular could answer it, what is already
known (with the search that was run), what it costs, and what would count as a result. Prior art comes from two
literature passes made that day ([digests/frontier_prior_art.md](digests/frontier_prior_art.md),
[digests/prior_art_release_diff.md](digests/prior_art_release_diff.md)); they read abstracts, not full texts, and "none
found" means the listed searches returned nothing. Archive facts are from
[digests/archive_status.md](digests/archive_status.md), each with its source page.

The ranking is a judgement. Its inputs are stated so that it can be argued with: **value** (what changes if it works),
**edge** (why this is not already done, or better done elsewhere), **test** (how the sky or an outsider can say no),
**cost**.

## Where Oddsky's advantage actually is

Reading twenty hunts against the literature gives a blunt answer about what is and is not an advantage.

Not an advantage: finding single odd objects in survey light curves. Tzanidakis et al. (2025) searched 63 million stars
for dippers; Flaires found 823 mid-infrared flares in 40 million galaxies; the Gaia variability pipeline had already
classified three of the microlensing events Oddsky "confirmed". Agent-driven anomaly vetting, archive access over MCP,
claim ledgers, adversarial referee agents and literature checks all have 2026 preprints. A hunt of the form "search
N million stars for X, vet the survivors" will mostly rediscover, and it did: every novelty claim in the first twenty
hunts was cut back by a referee.

An advantage, on the evidence:

1. **Work that is too tedious to fund.** Completeness measurements, artificial-star tests, re-deriving a published
   table, reading every row of a reject table. Oddsky's one external paper came from this (AllWISE profile-fit errors:
   46 of 48 "vanished" stars were a catalogue's mistake).
2. **Aggregates nobody reads as measurements.** A catalogue's error column, its count of matched transits, its
   previous release. Three of the four instruments in the blueprint are of this kind.
3. **Following things up.** Published one-off objects are rarely revisited. The first case's two new facts (the star
   is back to normal; the 2025 "recovery" is a calibration step) are of this kind. No prior art was found for doing it
   systematically.
4. **Forecasting data.** A release date is a free experiment. Oddsky has the plumbing to seal and grade.

## Tier 1: do next

### 1. The transits that are not there

**Question.** Which stars did Gaia cross while they were too faint to be recognised as themselves?

**Evidence.** OS-0014 was at least 99.3% occulted for about 95 days in 2017. The case concluded that Gaia had not
sampled the event. The scanning law says Gaia crossed the star seven times during it. DR3 matched three new transits to
the star where 285 neighbours gained a median of nine (none as few as three); its count of visibility periods is the
scanning-law prediction minus exactly the three visits of the event; its duplicate flag turned on between DR2 and DR3
(`cases/OS-0014`, claims C30 to C33). A star six magnitudes below its catalogue brightness is not matched to itself.

**Why it matters beyond one star.** Gaia DR4 publishes the transits of every source. If unmatched transits are simply
absent from those light curves, then the deepest events (the ones this project exists to find) are invisible in the
largest time-domain data set in astronomy, and the only trace is a transit that the scanning law and the neighbours say
should be there. The sealed forecast for OS-0014 tests exactly that on 2 December.

**Edge.** No prior art was found for reading matched-transit counts across releases as non-detections, or for
comparing a source's transit times with its neighbours' (searches in the release-difference digest). The catalogue
columns have been public since 2018.

**Test.** `cases/OS-0014/predictions/dr4_occultation.md` (sealed). Then, with DR4: for every bright star, the transits
its neighbours within a field of view have and it does not. The false-alarm rate of the DR2-to-DR3 version is measured
in hunt H-0021.

**Cost.** Queries. With DR4, per-source DataLink requests for the star and a few neighbours; the all-sky version needs
the transit tables in bulk, which is a planning question for after the release.

### 2. A superseded catalogue is an epoch

**Question.** Does the difference between two releases of one survey measure real, slow brightness changes of stars
that have no published light curve?

**Status.** Hunt H-0021, preregistered and run on Gaia DR2 against DR3 for 476,253 stars. The difference is measured
to 0.6 mmag, and four of five validation tests failed: selecting on its significance finds sampling noise and pipeline
artefacts. One thing stands: a difference of nested means cannot exceed what the star's own scatter allows, and a
ground test registered beforehand on stars DR3 does not flag confirmed the sign for 83% of differences within that
bound and 46% outside it. A forecast on 1,170 such stars is sealed for DR4, which holds every star's transits.

**Edge.** The Gaia photometry papers advise against comparing releases source by source (Riello et al. 2021). The idea
appears for a handful of cataclysmic variables (Inight et al. 2022) and was explicitly declined for quasars (Souchay et
al. 2022). No calibrated population method was found. The astrometric analogue exists (Penoyre et al. 2022).

**Where it goes after DR4 makes it unnecessary for Gaia.** Anywhere there are releases and no light curves:
AllWISE against CatWISE2020 and unWISE (with the profile-fit check from H-0016 applied first); Pan-STARRS DR1 against
DR2; the Hubble Source Catalog's versions; SkyMapper; the Legacy Surveys. And Gaia's own BP and RP means, which give a
colour change for the same stars.

### 3. A selection function for the infrared microlensing search

**Question.** What fraction of microlensing events of a given duration, magnification and brightness does a search of
NEOWISE's twice-yearly visits find, and what rate do 118 blind recoveries then imply?

**Why.** H-0008 and H-0009 are, in their own referee's words, "not yet a survey with a known selection function". Long
events are where an isolated black hole would be; the search recovered 11 of 126 catalogued events longer than 100
days, with a cut known to lose a third of them. No systematic NEOWISE microlensing search was found in the literature,
probably because of the cadence.

**Test.** Inject point-lens events into real single-exposure light curves and run both search modes. The result is an
efficiency map, which is a publishable object whatever it says.

**Cost.** A few dollars of cloud time on the existing pipeline (`infra/gcp/`). Needs a person's approval.

### 4. Grade the forecasts, with nulls

Gaia DR4 on 2 December grades 17 case predictions and five sealed documents (H-0009, H-0014, H-0015, H-0018, and the
two sealed in this session). At least eight other public repositories sealed DR4 forecasts. The contribution left to
make is a scorecard that says, for each forecast, what a forecaster with no hypothesis would have scored
(`analysis/nullforecast.py`, hunt H-0022). Three of the six H-0009 stakes are already rated by the project's own later
analysis at half their sealed probability. Publishing that is the point.

## Tier 2: strong, with a known obstacle

### 5. Rescue AllWISE from its Reject Table, at catalogue scale
The submitted note proves the mechanism for 19 of 46 stars and gives a lower limit on the rate. `allwise.best_duplicate()`
already encodes the criterion. Run over the 31,549 two-test failures it would turn a list into a correction table, replace
the 2MASS arbiter with a direct one, and test the clustering of failures in ten Tiles. Then cross-match against published
AllWISE-based motion and variability samples: the bad entries carry spurious motions of median 847 mas/yr. Obstacle: the
journal has not answered on the first note (AAS83275).

### 6. Is twice-seen right?
The tool grades a catalogue against a deeper one and claims to be "the part of an artificial-star test the sky has
already run". It has never been compared with a real artificial-star test. PHAT (Williams et al. 2014) publishes
artificial-star results for M31 fields that the Hubble Source Catalog also covers. One field settles it. If it holds:
Hubble or JWST as truth for ground catalogues in Local Group dwarfs; Spitzer GLIMPSE as truth for WISE at low latitude;
a completeness-by-crowding card for Gaia DR4. Obstacle: none but the work.

*Done 2026-11-29, hunts/H-0027: it did not hold as stated. PHAT could not settle it (its artificial stars grade PHAT,
the deepest catalogue of those fields, so there is nothing deeper to grade it against); ANGST and GHOSTS could. Read
that page before building on twice-seen.*

### 7. A failed-supernova limit that is honest about its size
H-0012 searched nearby galaxies for luminous stars that vanished and found none it had not been shown. Hunt H-0023
computes what that null constrains; see its README for the number and for what would tighten it.

### 8. The standing watch
For every published star whose behaviour was a one-off (Tzanidakis's 81 dipper candidates, the ASASSN-21qj class,
published "vanishing" stars, the Gaia alerts that were never classified): what has it done since the paper? One light
curve per object per quarter from ATLAS, ZTF and ASAS-SN, a Skeptic report, a line in a public table. Credit to the
discoverers. No prior art found, and the weakest of those negative searches, so check again before building.
Obstacle: ZTF public data after DR25 and ATLAS queue limits.

### 9. Gaia's alert completeness, measured
The H-0009 referee found that Gaia alerted on 5 of 47 catalogued lenses peaking in 2016-17. DR4's epoch photometry and
its `science_alerts` table (10,856 rows) make "what did the alert stream miss, by magnitude and amplitude" a clean,
bounded measurement about a major survey.

## Tier 3: worth a pilot

- **SPHEREx forced photometry** at the eight infrared sources H-0012 and H-0013 left "undecided". There is no source
  catalogue, so cutouts are the only route and few will have done it. One module.
- **Sixteen years in three surveys.** Pan-STARRS DR2 detections (2009-2014), Gaia DR4 (2014-2020) and ZTF (2018-2025)
  tile the time axis with little overlap and are now all scriptable without an account. The systematics are those of
  item 2, across instruments.
- **Two points per star, with a real reference.** The M31 inner-disk excess (a factor of three to five over the LMC)
  is the largest unexplained number in H-0019 and its catalogue was never refetched after the paging fix.
- **Hubble non-detections.** HSC v4 records them, which allows disappearance tests at Hubble depth in small fields.
- **Cheap spectra.** Three O/B stars whose infrared excess vanished, within reach of amateur spectrographs; 28 fading
  galactic nuclei that need one classification spectrum each. These need people, not agents.

## Parked, with the reason

- **More dipper and flare hunts** of the H-0001/H-0002 kind: directly scooped, and Oddsky's versions have no
  completeness to set against the published ones.
- **Rubin.** Only alerts are public to non-members; DP1 and DP2 are proprietary for two years; DR1 is expected in
  2028. Revisit when a data product, not an announcement, is open.
- **A foundation model for light curves.** AION-1, AstroM3 and others exist. Oddsky's comparative advantage is the
  check, not the embedding.

## What would change this map

- The OS-0014 forecast resolving as "ordinary star" (item 1 is wrong at its root).
- H-0021's DR4 forecast failing (item 2 measures calibration, not stars).
- An outside astronomer reading any of it. No ranking by agents substitutes for that.
