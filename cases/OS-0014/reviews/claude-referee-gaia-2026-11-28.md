# Referee report: OS-0014, the Gaia bookkeeping claims (C30-C33) and the DR4 forecast

Referee: claude-referee (Claude Fable 5.2), 2026-11-28. Scope: claims C30-C33 and
`predictions/dr4_occultation.md` only. Everything here was done outside the Oddsky tools (ARI Heidelberg
mirror of DR2/DR3 through `oddsky.data.gaia.adql`, GOST, arXiv PDFs, ESA's draft DR4 data model); scripts,
raw tables and printed outputs are in `reviews/gaia-2026-11-28/`. I edited no existing file and recorded no
claims in `case.yaml` or the ledger (instructed not to).

## Verdict

**The inference survives: the star's missing Gaia transits and its new duplicate flag are, with high
confidence, a consequence of the 2017 occultation, and I put the probability that both are unrelated to it
at about 1%.** What does not survive is the precision of C33 (the counts do not say *which* visits are
missing), and the forecast should not be sealed as written: its outcome B would be graded true in a world
where DR4 plainly records Gaia's detections of the dark star, because DR4 publishes an on-board detection
log and all-source tables that the forecast does not look at.

## Attacks and results

### 1. Definitions

The ESA archive and its documentation site are **unavailable** (every page is the "Preparing for Gaia DR4"
notice). Definitions below come from the mirror's `TAP_SCHEMA` (`docs/tapschema.out`), the EDR3 papers and
ESA's draft DR4 data model (June 2026).

- `matched_observations` (DR2, "Amount of observations matched to this source") and `matched_transits`
  (DR3, "The number of transits matched to this source") are the same quantity: field-of-view transits the
  cross-match assigned to the source id. The cross-match is redone from scratch every cycle, so the
  subtraction is only legitimate if DR3 kept the DR2 transits. **It did, and DR3 says so directly:**
  `new_matched_transits` = 3 and `matched_transits_removed` = 0 for the star (Gaia Collaboration 2021,
  the EDR3 summary: the fraction of DR2 transits retained is (m-n)/(m-n+r) = 17/17). In two fields with both
  releases, `new_matched_transits` equals the DR3-DR2 difference for 98.2% of 5,743 stars. The subtraction
  is sound, and `new_matched_transits` is the better number to quote.
- `visibility_periods_used` counts groups of observations separated by at least four days **that were
  used in the astrometric solution** (Lindegren et al. 2021, sect. 4.4). For this star all 20 matched
  transits are astrometric (`astrometric_matched_transits` 20; 175 of 176 along-scan observations good),
  so 13 is the number of periods spanned by the 20 matched transits.
- `duplicated_source`: another source id lay within the duplicate radius, one id was kept, and the
  observations assigned to the discarded id were not used. Radius 0.4" in DR2, 0.18" in DR3, 0.12" in DR4
  (Lindegren et al. 2021 sect. 4.4; draft DR4 data model). Because the radius shrank, true -> false is
  common (274 of 5,743 stars, 4.8%); **false -> true is rare: 93 of 62,759 (0.15%) over 33 fields, 1 of
  2,639 in the target's own field.**
- `phot_g_n_obs` counts CCD observations in the G mean; `astrometric_n_obs_al` counts along-scan CCD
  observations in the astrometric solution. Not checked against the official DR2/DR3 data-model pages
  (unavailable).

### 2. Base rates in a larger, different control sample

33 cones of 1 degree radius over the sky, every DR3 star with G 11.5-13.5: 62,759 controls
(`b_controls_fetch.py`, `g_controls_dr3only.py`, `h_final_rates.py`). Each star's `new_matched_transits`
is compared with the median of its 30 nearest neighbours. The target has 3 against 8 (ratio 0.375).

| | n | ratio <= 0.375 |
|---|---|---|
| all controls | 62,759 | 27 (0.043%) |
| controls with `matched_transits_removed` = 0, as the target | 60,902 | **0** (95% upper limit 4.9e-5); lowest ratio 0.50 |
| duplicate flag false -> true, same id (the target's case) | 93 | **0**; lowest ratio 0.80, median 1.00 |
| duplicate flag true in both releases | 241 | 2 (both with 7 and 27 transits removed) |

- All 27 low-ratio controls had 3 to 27 transits *removed* in the DR3 cross-match; 21 have
  `ipd_frac_multi_peak` > 10 and no five-parameter solution. They are resolved pairs whose transits were
  redistributed. The target has 0 removed, `ipd_frac_multi_peak` 0, RUWE 1.15, a five-parameter solution.
- **The attack "a duplicate flag turning on commonly comes with a large deficit" fails.** Among the 93
  false -> true stars none gained less than 80% of what its neighbours gained. The flag by itself does not
  cost a star its new transits.
- Under the mundane hypothesis the two anomalies are therefore separate rare events: below 5e-5 for the
  deficit, about 1.5e-3 for the flag (4e-4 in this field). Even taken as one event the coincidence is
  below 5e-5 for a star chosen for an unrelated reason.

### 3. The scanning-law comparison

- GOST re-fetched independently: identical to the investigator's export (51 transits, time difference 0).
- GOST against the catalogue for the six nearest controls (1.0' to 2.5' away;
  `gost_vs_catalogue.csv`): predicted/catalogue transits added in the DR3 year are 7/8, 9/9, 8/8, 8/8, 7/7,
  7/6; totals to the DR3 cutoff 25/25, 27/28, 26/25, 26/27, 26/25, 26/26. **GOST is good to +-1 transit
  in this field.** The target: 9/3 and 27/20.
- Cutoffs: DR2 ends 2016-05-23 (MJD 57531.5), DR3 ends 2017-05-28 08:45 (MJD 57901.36). The scripts use
  57531.0 and 57901.0; no predicted transit falls in either half-day, so nothing changes.
- Gaps (Lindegren et al. 2021, Table 1): decontamination #6 is MJD 57622-57639; the nearest listed
  anomaly to the event transits is MJD 57863.5-57864.0, three days before the 57867 pair. None of the
  nine predicted transits falls in a listed gap.
- A static cause (a companion, a neighbour) would lose transits at random among all 27. With 7 missing
  and at most 1 of them before the DR2 cutoff, that has probability 0.0017.
- **The visibility-period arithmetic is right (GOST gives 11 periods to the DR2 cutoff and 16 to the DR3
  cutoff) but the conclusion drawn from it is not unique.** 13 - 11 = 2 says the three newly matched
  transits span two new periods. Sixty-three subsets of the nine predicted transits give exactly 13
  (`e_gost_compare.out`). Two are physically reasonable:
  (a) the two pre-event transits (57675.5, 57695.4) plus one transit that adds no period (a DR2-era
  transit newly matched: 17 of 18 predicted were matched in DR2), with all seven event transits missing;
  (b) one pre-event transit plus both ingress transits (57832.87, 57833.04), with the five deep-phase
  transits and one pre-event transit missing.
  What is robust: at least four of the seven event transits are unmatched, and at least one of the three
  event visits is entirely missing.
- An unexplained detail that bears on (a) against (b): the star's G mean gained 8 CCD observations for 3
  new transits (about 26 expected). In DR3, 19 of its 176 astrometric CCD observations are not in the G
  mean; 3.8% of field stars are short by as many. About two of the 20 matched transits are in the
  astrometry and not in the photometry. Reading (b), with the ingress pair matched but kept out of the
  mean, would produce that; so would chance. I could not establish whether the EDR3 mean rejects
  outliers (Riello et al. 2021 describes flag-based exclusion only).

### 4. Alternatives that do not involve the event

- **Neighbours.** Nothing within 4.4" in DR3 or DR2 (`near15_*.csv`). The nearest sources are G 19.0 at
  4.4", 20.1 at 5.3", 19.1 at 5.7".
- **Resolved duplicity.** `ipd_frac_multi_peak` 0, `ipd_frac_odd_win` 0, RUWE 1.15, `non_single_star` 0.
  `ipd_gof_harmonic_amplitude` is 0.148 and DR3 excess noise is 0.08 mas (significance 4.8), neither
  compared with controls. Resolved pairs in the control sample lose transits throughout and show
  `matched_transits_removed` > 0; the star shows neither.
- **Spectroscopic binarity (C13).** At 2.35 mas parallax an orbit giving tens of km/s is far below 0.1":
  it cannot make a second source. The 1.8-day, 1.5% signal moves the star 0.008" in the cross-match's
  magnitude coordinate.
- **Proper motion** 10.2 mas/yr: ordinary.
- **The changed cross-match.** This is where the investigator's reading gains support rather than loses
  it. Torra et al. 2021 (sect. 5.1) add on-board magnitude as a clustering coordinate in the EDR3
  cross-match, one magnitude counting as 0.5". Detections six magnitudes fainter sit 3" away in that
  space and form their own cluster. Sect. 5.2 describes a post-processing step that merges clusters with
  centres within about 120 mas and no common scan, written for variable sources; its worked example
  (Gaia16abo) was split in the DR2 cycle and "flagged as a duplicated source". The star's counts are what
  that step failing would leave.
- **Spurious-detection rejection.** Torra et al. sect. 3 rejects detections in predefined regions and
  magnitude ranges around sources brighter than G = 16. I could not establish whether the bright source's
  position comes from the same scan's detection or from the catalogue. If the faint detections had been
  discarded before the cross-match, no second source would exist and the duplicate flag would be an
  unrelated 0.15% coincidence, so the flag argues against this route.

### 5. The forecast

**Not mutually exclusive as written.** A (second-source route) and C can both hold; so can A (two faint
transits) and C (two normal ones) among five. A grading order fixes it.

**Not gradeable without judgment** in three places:
- "G transit" is undefined for rows that are listed without a flux. In the draft DR4 data model a row of
  `epoch_photometry` can have `g_n_obs` = 0 and a NaN flux, and rejected observations stay in the table
  with flags (`phot_ccd_proc_flags` bits 6 and 7). Transits matched and rejected appear; transits never
  matched to the source do not.
- The second-source search is 0.5" in outcome A and "a 1" cone on `gaia_source`" under Grading.
- In DR4 `gaia_source` is a high-quality subset. `duplicated_source`, `astrometric_duplicate_source_id`,
  `matched_transits` and the "loser of a duplication scenario" bit (`quality_flag` bit 3) are in
  `all_source_astrometry`. A cone on `gaia_source` cannot find a discarded duplicate.

**It misses the tables that decide the question.** From the draft DR4 data model:
- `onboard_detection_af_xp` (TAP) "contains all confirmed on-board detections", including those
  "classified on-ground as spurious", with time, field of view, a position good to about 0.2" and the
  on-board G magnitude. Whether Gaia detected something faint at the star's position at the seven
  predicted times is answerable from this table whatever the cross-match did.
- `all_source_astrometry` exists because of "the decision to publish epoch astrometry for all sources
  detected on board by Gaia, regardless of their fate in the subsequent data reduction chain". A second
  source made from the faint detections may be listed there with epoch astrometry and no epoch
  photometry. As written that is outcome B, titled "The absence is in DR4".
- For a kept duplicate, "Observations assigned to the discarded source identifier(s) were not used."
  If DR4 still splits the star, its own light curve will have the hole. That supports B being larger
  than A.

**Is A nearly impossible?** No. Nothing I found says the faint detections are discarded before the
cross-match (see 4), and the cross-match paper describes a step meant to merge exactly this case. Nothing
I found says DR4's cross-match fixes it either. 0.30 / 0.50 is defensible for the outcomes as defined; I
would not move either by more than 0.05.

**Probabilities otherwise.** C at 0.03 is fair. D at 0.17 is fair only because of the ambiguities above;
with them fixed, 0.12.

### 6. Wording

See the next section.

## Most plausible mundane explanation remaining

A fault of the DR3-cycle cross-match confined to this star and to the 2016-17 data, unrelated to its
brightness. Nothing in 62,759 controls looks like it. About 1%.

## Required wording changes

**C30.** No change required. Optional: add "GOST agrees with the catalogue to +-1 transit for the six
nearest comparison stars (referee, 2026-11-28)".

**C31, last sentence.** Replace "Gaia was pointed at the star during the event about six times and those
transits were not kept under its identity." with:

> The scanning law put Gaia on the star seven times during the event. At least four of those seven, and
> most likely all seven, are not among the transits DR3 matched to the star (new_matched_transits 3,
> matched_transits_removed 0). The counts do not say which, nor what Gaia recorded at those times.

Also add after "the star 8": "(three transits would add about 26: roughly two of the star's 20 matched
transits are not in the G mean, unexplained)".

**C32.** Replace the text with:

> Reading of the counts (inferred, not seen in any transit): during the deep phase the star was about 6
> mag fainter than its catalogue entry. The DR3 cross-match clusters detections by position and on-board
> magnitude, one magnitude counting as 0.5 arcsec (Torra et al. 2021, sect. 5.1), so such detections form
> a cluster of their own unless a later step written for variable sources merges it back (sect. 5.2).
> The duplicate flag (another source id within 0.18 arcsec was discarded and its observations not used)
> is what a failed merge would leave. If so, Gaia's raw data hold the occulted star at five to seven
> epochs; whether DR4 publishes them, and in which table, is the forecast sealed in
> predictions/dr4_occultation.md.

("Gaia holds G, BP and RP ... at up to five epochs" asserts measurements nobody has seen.)

**C33.** Replace "So the visits missing from DR3 are the three during the event, including the ingress
visit, and no others." with:

> DR3 therefore added two visibility periods where the scanning law offers five (two before the event,
> three during it). The simplest reading is that the two pre-event visits were kept and all three event
> visits are missing, ingress included; one pre-event visit plus the ingress visit also gives 13. The
> count fixes how many periods were added, not which.

And replace "same scripts and tables as C30-C31": neither committed script reads
`visibility_periods_used` or groups GOST transits into periods, and `gaia_bookkeeping.csv` has no such
column. Cite the script once it exists (my `e_gost_compare.py` and `a_target.out` reproduce 11, 13, 16).

**Forecast, "What is known today".**
- Replace "The visits that are missing are the three during the event, the ingress included, and no
  others." with the C33 replacement.
- Replace "A star six magnitudes fainter than its catalogue entry is, to a cross-match, either a spurious
  detection beside a bright star or a different source. The flag suggests the second happened and the
  duplicate was removed." with the second and third sentences of the C32 replacement.
- "0 of 285 controls" may become "0 of 285 controls here and 0 of 60,902 in 33 other fields".

No change to the title, the hook or the ladder status follows from this review.

## The forecast: change it, then seal

The file is untracked, so it has not been sealed by a commit. Change before committing:

1. **Grading order.** "Test C, then A, then B; the first that holds is the outcome; otherwise D."
2. **Define a G transit.** "A row of the star's `epoch_photometry` with a finite G flux, whatever its
   rejection flags. Rows in the window without a flux are reported and make the outcome D."
3. **Second source.** "A source within 1.0 arcsec of the star in `all_source_astrometry` (not only
   `gaia_source`), other than the star, with `all_source_photometry` G or raw G > 16.5." Use 1.0" in both
   the outcome and the Grading paragraph.
4. **Rename B** to "The star's DR4 light curve has a hole", and delete "the event would have to be read
   from the transits that are missing".
5. **Add a third forecast**, graded independently of A-D:

   > `onboard_detection_af_xp` lists, for at least three of the five window transits (within 0.02 d of
   > MJD 57867.03, 57867.10, 57883.11, 57883.28, 57883.36), a detection within 1.5 arcsec of the star
   > with on-board G (21 - g_mag/64) fainter than 16.5: probability 0.85. A detection brighter than 14
   > at two or more of them: 0.03. Void if the table is absent from the release or cannot be queried by
   > position.

   Also record, without a probability, whether a second source within 1.0" has `epoch_astrometry`
   transits in the window.
6. **Probabilities** A 0.30, B 0.55, C 0.03, D 0.12.
7. Say that the data-model facts come from ESA's draft of June 2026 and may differ in the release.

The ingress forecast and P1 can stand. Note beside the ingress forecast that reading (b) in attack 3
predicts the ingress transits are present in the star's light curve.

## Decisive follow-ups (2 December)

1. `onboard_detection_af_xp` within 1.5" of the star, MJD 57830-57890.
2. `all_source_astrometry` within 1" of the star: `duplicated_source`, `astrometric_duplicate_source_id`,
   `quality_flag`, `matched_transits`, `matched_semesters`.
3. The star's `epoch_photometry` and `epoch_astrometry`: which of the 27 predicted transits to MJD 57901
   are present settles C33.

## Tool fixes

- `scripts/os0014_gaia_bookkeeping.py` should fetch `new_matched_transits`, `matched_transits_removed`,
  `visibility_periods_used` (both releases) and compute GOST visibility periods; C33 is not reproducible
  from what is committed.
- Controls from one field cannot give a base rate for a rare flag: the target field has 3 flagged stars
  in 2,643. Use several fields, and split controls by `matched_transits_removed`.
- A GOST client with period grouping belongs in `src/oddsky`, with the comparison against neighbours'
  catalogue counts as its built-in check.
- `gaia.adql` asks the closed ESA archive three times before every mirror query; remember the failure
  for the session.
- Mirror notes worth keeping: a 1 degree DR2 cone at ARI takes about 4 minutes, a DR2 lookup by id takes
  seconds; `gaia.aip.de/tap/sync` cancels cone queries after about 2 s (three attempts, all "statement
  timeout"), so it was not used.
- The DR4-day tooling should know `all_source_astrometry`, `all_source_flags.has_epoch_photometry`,
  `onboard_detection_af_xp` and `epoch_astrometry`; in DR4 a cone on `gaia_source` is not "every source".
- C30-C33 carry `calls: []`.

## What I could not check, and why

- Official DR2/DR3 data-model pages and the DR3 online documentation: **unavailable** (archive closed).
- Fabricius et al. 2021: not read.
- Whether the spurious-detection classifier works from the catalogue position of a bright source; whether
  the EDR3 G mean rejects outliers: not established from the papers read.
- Which transits were lost: needs epoch data, which DR3 does not publish for this star.
- Outside the two fields with DR2 cones, the gain is `new_matched_transits`, not the DR3-DR2 difference
  (equal for 98.2% of stars where both exist).
- The draft DR4 data model is a draft. Its PDF and the papers were read from `/tmp` and are not in the
  repository (arXiv 2012.06420, 2012.03380, 2012.01533, 2012.01916; the data-model zip is linked from
  https://www.cosmos.esa.int/web/gaia/dr4).

## Files (`cases/OS-0014/reviews/gaia-2026-11-28/`)

Run order: `a_target.py`, `b_controls_fetch.py`, `f_controls_analyse.py`, `g_controls_dr3only.py`,
`b3_dr2_by_id.py`, `h_final_rates.py`; `d_gost.py`, `e_gost_compare.py`; `c_tapschema.py`. Each `.out` is
the printed result. `controls/` holds the raw mirror tables (33 DR3 cones, 2 DR2 cones), `gost/` the raw
GOST exports. `controls_dr3only.csv` and `controls_table.csv` are regenerated by the `g_` and `f_` scripts
and were not kept.
