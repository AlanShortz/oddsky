# H-0028 prediction document: every star that went dark in Gaia DR4

Written 2026-12-03 by claude-fable-5.2 for Alan Shortz, who is responsible for it. It is on `main` before this hunt
reads any Gaia DR4 light curve. Anything decided later is a dated amendment at the end, saying what was known when it
was made. Nothing above the amendments is edited after the merge.

**The question.** How often does a star go almost completely dark for weeks to years and then come back? Find every
such event in Gaia DR4's per-transit photometry (25 July 2014 to 20 January 2020, T = 5.49 yr), measure what the
search would have missed, and give a rate per star per year.

## 1. What had been looked at when this was written

- **OS-0014's DR4 light curve had been read** (2 December, `cases/OS-0014/predictions/dr4_occultation_grade.md`): 46
  transits, three of them at 0.33% of normal light on MJD 57867 and 57883, two ingress transits 0.28 and 0.54 mag down.
  The statistic below was written knowing those numbers. OS-0014 is a **design control**: recovering it shows the code
  runs, not that the search is sensitive.
- **Josh's star (Gaia DR4 420785642573832576) has not been read by this project.** What is known comes from the public
  post of its finder, Josh (x.com/joshuawolk), on 2 December 2026, and from two table lookups made here on 3 December:
  an M dwarf, G about 17.8, that fell to about 6% for about 135 days from September 2019; no `vari_summary` row; ZTF
  alerts with no class. The cuts were written knowing "6%", "135 days" and "September 2019", and knowing that DR4 ends
  in January 2020, so the event may not have its end inside DR4. It is a **semi-blind control**: the numbers are
  second-hand and its transits have not been seen.
- **The bulk files**: ESA's two manifest files (`work/layout.json`: 33,470 data files, 7.075 TB, 1,788 sky regions that
  are HEALPix cells of level 2 to 6), and the Parquet footer of one file (`region=2220`, file 1): column names and
  types, 3,750,126 rows, and the per-column minimum and maximum of its two row groups. No row was read. One row is one
  transit of one source; files are ordered by `source_id`. The meaning of the bits in `transit_acq_flags`,
  `transit_proc_flags`, `phot_ccd_proc_flags` and `xp_ccd_info_flags` was **not known** when this was written.
- Earlier hunts, all on other data: H-0024 and H-0026 (Gaia DR3: the cross-match usually keeps stars that fade; lost
  transits of ordinary stars are 4.65% and do not cluster; a shortage of transits does not find dimmed stars), H-0025
  (NEOWISE, |b| ≥ 10°, W1 < 13.5: could not have held Josh's star).
- The code (`src/oddsky/sky/gaia_dark.py`, `infra/gcp/gaia_dark_job.py`) was written and run on synthetic light curves
  only (`tests/test_gaia_dark.py`). A separate agent, given this document and no data, reviewed a first draft before
  the merge; what it found and what was done about it is in section 12.

## 2. Data and searched stars

Every file under `Gaia/gdr4/Photometry/EpochPhotometry/data/`, each checked against `_MD5SUM.txt` before it is used.
No cut on Galactic latitude, magnitude, colour or class. Columns read: `source_id`, `transit_id`, `g_obs_time`,
`g_flux`, `g_flux_error`, `bp_flux`, `rp_flux` and their errors, `g_n_obs` and the two transit flags (kept with the
stored light curves, not used by any rule). Times are `g_obs_time`, days of BJD(TCB) after 2455197.5; MJD is that
plus 55197.0. A G magnitude is zero point − 2.5 log10(`g_flux`), with the zero point measured per region from the
file's own `g_mag` column.

- A **valid transit** has a finite `g_flux` > 0 and a finite `g_flux_error` > 0. A row without one is "observed,
  unmeasured": it is not an absence and it does not end a block. No flag is used. If one is used later, only bits that
  ESA documents as window truncation, gate mismatch or a failed image fit may make a transit invalid, the choice is
  made without looking at any star's fluxes, and it is an amendment made before the 1% slice is searched.
- A **visit** is a set of a star's valid transits with no gap longer than 1.0 day.
- **Bright level** B: with U the median flux of the brighter half of the star's valid transits, B is the median of the
  valid transits with flux ≥ 0.5 U. For a constant star that is its median; it stays put while the star is dark for up
  to half of its transits. **Scatter** s: 1.4826 × the median absolute deviation (about their own median) of
  ln(flux/B) over transits with flux ≥ 0.7 B, floor 0.01.
- With r = flux/B and σ = sqrt(s² + (error/B)²), the transit's uncertainty in units of the bright level, each valid
  transit is **quiet** if 0.75 ≤ r ≤ 1.33 or |r − 1| ≤ 4σ; **down** if r ≤ 0.50 and not quiet; **deep** if r ≤ 0.25
  and down; **other** if none of these. (A faint star's noisy low transit is quiet on purpose: it is not evidence.)
- A **searched star** has at least 20 valid transits in at least 10 visits, of which at least 12 are quiet.

## 3. The event

A **block** is a maximal run of a star's consecutive valid transits, in time order, none of which is quiet, that
contains at least one deep transit. Transits brighter than normal ("other" with r > 1.33) are members like any
non-quiet transit. One quiet transit standing alone between two such runs does not end the block (a neighbour's
transit given to the star would otherwise split a real event); it is counted in `n_bridged`. A block is a
**candidate event** when all of these hold:

1. it has at least 2 deep transits, in at least 2 visits, and its first and last deep transits are at least 7.0 days
   apart (tier **M**, measured); or it has at least 1 deep transit and at least 2 down transits and, counting deep
   transits and **absences** (below) together, at least 4 in at least 3 visits spanning at least 14 days (tier **X**,
   mixed);
2. outside the block the star has at least 10 quiet transits in at least 5 visits, and at least 3 quiet transits
   before the block or at least 3 after it;
3. of the star's valid transits outside all of its blocks, at least 85% are quiet; and of all its valid transits, at
   least 60% are quiet (so a star that is normally faint and sometimes bright is not read as normally bright and
   sometimes dark);
4. the star has at most 3 blocks. A star with more is a **repeater**: counted, kept, classified by period, and not
   in the rate.

A candidate is **closed** if it has at least 3 quiet transits before and 3 after; otherwise **open** (it starts before
the data, or has not come back when they end, or never comes back). Open events are listed and followed in later
surveys; the rate uses closed events only, and the efficiency is computed with the same rule. A star with s > 0.15
is searched, labelled **variable baseline**, and kept out of the rate.

**Depth** is the median r of the block's down transits (the larger of the two when there are two), so one bad transit
cannot set it. **Dark**: depth ≤ 0.10 (2.5 mag). **Deep**: 0.10 < depth ≤ 0.25. The headline rate is for dark events;
deep events are reported beside them. **Duration** is bounded below by the span of the block's down transits and above
by the bracketing quiet transits.

A star dark at one visit only (at least 2 deep transits within one visit, closed) is tier **S**. It is counted and
listed, it is not a candidate event, and it is not in the rate.

**Absences (tier X only).** A star at G = 17.8 that falls to 6% is at Gaia's detection limit, so some of its dark
transits will be missing, not faint. For a star with a deep transit, and for the sample of section 6: its
**comparison stars** are the searched stars within 7 level-12 HEALPix cells of it (6 arcmin; a star's position is the
centre of the level-12 cell in the top bits of its `source_id`, 51.5 arcsec across), with B between 3 mag brighter and
0.5 mag fainter than the star and brighter than G = 19.5: the 30 nearest on the sky, at least 12. Their valid
transits, grouped where gaps are under 0.02 day, are the **scans**. A scan **expected** the star if at least 90% of
the comparison stars have a transit in it (the star sits in the middle of them, so a scan that cuts the group cannot
count). An expected scan in which the star has no row within 0.005 day is an **absence**. Only absences between the
last quiet transit before a block and the first after it count toward that block, an absence's visit is found by the
1.0-day rule, and they count only for a star whose expected scans outside its blocks are at most 8% absent. A star
with fewer than 12 comparison stars has no absences and can only be tier M.

**A run made only of absences is not searched for.** H-0024 tested that signature on 77.8 million stars and one of 147
judged stars had dimmed (OS-0014 itself); it is an artifact list. The cost is stated now: a star too faint for any of
its dark transits to be detected cannot be found here, and the efficiency map will show where that begins.

## 4. How the known failure modes are met

Applied to every candidate, each with its outcome recorded as pass, fail or **untestable**; untestable is never a pass
or a fail, and nothing is removed silently.

| check | rule | on failure |
|---|---|---|
| K1 common mode | at the block's deep transits the median r of the comparison stars is < 0.8 in at least half | artifact: the scan, not the star |
| K2 bad time | in 0.02-day bins with at least 200 valid transits in the chunk being read (about one file), share = deep transits other than the candidate's / valid transits; fails if at least half of the candidate's deep transits are in bins whose share exceeds max(20 × the chunk's pooled share, 0.5%) | artifact |
| K3 G only | at deep transits with BP and RP measured, median (BP + RP flux)/(their bright level) ≥ 0.7 | artifact of the G window or of a close pair, unless a neighbour within 3.5″ explains the BP/RP light; then flagged |
| K4 transit moved | another source in the same level-11 cell (the star's level-12 cell and its three siblings) is brighter than its own B, at the same scan, by at least half the flux the candidate lost, in at least half of the deep transits | artifact: the transit went to a neighbour |
| K5 neighbour's transit | a DR4 source within 2″ has a bright level within 30% of the candidate's flux at its deep transits, and lacks its own transit in at least half of those scans (if it has its own, flagged only) | artifact: a neighbour's transit was given to the star |
| K6 split or merge | the DR3 neighbourhood table gives the DR4 source more than one DR3 source, or a different one; or the DR4 duplicate flag is set | flagged; artifact if K5 or K7 also fails |
| K7 scan angle | for some deep transit, fewer than 2 of the star's quiet transits lie within 15° (mod 180°) of its scan position angle, taken from DR4 epoch astrometry (or the scanning law if that table lacks it) | artifact: the star was never seen normal at that angle (close pairs, galaxies, spikes) |
| K8 bright neighbour | a source at least 5 mag brighter within 10″, or G < 8 within 30″, G < 6 within 90″, G < 3 within 300″ | flagged; artifact if K7 also fails |
| K9 crowding and kind | sources per level-12 cell; DR4 crowding tables for BP/RP; DR4 galaxy and quasar candidate tables | recorded, no verdict |

K1 to K4 run inside the search from the epoch photometry itself. K5 to K9 need positions and other DR4 tables and run
on candidates. Then every survivor gets `oddsky skeptic`. Eclipsing binaries are not removed inside the search: a
period fold on the five or so non-quiet transits of a short event aligns by chance (it would remove OS-0014), so they
are identified at classification from dense outside photometry and DR4's own tables, and until then they count toward
the list and toward F6.

## 5. Controls

A control **passes** if it is a candidate (section 3) and no check K1 to K8 marks it an artifact.

1. **OS-0014** must pass as a tier M dark candidate. Design control.
2. **Josh's star** must pass (M or X, dark or deep). Semi-blind control. The search is not given either id; both stars
   are simply inside the 1% slice. Failure F1 applies to it only if the scans expected from its comparison stars put
   at least 2 visits, at least 7 days apart, between 1 September 2019 and 20 January 2020; if Gaia did not look, it is
   recorded as untestable by cadence, with the scan list.
3. **Planted events (blind).** In the 1% slice, synthetic events are written into the rows of real stars before the
   search sees them. A searched star is planted if the first 8 hex digits of sha256(salt + source_id) are below
   2³²/50,000. Its event comes from the following digits: midpoint uniform in the DR4 window, duration log-uniform in
   10 to 1,000 days, residual flux log-uniform in 0.001 to 0.20, trapezoid in flux with ingress and egress 10% of the
   duration each, BP and RP scaled by the same factor. A dimmed transit keeps the flux error Gaia gives stars of its
   new brightness in that chunk, gains the matching noise, and is deleted if fainter than G = 20.7. The salt is 64
   random hex characters, kept out of the repository; **its sha256 is
   `305894e8b53e95cc2249bca18410e660cb806a00496da375b4e073ca0913fd6f`**. Neither control is a planted star (checked by
   a script that prints only yes or no). Vetting and the critic work without the salt. It is revealed at gate (b);
   "recovered" for a plant means a candidate not failed by K1 to K4; the recovered fraction is compared with injections
   made with the same loss rule (deleted beyond G = 20.7), so the comparison tests the bookkeeping and the blindness of
   the people and agents downstream, not the loss model. Every planted star is removed before any catalogue is made.
   The whole-sky run gets a new salt.
4. **Named controls**, written here before any is looked up in DR4. `scripts/01_controls.py` builds the list from
   public catalogues and commits it before the slice is searched: (a) every Gaia Science Alert published before 20
   January 2020 whose alert magnitude is at least 1.5 mag fainter than its historic magnitude; (b) from memory:
   Gaia17bpp, TYC 2505-672-1, KH 15D, RW Aur, AA Tau, V409 Tau, ASASSN-V J213939.3-702817.4, ASASSN-V J060000.76-310027.83,
   EPIC 204376071, V1400 Cen, PDS 110, KIC 8462852, VVV-WIT-08, ASASSN-21qj; R CrB stars V854 Cen, RY Sgr, S Aps,
   U Aqr, Z UMi, ES Aql, SV Sge, UW Cen, V CrA, WX CrA; and the cataclysmic variables AM Her, MV Lyr, KR Aur, TT Ari,
   V794 Aql, BZ Cam, DW UMa, LX Ser, VY Scl. A control is **testable** only if a light curve from outside Gaia shows
   it at 25% of normal or less for at least 7 days inside the DR4 window and it is a searched star.
   **Expected:** most of list (b) is not testable (too bright for Gaia, shallower than 1.5 mag, or outside the
   window), and the Gaia alerts are the part with numbers. If fewer than ten are testable, the write-up says the named
   controls test little.
5. **Shuffle control (false alarms).** For every star with at least 2 deep transits, or a deep transit and an absence
   in its block, whole visits (the star's transits and its expected scans, absences included) are permuted among the
   visit dates 20 times, order inside a visit kept (seed from the source id), and the same rule is run. The expected
   numbers of chance tier M and tier X candidates are the sums of the passing fractions. This measures chance
   neighbouring of unrelated faint visits. It does not measure artifacts that are correlated in time or with the
   season's scan angle; K1 to K8 and the outside surveys are for those.

## 6. Completeness

One source in 400 (first 8 hex digits of sha256("H-0028 sample" + source_id) below 2³²/400) is a **sample** source.

**Detection curve.** For every sample source with at least 5 valid transits, searched or not, the share of its
expected scans in which it has a row, binned in 0.25 mag of its bright level: p(G). It is zero fainter than the last
bin with at least 1,000 expected scans in the slice. Measured on the first pass over the slice and frozen in
`work/detection_curve.json` before the first injection. Known bias, stated: a source needs 5 transits to be in it, so
p is too high near the limit. One check on it: the share of Josh's star's expected scans that are absent while it is
dark is compared with p at its dark magnitude over p at its normal magnitude, and reported whatever it is.

**Injection.** Into the real light curve of each searched sample star, inside the cloud task so that the checks see
the real neighbours: several independent draws per star, each one event from residual flux {0.30, 0.20, 0.08, 0.03,
0.003} × duration {10, 20, 50, 100, 200, 400, 800} days, trapezoid as above, midpoint uniform from half a duration
before the first DR4 day to half a duration after the last, so events cut by the edges are included. BP and RP are
scaled by the same factor. A dimmed transit takes the flux error of its new brightness in that chunk and the matching
noise, and survives with probability p(G′)/p(G). The same code decides recovery, tier, depth and whether the event
is closed, and K1 to K4 are run on every recovered injection. Residual 0.30 is the null row.

**Reported as a map, never one number**: recovered fraction before and after K1 to K4, with 68% intervals from a
bootstrap over stars, by residual flux and duration, in cells of bright level (G < 13, 13-15, 15-17, 17-18, 18-19,
19-20, > 20), number of visits (terciles), |b| (< 5°, 5-15°, > 15°) and sources per level-12 cell (terciles); a sky
map at HEALPix level 3 (768 cells) for the reference event (residual 0.03, 100 days); and the matrix of injected
against measured depth class. A cell with under 200 trials is marked empty, and stars in empty cells are dropped from
both sides of the rate with the dropped share reported. The share of sample stars whose real neighbours would trip K5
or K8 at the injected depth is reported as a further loss; K7 cannot be injected and is reported from the candidates.

What injection cannot test: whether Gaia's cross-match keeps a real star that fades, and whether a faded star is
detected like a constant star of that brightness. H-0024 and H-0026 say the first usually holds and the two real
controls test both, twice. That limit goes in every statement of the efficiency.

## 7. Confirmation outside Gaia

For every candidate that passes K1 to K8, and for an equal number of **control stars** (sample stars with no event,
each paired with a candidate by nearest bright level in the same region and given that candidate's dates), through
the same script: ZTF (g, r; 2018 on), ATLAS forced photometry (c, o; mid-2015 on), NEOWISE (2014-2024), SkyMapper
DR4, ASAS-SN (never to refute: H-0025 A1), and Pan-STARRS1 for the level before 2014.

The window is from 2 days before the first deep transit to 2 days after the last. Per survey and band, baseline and
scatter come from points more than 30 days outside the bracketing quiet transits. A point is **faint** if at least
max(0.75 mag, 5 scatter) below baseline, or a 5σ limit at least 0.75 mag below it; **normal** if within
max(0.3 mag, 3 scatter).

- **confirmed**: in one survey, at least 3 window points on at least 2 nights, at least 80% faint.
- **refuted**: at least 5 window points on at least 3 nights, at least 80% normal, in a survey where the Gaia sources
  inside its beam (ZTF 2″, ATLAS 5″, NEOWISE 6″), other than the star, add up to under 30% of the star's bright flux.
- **untested**: anything else. A failed query is `unavailable`, never a negative.

Grades: **A** passes the checks and is confirmed; **B** passes the checks and is untested (Gaia alone); **C** fails a
check but is confirmed (kept, flagged, looked at by hand with the reason written down); **rejected** otherwise.
Events between mid-2017 and January 2020, which DR3 did not cover and ZTF and ATLAS did, are vetted first.

**Critic.** A separate agent, given the data and not the investigator's opinion, tries to kill every grade A and B
candidate before a person sees it. A second critic samples the workers' output to check that they applied this
document. Every kill is logged with its reason in `work/kills.jsonl`, including kills later overturned.

## 8. Classes, the count and the rate

Each grade A or B event is binned from catalogues and the data: eclipsing binary (a period that folds the event; Gaia,
VSX or our own fold of dense photometry), R CrB or DY Per star, cataclysmic variable in a low state, young star (above
the main sequence with infrared excess or in a known association), long-period variable, active galaxy or other
extragalactic source, other catalogued type, and **unexplained**. The strongest wording allowed is "apparently
unreported", with the list of what was searched. For every event the catalogue also says which systems had it and
which missed it: Gaia DR4's variability tables and classifier, Gaia Science Alerts, ZTF alerts and brokers, VSX,
SIMBAD, TNS.

**Headline rate**, fixed now: closed, dark (depth ≤ 0.10) events whose duration lower bound is at least 14 days and
upper bound at most 800 days, on stars that are not variable-baseline, one event per star, binned by the geometric
mean of the two duration bounds. Rate = n / Σ ε(D) (T + D) over searched stars, where ε is the injection efficiency
of the star's cell after K1 to K4, D runs over the injected durations with equal weight per logarithmic step, and
T + D is the span over which midpoints were injected. 90% Poisson intervals (`oddsky.analysis.ratelimit`), and the
90% upper limit where n = 0. Given per class and for the unexplained, three ways: grade A only, which is a lower
bound because ε does not include the chance that an outside survey could have seen the event (the share of injected
events with at least 3 outside epochs on 2 nights in their window is reported beside it); grades A + B, the ceiling;
and deep events (0.10 < depth ≤ 0.25) beside dark ones. If candidates with B fainter than G = 20 are more than half
of the slice list, they are a separate stratum outside the headline. Denominators by kind of star (colour and
absolute magnitude from `gaia_source`) come from the sample.

## 9. Forecasts, so that they can be wrong

- Both controls pass on the first run of the 1% slice: probability 0.45. OS-0014 alone: 0.85. Josh's star alone: 0.5
  (the risks: Gaia had too few scans in those 135 days; its dark transits are absences; a neighbour in the plane trips
  a check by coincidence; the reviewer of section 12 put it lower).
- Whole-sky candidates before K5 to K8 and vetting: 3,000 to 100,000 (80% interval), most of them eclipsing binaries
  caught at two neighbouring visits, long-period variables that pass the quiet rules, young stars and crowding
  artifacts.
- Grade A unexplained events on main-sequence stars, whole sky: 5 to 200 (80% interval).
- The efficiency for the reference event at G < 17 and |b| > 15° is between 0.5 and 0.9; below 0.2 for 20-day events.

## 10. What counts as failure

- F1. A control does not pass in the 1% slice (for Josh's star, subject to the cadence condition of section 5). The
  whole-sky run is not launched; the miss is written up first, then any change is an amendment that says it was made
  after a miss.
- F2. The planted events are recovered less often than the matching injections predict (binomial p < 0.01).
- F3. The shuffle control expects at least 20% as many tier M candidates as the search returns; the same for tier X.
- F4. Control stars are confirmed outside Gaia at 20% or more of the candidates' rate.
- F5. Fewer than half of the testable named controls in cells with efficiency 0.8 or more are recovered.
- F6. More than 20,000 candidates survive K1 to K8 over the whole sky. The cuts as written are then not a usable
  search; tightening them is an amendment and is reported as that failure.
- F7. The null row (residual 0.30) is recovered as an event in more than 2% of trials in any magnitude cell.
- A null is a result: if no unexplained event survives, the rate is an upper limit and is published as prominently.

## 11. Gates, cost and conduct

The search runs on Google Cloud (`oddsky-sky-br3c3`), one task per region, files streamed, checked and deleted. The
1% slice is `work/slice_regions.txt`: the two regions that hold the controls and 19 regions in the order of
sha256("H-0028 slice|" + region), 355 files, 75.3 GB. Nothing beyond the slice is launched until Alan has seen the
measured cost and the whole-sky estimate. Requests to ESA's bucket are paced and resumable, and back off on HTTP 429.

Stop and report: (a) this document merged; (b) both controls recovered on the slice, planted events unsealed, cost
estimate; (c) the whole-sky list after the critic; (d) the rate and the paper draft.

Nothing goes outward (posts, emails, submissions, contact with Josh or with any astronomer) without Alan's approval of
the exact text. In outward text this document is called a prediction. Josh is credited by name wherever his star
appears. Every number in the write-up links to the query and code that made it, and a result that goes against us is
given the same place as one that goes for us.

## 12. Review before the merge

A first draft of sections 2 to 10 was given to a separate agent acting as a hostile referee, with no data. It raised
15 points; no light curve had been read when they were answered. Changed because of it:

- K2 was unusable as drafted (it compared with a median that is zero); it now has a pooled share, a floor and a
  minimum bin, and leaves the candidate's own transit out.
- The bright level could sit on an outburst state; B was redefined and the 60% rule added.
- "Quiet" used the error relative to the faint flux, so a well-measured dark transit of a faint star was quiet; it now
  uses the error relative to the bright level. (Found by our own synthetic test at the same time.)
- Tier X needs 2 down transits, counts only absences inside the block's bracket, and allows 8% ordinary loss, not 15%.
- Comparison stars are the nearest on the sky, not the nearest in magnitude within a large cell, and a scan needs 90%
  of them: with a 0.7° field of view a quarter-degree cell is cut by half the scans that touch it.
- The shuffle permutes visits, not single transits (the two fields of view see one eclipse as a pair), and covers
  tier X.
- Depth is the median of the down transits, not the second faintest (which drifts low as a block grows).
- Injection scales BP and RP, runs K1 to K4, uses one grid point per draw with bootstrap intervals, and the map is
  given before and after the checks. The detection curve uses all sources, not only searched ones.
- The rate's exposure is T + D, the headline bin is fixed, grade A alone is called a lower bound, one event per star.
- Controls pass only if no check fails; "untestable" is its own outcome; K5 needs the neighbour to lack its own
  transit; K7 no longer needs a catalogued neighbour; K8 reaches further for very bright stars.
- A lone quiet transit does not split a block; F7 and the faint-star tripwire were added; forecasts were lowered.

Not adopted, with the reason: a period fold inside the search to remove eclipsing binaries (section 4: it removes
real few-transit events by chance alignment); requiring comparison stars on each side of the star (the star is the
centre of its nearest neighbours by construction); recording the predicted scans of both controls from the scanning
law before the merge (the condition in section 5 uses the comparison stars' scans instead, which need no second
tool). The reviewer's estimate that Josh's star may be untestable by cadence stands as a risk in section 9.

## Amendments

**A1, 2026-12-03, about 18:15 UTC, after the merge (commit `919edf3`, merged as `be2c3c5`) and before the slice was
searched.** What had been seen: one file (`region=2220`, file 1) run on a laptop as a test of the code: 48,073
searched stars, 84 blocks, no candidate; the flux ratios of three of its stars with tier M blocks that failed the
quiet rules were printed (all three flip between two levels, the pattern of a pair resolved at some scan angles); the
detection share by magnitude of its 138 sample sources. And the first three minutes of a cloud run that was then
cancelled: row counts per file and a warning. Neither control's region had produced any output.

- *A code fix, no rule changed.* A row whose G flux was not measured has no `g_obs_time` either, so the code could
  not see that the row existed and would have counted it as an absence, against section 2. Such rows are now timed by
  `bp_obs_time`, else `rp_obs_time`. The shuffle control ignores rows with no time.
- *Order of the two passes over the slice.* The first pass plants the blind events and makes the injections that use
  the plants' loss rule (for F2). The detection curve is measured from it. A second pass, with no planted events,
  makes the injections of section 6 with that curve; its candidate list is the clean one.
- *The zero point.* Region 2220's `g_mag` and `g_flux` give 25.624, not DR3's 25.687. Magnitudes use each region's own.
- *Named controls.* `work/controls_gsa.csv`: 82 Gaia Science Alerts published before 20 January 2020 with a historic
  magnitude and an alert at least 1.5 mag fainter (of 10,973 published by then, 3,610 with a historic magnitude).
  `work/controls_memory.csv`: the 33 names of section 5.4(b).

**A2, 2026-12-03, about 19:10 UTC, after both passes over the slice. A record of results, and no rule changed.**
Amendment A1 was pushed to GitHub (commit `b4b2b70`) before the first pass that produced output was submitted, and
reached `main` with this one. What the slice showed against sections 9 and 10 (`README.md` has the numbers):

- F1 did not happen: both controls pass. F2 did not happen. F7 did not happen.
- **F3 happened.** The shuffle control expects 495 chance tier M candidates and the search returned 523. As written,
  tier M on the slice is mostly stars with several unrelated faint visits, two of which happen to be neighbours. The
  cuts of section 3 are therefore not yet a usable search, and the whole-sky run is not launched on them.
- Two changes are **proposed and not adopted**; adopting either is an amendment made after a failure and will say so:
  (1) a candidate must come from a star none of whose shuffles gives a candidate (22 of the 236 blocks that pass
  K1 to K4 on the slice, both controls among them; it has to be applied to the injections too, and with more than 20
  shuffles); (2) K4 should ask that the neighbour's gain be significant against the neighbour's own scatter: as
  written it fails 281 of 524 candidates and removed 4,509 of 19,059 recovered injections, nearly all in crowded
  cells where some brighter neighbour is always up by more than a faint star has lost.
- The forecast of section 9 that both controls would pass on the first run (0.45) came true. The forecast of 3,000 to
  100,000 whole-sky candidates before K5 to K8 is consistent with the slice (524 in 1.06% of the bytes: about 49,000).

**A3, 2026-12-03, about 20:30 UTC. Changes made after failure F3, with Alan's go-ahead on the four decisions put to
him at gate (b). Everything in A2 and in the README's slice results was known when these were written, and so were
the transits of both controls. From here on both controls are design controls: they show the code runs.** The new
rules were also tried on one file (`region=2220`, file 1, which holds neither control) before this was written, and
one of them was changed because of what that file showed (the second item under 2). On `main` before the slice is
run again.

1. **Two grades of candidate: significant in Gaia alone, or weak.** For each event, the star's visits are permuted 100
   times (section 5.5) and the share that give a candidate, of any tier, with at least as many event visits as the
   real one is its `shuffle_p`. An event's visits (`n_event_visits`) are those holding one of its transits that is
   not quiet, or one of its absences, so an ingress or egress visit counts. An event with `shuffle_p` of 0.02 or less
   is **significant in Gaia alone**. Any other candidate is **weak**: Gaia cannot tell it from two unrelated faint
   visits that fell side by side, and it enters the catalogue only if a survey outside Gaia confirms it, as tier H
   does. The same test is run on every recovered injection, and the efficiency is given for both grades.
   *Why not simply require zero.* Checked on the slice's second pass before this was merged: among stars with exactly
   two deep visits, 120 are candidates and 117.8 are expected by chance; with three, 157 and 171.0. Two given visits
   land side by side in about 2 of every N shuffles of a star with N visits, so no two-visit event can ever have a
   small `shuffle_p`, real or not. A first draft of this item required zero of 100 and would have excluded both
   controls by arithmetic; it was replaced before any run. OS-0014 has three event visits (its ingress and two deep
   ones) and Josh's star four; whether they come out significant is reported, not assumed.
   *F3 restated.* For every star with at least 2 deep transits, and for the sample stars with at least 6 absences
   (scaled by 400), the visits are permuted once more and that null star is judged exactly as a real one, shuffle
   test included. The sum of what survives as significant is the number of chance events expected among the
   significant candidates. F3: that number is 20% or more of the significant candidates passing all in-search
   checks, per tier. For weak candidates no purity is claimed from Gaia.
2. **Tier H, the faint-star channel.** The slice showed that a dark event on a star fainter than G of about 17 leaves
   no measured transit, so the search as registered covers under a fifth of the stars. Added: between two consecutive
   quiet transits of a searched star with bright level G ≤ 19.5, at least 6 absences (section 3) in at least 3 visits
   spanning at least 14 days. Any measured transit in between is not quiet by construction (a partial ingress is
   allowed; in the first version tried, which asked for no measured transit at all in the gap, injected events with an
   ingress transit were all lost). The event must be closed (3 quiet transits each side), the star must meet rules 2
   to 4 of section 3 counting holes as blocks, and its expected scans outside its holes must be at most 8% absent.
   Its depth is an upper limit: the flux at G = 20.6, where the detection curve is one half, over the bright level;
   "dark" if that limit is 0.10 or less (G ≤ 18.1). A stretch already listed as tier M or X is not listed again.
   Checks: K4h, a neighbour in the level-11 cell is up by at least half the star's bright flux, and by 5 of its own
   scatters, at half or more of the absent scans; **K10 split**, some source in that cell, searched or not, has a row
   in at least half of the absent scans and in under 20% of the star's quiet scans (the star's transits went to
   another identifier). K1 is met by construction; K2 and K3 are untestable.
   **A tier H event enters the catalogue only if a survey outside Gaia confirms it** (section 7). Without that it is
   listed as unconfirmed and is in no rate. H-0024's warning stands: lists of missing transits are mostly artifacts.
   For speed the full test is run on stars with a deep transit, on the sample, and on stars with at least 5
   consecutive scans of their level-9 cell (scans that saw half of the cell's stars) without a valid transit.
3. **K4 needs a significant gain.** The neighbour must be up by at least half the lost flux and by at least 5 of its
   own scatters. As written it removed 24% of recovered injections, in crowded cells, because a much brighter
   neighbour's ordinary noise exceeds what a faint star can lose.
4. **Depth is the floor of the event:** the median of the fainter half of the block's down transits (the second
   faintest when there are 2 or 3). The median of all of them is kept as `depth_median`. By the old rule a star that
   takes weeks to go down and come back is "deep" although it spends weeks at 6% (Josh's star: 13% by the median,
   about 7% by the floor). Decided knowing which way it moves that star.
5. **Planted events in the whole-sky run** use a new salt, whose sha256 is
   `35f6d2ca2681d48bf74ef9f7bc77f7650d383be88dd5aa15ed5218322574fe05`, and lose their dimmed transits by the
   detection curve, exactly as the injections do, so that F2 compares like with like.
6. **Order of work.** The slice is run a third time with these rules. If both controls pass and the restated F3 does
   not happen, the whole sky is run once (search, planted events, injections), within the cost in `COST.md`.

**A4, 2026-12-03, about 21:45 UTC, after the third pass over the slice (amended rules of A3), before the whole-sky
run.** What that pass showed (`work/slice_c_summary.json`, `work/slice_c_efficiency_summary.json`):

- Both controls pass and come out significant by A3's rule, with `shuffle_p` 0: OS-0014 (3 event visits, dark, closed)
  and Josh's star (4 event visits, depth 0.069 by the floor, dark, open). They are design controls now (A3).
- Tier H works on injections: the reference event (3% for 100 days) is still rarely caught, but for events of 200
  days and more the efficiency at G 17-19 rose from under 0.3 to 0.2-0.7.
- **F3 as restated in A3 happened again.** Null stars gave 49 significant tier M events against 55 real ones. A
  2% threshold over the 12,000 stars per slice that have two or more deep transits lets through about as many chance
  arrangements as there are candidates. For tier H the null (800 ± 560, from two sample stars scaled by 400) is too
  coarse to say anything except that it is not small.
- **F7 happened by the letter:** the null row (30% of the light remaining) is recovered in 1.1% of trials, 3.0% in the
  G 19-20 cell, all of it tier H: a star at G 19.5 that loses 70% of its light drops below Gaia's limit and leaves a
  hole. That is a real detection of a dimming whose depth Gaia cannot measure, and it is why a tier H event's depth is
  only a limit and why it is "dark" only for stars of G ≤ 18.1 (A3).

Changed, knowing all of that and knowing what it does to both controls:

1. **Significant in Gaia alone** now means all of: a candidate that fails no in-search check; **isolated** (the star
   has no deep transit outside the event); **at least 4 event visits**; and `shuffle_p` ≤ 0.02. The reason for 4 is
   arithmetic: m given visits of a star with N visits land side by side in about m!/N^(m−1) of its shuffles: 7% for
   2 visits, 0.7% for 3, 0.01% for 4 at N = 30. With about a million stars over the whole sky that have two or more
   deep transits, only the last is small enough. On the slice 35 events meet it (22 M, 13 H); of recovered injections,
   67% do. **OS-0014 does not** (3 event visits): in Gaia's data alone it is a weak candidate, and what makes it an
   event is ATLAS, SkyMapper and NEOWISE. Josh's star does (4).
2. **Everything else that passes the checks is weak** and enters the catalogue only with confirmation outside Gaia.
3. **F3, final form.** Every null candidate is now stored as a row (`nulls/`), from every star with two or more deep
   transits and from the sample stars with six or more absences (weight 400). The number of null events that meet
   rule 1 is the number of chance events expected among the significant ones; it is reported per tier and per depth
   class from the whole-sky run itself. F3: it is 20% or more of the significant events of that tier. A tier that
   fails is not thrown away and is not called significant: its events are treated as weak.
4. The whole-sky run goes ahead on these rules (decision of Alan, 3 December, on the estimate in `COST.md`; the
   amended task costs about twice the first estimate's compute, still under the cap).

**A5, 2026-12-03, 19:50 UTC. A correction of clock times, nothing else.** The times written in A2, A3 and A4 ("about
19:10", "about 20:30", "about 21:45 UTC") were guesses and are wrong. The commit times are the record: the document
`919edf3` merged 18:08 UTC; A1 committed 18:13 (`b4b2b70`); A2 with the slice results 18:45 (`4080d00`), merged 18:50;
A3 18:59 and 19:01 (`4d0421c`, `fbdd8bc`), merged 19:07; A4 19:34 (`205da8a`), merged 19:43; the whole-sky job was
submitted at 19:44. One sequence in A1 also needs stating exactly: the cloud job whose output was used for the first
slice pass was submitted at 18:12:56, and A1 was committed and pushed about half a minute later, before that job
had started a task. A2's sentence that A1 was pushed "before the first pass that produced output was submitted" is
therefore wrong by that half minute; it was pushed before the pass produced anything.

**A6, 2026-12-03, 21:40 UTC (the commit time; first written as 21:50), with the whole-sky run 21% done (383 regions, the largest and densest first). Decided
from the null table of those regions, before any event of the run had been checked against a catalogue or an
outside survey.** Counts are of events A4 calls significant, with the null expectation beside them
(`scripts/09_select.py`):

| tier | depth class | real | expected by chance | |
|---|---|---|---|---|
| M and X | dark (floor ≤ 10%) | 264 | 16 | 6%: F3 does not happen |
| M and X | deep (10 to 25%) | 578 | 443 | 77%: F3 happens |
| M and X | shallower | 97 | 30 | 31%: F3 happens |
| H | any | 587 | about 3,600 (9 null rows, each weighing 400) | F3 happens |

So, as A4 said a failing tier would be: **only dark tier M and X events are significant in Gaia alone (grade G).**
Deep and shallower events, and every tier H event, are weak (grade W) and need confirmation outside Gaia. The deep
class fails for a reason that can be named: its null events are stars that hover near a quarter of their bright level
for many visits, where a few transits crossing the 25% line by noise or slow variation make an "event". A star does
not get to 10% that way. The final table for the whole sky replaces this one and is reported whichever way it goes;
if the dark class fails F3 on the whole sky, it is weak too and nothing is significant in Gaia alone.
The headline rate (section 8) already asks for dark, closed events; it now also asks for grade G or outside
confirmation.

**A7, 2026-12-04, 01:55 UTC (the commit time), whole-sky run 79% done, the planted-event key still
sealed. A suspicion written down before it is checked, and the order of the remaining work.**

The first vetting batch (the 383 regions finished first; `scripts/09_select.py`, `07_gaia_context.py`, `08_ztf.py`,
`08b_atlas.py`) gave 260 grade G events. Of the 89 that ZTF or ATLAS could decide, **11 are confirmed and 78 are
refuted**: the star is at its normal brightness in hundreds of ZTF and ATLAS images while Gaia has it at a few per
cent. I spent about an hour treating the 78 as an unknown fault of Gaia DR4 (asking Gaia's crowding table, its
all-source tables and ESA's DataLink) before seeing what they have in common: a dark level constant to a per cent,
exactly grey (BP + RP down by the same factor as G), a two-transit ingress or egress at an intermediate level, a star
that Gaia's own catalogue calls NON_VARIABLE (52 of 78; all 11 confirmed ones are VARIABLE) with a mean magnitude that
never moved, and fewer rows than the catalogue's mean used. That is what the planted events of this run look like.

**Prediction, sealed by this commit: at least 80% of the 78 refuted events are planted stars, and none of the 11
confirmed ones is.** If it holds, the outside surveys rejected the plants without being told, which is the test the
plants were for, and there is no Gaia fault to report. If it fails, the refuted events are a real problem in DR4's
epoch photometry and are written up as that.

Order of work from here, so that the vetting stays blind where it is cheap to keep it blind: (1) the whole-sky list
is written; (2) ZTF is asked about every grade G event and every dark weak event, still without the key; (3) the key
is opened, the planted stars are scored against the injections (F2) and removed; (4) ATLAS, which answers one star in
about two minutes, is asked only about what is left. The ATLAS verdicts already collected (58, blind) are kept.

**A8, 2026-12-04, 06:55 UTC, immediately before the planted-event key of the whole-sky run is opened.** The run
finished at 03:46 UTC: all 33,470 files, 121,844,977,911 transits of 2,751,275,248 sources, 1,646,115,190 searched
stars. Blind list (`scripts/09_select.py`): 1,121 grade G events and 4,693 dark weak events; null table as in A6,
final: dark tier M and X 1,121 real against 90 expected by chance (8%, F3 does not happen); deep 2,395 against 1,818;
tier H dark 602 against about 2,800. ZTF was asked about every one that has a `gaia_source` row (5,683), blind, and
ATLAS about 58 grade G events, blind. Verdicts before the key (`scripts/11_outside.py`): **37 confirmed, 547 refuted,
5,099 untested**. sha256 of the concatenated verdict files (`b*_ztf.csv`, `b1_G_atlas.csv`, in shell glob order):
`3725e15a9b96dfbf49907fc13ac1c706a92cf7506368730e8842bd8f4ffe9d2c`. Twelve grade G events have no `gaia_source`
row (the source is only in Gaia's all-source tables) and were not vetted; they are listed as such.

**A9, 2026-12-04, after the key was opened (06:55 UTC), after an independent audit and after the critic. A record of
what happened, of what A6 and A8 got wrong, and of every rule changed with results in hand.** The audit
(`work/audit_report.md`, 21 findings) and the critic's log (`work/kills.jsonl`, 25 events) were written by separate
agents; neither was shown the other's work or the investigator's opinion of any event.

*The planted events.* The salt matches the hash in A3. 33,118 stars were planted. Recovered as candidates that pass
K1 to K4: 3,614, against 3,694.7 expected from injections in the same cells (ratio 0.978, p = 0.026): **F2 does not
happen**, and it is close to the line. As "significant": 3,006 against 3,022.8. As grade G: 939 against 1,120.8; that
comparison sets plants at continuous depths against injections on a four-point depth grid and is not a fair one
(in windows of 25% around the grid depths the auditor finds 1.01 ± 0.06).

*The blind vetting.* By the registered verdicts ZTF and ATLAS confirmed **none** of the planted events they judged
(ZTF: 236 refuted, 105 with too little data; ATLAS: 34 refuted, 13 with too little data). The prediction sealed in A7
held: 73 of the 78 refuted events were plants, none of the 11 confirmed ones was. There is no Gaia fault to report.
The ATLAS bracket test, which A8's count of 37 included, did pass one planted star (a run of 5 faint points);
A8's "37 confirmed" was 36 real events and that plant.

*A6 and A8 were wrong about F3.* Their tables (264 against 16; 1,121 against 90) counted the planted events as real:
939 of the 1,121 were plants. Without them the rule as coded gives 182 dark tier M and X events against 88 expected
by chance. **F3 happened for the rule as coded.**

*A fault in the code, found by the audit.* Section 3 says absences count only for a star whose expected scans outside
its blocks are at most 8% absent. The code counted the absences inside an event's bracket toward its event visits
for any star. The stored columns cannot separate the two kinds of visit, so the correction is the strict one: an
event on a star that fails the 8% rule is significant only if it has no absence at all. Applied to the real events
and to the null events alike (`scripts/09_select.py`), whole sky, plants removed:

| tier M and X | real | expected by chance | |
|---|---|---|---|
| dark (floor ≤ 10%) | 98 | 7 | 7%: F3 does not happen |
| deep (10 to 25%) | 320 | 34 | 11%: F3 does not happen |
| shallower | 113 | 4 | 4%: F3 does not happen |

So with the rule as written in section 3, grade G stands: 98 dark events are significant in Gaia alone. This was
decided after the key was opened and after seeing which events the outside surveys confirmed, and it moves the
result in our favour; what speaks for it is that it restores the registered text, that it was found by someone
else, and the outside test: of the corrected grade G events ZTF and ATLAS could judge, 17 are confirmed and 4
refuted; of those the correction removed, 1 and 3. For the efficiency the same correction uses each sample star's
share of absent scans before injection, because the trial rows do not store the event's own.

*Tier H found nothing.* Its null expectation is many times its count in every depth class, ZTF refuted 85 of its
dark events and confirmed one, and the critic killed that one (the star is missed by ZTF on 63% of ordinary nights).
The channel added in A3 for faint stars does not work as built. H-0024's warning held.

*Failures of section 10, whole sky.* F1: no. F2: no. F3: as above. F4 was not run as written (control stars through
the same script); the planted events take its place: none confirmed. F5: of the 14 Gaia alerts that faded by 2.5 mag
or more, 11 have a deep transit in the star's light curve, 9 are candidates, 8 are dark candidates and 3 are in the
catalogue (`work/named_controls.json`); "testable" as section 5.4 defines it was not evaluated, and the 33 names
from memory were not resolved. **F6 happened:** 37,232 candidates pass K1 to K4 over the whole sky (K5 to K8 were run
only on dark ones); the cuts of section 3 alone are not a usable search, which is why an event needs significance
or an outside survey. **F7 happened:** the null row is recovered in 1.0% of trials and in 2.8% at G 19 to 20, all of
it tier H. K7 (scan angle) was never evaluated: it needs epoch astrometry, and ESA's DataLink answered HTTP 500 on
the day. Grades therefore read "A (K7 not evaluated)". `oddsky skeptic` runs on events that become cases.

*Rules changed with results in hand.*
- ZTF's public light curves (SNAD mirror) carry no upper limits, so a night on which the star's neighbours were
  measured and the star was not stands in for "a limit 0.75 mag below baseline". The critic showed that this
  confirmed stars ZTF often misses anyway. Now such a night counts only for a star detected on at least 80% of at
  least 30 such nights away from the event. Seven events lost their confirmation, the critic's three kills among
  them; three keep a confirmation by non-detections only and are marked so.
- The ATLAS bracket test confirms only with a run of at least 10 faint points (longest among planted stars: 5;
  shortest among the real events it confirms: 15).
- ATLAS was asked, after the key, about the grade G events ZTF could not judge, and about weak events of the kind
  OS-0014 is: tier M or X, isolated, at least 3 event visits, steady baseline, G ≤ 17, after mid-2015, declination
  above −50°. Weak events outside that rule and outside ZTF's reach are not vetted.
- The class rules of `scripts/13_catalogue.py` (order of precedence, the parallax guard on Gaia's quasar and galaxy
  candidates, a dwarf cannot be an R CrB star or a long-period variable) were written with the confirmed list in
  hand, and three classes were then changed by the critic.
- The rate (`scripts/14_rate.py`) is not the estimator of section 8. It is given two ways, both stated there: from
  events ZTF judged, with ZTF's chance of judging measured on the planted events; and from grade G events, scaled
  by the share the outside surveys confirm among those they could judge.

*Corrections of fact.* A8's "twelve grade G events have no `gaia_source` row" should read 16, and 115 dark weak
events have none either. A6's 264 and A7's 260 differ by four such events. Amendments A7 and A8 were pushed to the
branch on GitHub at their commit times and reached `main` only with this one; the sealed directories are ordinary
paths, so the blindness rests on the order of the commits and on the verdict files hashed in A8.

**A10, 2026-12-04, after ATLAS answered about the grade G events and after the critic's second round (32 events;
`work/kills.jsonl` now holds 57). Rules changed with results in hand, each with the evidence that prompted it.**

- *Close pairs.* A grade G event on a star with a neighbour of at least half its flux within 5 arcsec is not accepted
  on Gaia's evidence. Of the 18 such events none was confirmed outside, and ATLAS saw the blended light steady in all
  five it measured. They are counted, and left out of the list of events significant in Gaia alone.
- *Open at the start.* An event with fewer than 3 quiet transits before it is not a dark event here. The critic found
  a nova (V435 CMa) and an FU Ori outburst (Gaia17bpi) in the catalogue: stars that brightened for good, whose earlier
  faint state the search read as an event that began before the data. Seven confirmed events left the catalogue by
  this rule; some of them may be real dimmings that began before July 2014, and they are listed in
  `work/catalogue_summary.json`.
- *ATLAS has a quality floor.* A star whose ATLAS fits are bad throughout (median chi/N above 100) has no ATLAS
  verdict, and a flux more than 5 errors below zero is not a faint point. Two confirmations had rested on such data.
- *Absolute magnitudes* use the star's bright level, not Gaia's mean magnitude, which a long dark phase drags faint
  (by up to 1.6 mag).
- *Kills.* Six of the 32 events were killed (the nova, the FU Ori star, two catalogued Miras at the bottom of their
  cycles, one event made of two bad transits beside a bright neighbour, one void ATLAS confirmation) and three
  reclassified. Miras are treated unevenly between the two rounds: the first critic let periodic Mira minima stand as
  real dimmings of a known kind, the second killed them as not being events. The log says which.
- *What the critics found and this hunt did not fix:* a noisy star's transit at 13% of normal can count as quiet
  (section 2), which closes or cuts short some events; the recorded durations are spans of Gaia's faint transits and
  understate long low states; several catalogue stars repeat and are listed as one event.

**A11, 2026-12-04, last entry of this run.** ATLAS answered for 57 of the 78 weak events of the OS-0014 kind (A9)
before its queue outlasted the job: 21 refuted, 20 with unusable data (median chi/N above 100), 5 too faint for
ATLAS, 10 with too few points in the window, and one seen by the bracket test with a run of 21 faint points: OS-0014
itself, which thereby enters the catalogue through this hunt's own rules. Its class there is taken from its case
file, not from Gaia's classifier (ECL), and the critics did not review it in this hunt. 21 events were not answered.

**A12, 2026-12-04, 23:26 UTC (the commit time), before any of the work below has produced a result. How the three items left
open in A9 to A11 are closed.**

1. *K7, scan angle.* ESA's DataLink, which serves epoch astrometry, still fails (no reply at all tonight). The scan
   position angle of a transit is taken instead from Gaia DR4's commanded scanning law (bulk files,
   `Auxiliary/CommandedScanLaw`, 0.98 GB): the transit's time and field of view are in its transit_id, and the law gives
   each field of view's scan angle every few seconds (`scripts/18_scanlaw.py`). The rule is section 4's, unchanged:
   fail if, for some deep transit, fewer than 2 of the star's quiet transits lie within 15 degrees (mod 180) of its
   scan angle. It is run on every event of the catalogue and of the Gaia-only list, and, as its control, on the 18
   close pairs (none confirmed outside) and the 6 grade G events the outside surveys refuted. Expected: K7 fails more
   often on those than on confirmed events; if it does not, it is reported as a check that separates nothing. A
   confirmed event that fails K7 is flagged, not removed: a second survey saw it.
2. *ATLAS for the 21 unanswered events of the OS-0014 kind* is asked again with the same rules (A9 to A11).
3. *The 33 named controls of section 5.4(b)* are resolved and scored by `scripts/19_memory_controls.py`, whose
   docstring fixes, before it is run, what "testable" means for an outside light curve (AAVSO V and visual, ZTF g and
   r: a run of nights each 1.5 mag below the series' bright level spanning at least 7 days inside the DR4 window) and
   what "recovered" means (a candidate of tier M or X passing the in-search checks whose bracket overlaps that run).
   F5 is then evaluated as written in section 10.

**A13, 2026-12-05. Results of A12, recorded as they came out.**

- *K7.* Fails on 4 of 6 grade G events the outside surveys refuted, 6 of 18 close pairs, 4 of 25 Gaia-only events
  and 3 of 36 confirmed events (`work/k7.csv`). The three confirmed events that fail (an R CrB star and two
  cataclysmic variables, all with long low states that span a whole season of scan geometry) are graded C; the four
  Gaia-only events that fail are removed from that list, which now has 21. The scan angle comes from the scanning law,
  not from epoch astrometry; it was checked on OS-0014, whose transits of the same visit in the two fields of view
  get the same angle.
- *ATLAS, last 21 events of the OS-0014 kind.* 9 refuted, 5 unusable, 1 too faint, 5 with too few points, 1
  confirmed: Gaia DR4 4474002634076551680, V380 Oph, a catalogued VY Scl-type nova-like at 1.5% of its light from
  ATLAS's first images (MJD 57230) to MJD 57319. It enters the catalogue (36 events) as a cataclysmic variable. No
  critic reviewed it.
- *Named controls.* All 33 resolved (through VSX: SIMBAD at CDS failed), found in DR4 and searched. 19 testable,
  7 recovered; 4 of 8 in cells of efficiency 0.8 or more. F5: exactly half, so it does not happen by the letter of
  section 10; it is close to the line, and the misses are listed with their causes in the README.
- *Rate,* recomputed with the smaller Gaia-only list: 6.3 × 10⁻⁸ per star per year for stars brighter than G = 17
  (90% interval 3.7 to 10 × 10⁻⁸).
