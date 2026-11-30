# H-0024 preregistration: the transits that are not there, over the whole sky

Written 2026-11-29, before any all-sky table was built. What had been looked at by then: OS-0014 (the star this is modelled
on: `cases/OS-0014`, claims C30-C36), one sky partition read to check that the columns exist (1.17 million rows; I printed
the mean of three columns for its 2,944 stars brighter than G = 14 and nothing else), and hunt H-0021's exploratory section,
where a cruder form of this search (DR3 minus DR2 counts, neighbours not matched in magnitude) gave 2,306 candidates per
million stars at |b| > 20 degrees and no real event among 28 vetted.

## Question

How often does a star become so faint that Gaia stops recognising it?

Gaia DR3 says, for every source, how many transits were newly matched to it in the DR3 processing cycle
(`new_matched_transits`: in practice the transits of 23 May 2016 to 28 May 2017) and how many were taken away
(`matched_transits_removed`). Stars a few arcminutes apart are scanned together, so they gain the same number, give or
take the transits that fall off a detector's edge. OS-0014, which was more than 99% occulted for three months of that year,
gained 3 where its neighbours gained 6 to 12, and a referee found no other star among 60,902 that fell as short with
nothing removed. If that is how a vanished star looks in the catalogue, the catalogue is a record of every star that
vanished that year, over the whole sky, and nobody has read it that way.

The hazard is in the other direction: Gaia keeps most stars that fade (Miras lose five magnitudes and keep their
transits), so the signature may mark only the stars the pipeline's merging step failed on. Then it is a census of an
unknown fraction, and it must say so. The design below measures that fraction instead of assuming it.

## Data

Every Gaia DR3 source with G < 16.5, from the public Parquet copy of `gaia_source` (LSDB HATS, 2,016 partitions,
1,811,709,771 rows), read on Google Cloud (`infra/gcp/gaia_slim.py`). Twenty-four columns; no row is dropped for any reason
but magnitude. The ESA archive is closed until DR4; nothing here needs it.

## Statistic (fixed in `scripts/02_deficit.py`)

For each star with 9 <= G < 16:

- **Neighbours**: the 40 nearest stars in the same partition within 0.5 degree, with |G - G_star| < 1.0, G < 16.5,
  `matched_transits_removed` = 0 and `duplicated_source` false. Fewer than 20 such stars: no statistic (counted).
- `expected` = median of their `new_matched_transits`; `spread` = 1.4826 x their median absolute deviation, floored at 1.
- `ratio` = `new_matched_transits` / `expected`; `short` = `expected` - `new_matched_transits`.
- **Candidate**: `expected` >= 6, `ratio` <= 0.5, `short` >= 4, `short` >= 4 x `spread`, and the star's own
  `matched_transits_removed` = 0 (transits moved to another source are a different story).
- Recorded for each candidate and not used to select: whether `duplicated_source` is true; RUWE; `ipd_frac_multi_peak`;
  `phot_variable_flag`; proper motion; whether a brighter star lies within 10 arcsec.

## Tests

- **T1, the control is found blind.** OS-0014 (Gaia DR3 6733428488637673984) is a candidate. If it is not, the statistic
  does not see the one event it was built on, and nothing further is claimed.
- **T2, the false-alarm rate is bearable.** At most 30 candidates per million stars with |b| > 20 degrees and 11 <= G < 15.
  (The referee's control implies fewer than 16 per million at 0 of 60,902; the cruder statistic gave 2,306.) Above 300 per
  million the list is not vetted star by star and the hunt reports a false-alarm rate and stops.
- **T3, what fraction of deep faders does it see?** Stars known to be more than 2.5 mag below their own maximum for part of
  that year, from a source that does not use Gaia's matching: ASAS-SN and AAVSO light curves of the R Coronae Borealis
  stars of Tisserand et al. (2020) with G < 15 at maximum (`hunts/H-0004` holds the list and the photometry code), and DR3
  long-period variables with a G range above 3 mag (`vari_summary`; these kept their transits, which is the point).
  Reported: the fraction of each that are candidates. No bar: this is the efficiency, whatever it is. If it is below 5% for
  both, the census is called a search for pipeline failures, not for events.
- **T4, the sky agrees.** Every candidate with 10.5 <= G < 15 at |b| > 10 degrees (and the brightest 500 otherwise) is
  looked up in ASAS-SN V. "Confirmed": at least three nights between MJD 57531 and 57901 more than 1.0 mag fainter than
  the star's own median outside that year, or at least five non-detections there against none expected from the rest of
  its record. An equal number of magnitude-matched non-candidates from the same partitions go through the same code.
  Reported: confirmed candidates, confirmed controls. The claim "this finds stars that dimmed" needs the candidates'
  confirmed fraction to exceed the controls' at one-sided p < 0.001 (Fisher).
- **T5, new.** Each confirmed star goes through the Librarian and VSX. A confirmed star with no variability record is
  reported as a candidate event, with its light curve, and nothing more: no star is named anything on this evidence.

## What will be reported whatever happens

The number of stars searched; the number of candidates by magnitude and latitude; how many ASAS-SN could judge; T1 to T5;
the list. If T1 passes and T3 gives an efficiency, the rate of year-long-window events per star with its interval,
stated as a lower limit if the efficiency rests on few stars. If T2 fails, the false-alarm rate and its causes.

## What is not claimed

That a star with the signature dimmed (H-0021: 28 of 28 did not). That a confirmed star was occulted by anything in
particular. That the rate applies outside the magnitude range and the year searched.

## Gaia DR4

DR4 (2 December 2026) extends the same counts to January 2020 and, by the draft data model, lists every on-board
detection whether or not it was matched to a source. The second pass of this hunt is written for that table and is
registered separately, after the release shows what it holds.

## Result of T1 and T2 as registered (2026-11-29 18:20 CST), and Amendment 1, written before anything below was run

**T1 failed.** OS-0014 is not a candidate. It gained 3 transits where its 24 magnitude-matched neighbours gained a median
of 8: ratio 0.375, 5 short. The rule also asked for `short >= 4 x spread`; the neighbours' spread there is 1.48, so the bar
was 5.9 and the star missed it by one transit. The registered consequence stands: the statistic as registered does not
see the event it was built on, and nothing is claimed from its candidate list.

**T2 failed.** 77,774,893 stars were searched and 74,026,922 had enough neighbours and an expectation of at least 6. 6,904
are candidates. At |b| > 20 degrees and 11 <= G < 15: 567 of 8,759,081, or 65 per million, against a bar of 30. Of the
6,904, 86% have a brighter star within 10 arcsec and 3% have `duplicated_source` true.

So the registered hunt is a failure on both counts, and what follows is a second, exploratory search. Its rule is written
knowing OS-0014's numbers, so OS-0014 cannot test it. Its only test is the sky (T4). What I knew when writing it: the
counts above, and nothing about any candidate's photometry.

- **Short** (replaces "candidate"): `expected` >= 6, `ratio` <= 0.5, `short` >= 4. No spread rule.
- **Arm S, the signature**: short, nothing removed, `duplicated_source` true, no brighter star within 10 arcsec. This is
  what a failed merge of a faint cluster would leave (Torra et al. 2021), and it is OS-0014's own description.
- **Arm I, short and isolated**: short, nothing removed, not duplicated, no brighter star within 10 arcsec.
- **Controls**: for each short star, the star nearest in magnitude in the same partition that is not short
  (`ratio` > 0.8) and lost nothing, drawn by the cloud task (`02_deficit.py`).
- **Vetted in ASAS-SN V**, 10.5 <= G < 15.5, any latitude: every star of arm S (the brightest 1,500 if more), a seeded
  random 500 of arm I, and the control of each. The "confirmed" rule is the registered one (T4).
- **T4'.** The confirmed fraction of arm S exceeds that of its controls at one-sided p < 0.001 (Fisher). Reported beside
  it: arm I against its controls, and S against I. If T4' fails, the catalogue signature does not find dimmed stars, as
  H-0021's 28 already suggested, and that is the result.
- T3 and T5 as registered, with "short" and the arms in place of "candidate".

If arm S holds more than a few thousand stars the signature is too common to be the trace of a rare event, and that is
reported with its causes before any vetting.

## Result of T4' with ASAS-SN (2026-11-29 19:15 CST): void, and Amendment 2

T4' as registered: arm S, 1 confirmed of 121 judged; its controls, 1 of 147 (p = 0.70). Arm I, 4 of 418; its controls, 3
of 421. No difference anywhere, and none of the "confirmed" stars is quiet in other years.

**But the test is void, because its instrument fails on the one star known to have vanished.** OS-0014 is in arm S. The
ASAS-SN Sky Patrol light curve fetched for it (the current service, version 2; the catalogued source at the star's exact
position) shows V = 12.53, steady to 0.01 mag, on 23 nights between MJD 57839 and 57911. Those are the same exposure times
at which the case's own ASAS-SN data (the older service, fetched on 27 October) record 17 non-detections, while ATLAS has
the star at 17.7-18.8 mag, SkyMapper at 18.3-19.7 mag in four filters on MJD 57898 against 12.3-13.7 before and after, and
NEOWISE shows it falling 2.5 mag in a day. The camera label differs (bf in the old data, bh in the new), the new errors
are a tenth of the old, and the new light curve lacks the two ingress nights. I do not know why the two ASAS-SN products
disagree. Four other instruments (counting Gaia's missing transits) side with the old one.

So a flat Sky Patrol v2 light curve does not show that a star did not dim, and T4' cannot say that arm S holds no
events. The same applies to hunt H-0021's exploratory check ("none of 28 dimmed"), which used the same service.

Amendment 2, written before any ATLAS request for a star other than OS-0014:

- The sky test is repeated with ATLAS forced photometry (reduced images, MJD 57230-58270) for every arm-S star north of
  declination -50 and 120 of its controls drawn with seed 24.
- Rule: nightly median flux from every row with a positive flux error. Reference = the median nightly flux outside the
  window. A deep night is below a quarter of the reference. Judged: at least 5 nights in the window (the first draft said 8;
  OS-0014's own ATLAS record has 6, and a test that cannot judge its control is the mistake just made), at least 15
  outside, reference at least 10 times the nightly error. Confirmed: at least 3 deep nights in the window, at most 1 outside.
- Instrument check, not a test: the rule applied to the ATLAS file already in the case must confirm OS-0014.
- **T4-ATLAS**: the confirmed fraction of arm S exceeds its controls' at one-sided p < 0.001 (Fisher).
- ATLAS covered the south thinly in 2016-17, so many stars will not be judged; that number is reported.

Correction to amendment 2, made twenty minutes later with requests queued and no result collected. The instrument check
failed on the rule as first written: OS-0014 has 6 deep nights of 6 in the window, and 10 outside it, because its event
runs 25 days past the end of the window and a few nights of a saturated star's record are bad. I had committed the
amendment in the same command that ran the check, so the sentence "must confirm OS-0014" was written before I read the
answer. The rule is now: nights within 60 days of the window count as neither in nor out, and "outside" may hold deep
nights on at most 2% of its nights (or one night). With that the check passes on the case's file, over the full record and
over the span fetched for the other stars. No other star's ATLAS data had been seen when this was changed.
