# H-0024: the transits that are not there, over the whole sky

Opened and run 2026-11-29. Preregistered in `PREREGISTRATION.md`, with two amendments and one correction, each dated and
each saying what was known when it was written.

**Status.** One investigator. The hunt as registered failed its first two tests. The amended, exploratory search failed
its sky test: with ATLAS, which does see the control, no star with the signature dimmed except OS-0014 itself. Not refereed. Nothing here has been sent anywhere, and no star is named.

## Question

OS-0014 was more than 99% occulted for three months in 2017, and Gaia DR3 matched 3 new transits to it where its
neighbours gained 6 to 12 (`cases/OS-0014`, claims C30 to C36). If a vanished star always looks like that in the
catalogue, the catalogue is a record of every star that vanished in the year DR3 added. Does it?

## Summary

- **No, not as a general rule.** Of 5,283 long-period variables whose G range exceeds 3 mag, none is short of transits
  (median ratio to neighbours 1.0). The one R CrB star that could be tested and was deep in a decline that year gained
  five times what its neighbours did. Gaia's cross-match keeps stars that fade. An independent rehearsal on DR3 light
  curves found the same (hunt H-0026: all 143 deep variables kept their deep transits). OS-0014 is the exception, not
  the pattern.
- **The registered statistic missed OS-0014 by one transit** (T1 failed) and flagged 65 stars per million at high
  latitude against a bar of 30 (T2 failed).
- **Across the sky the signature is rare.** 77.8 million stars searched; 71,903 gained half or fewer of the transits
  their neighbours did; 90% of those sit beside a brighter star and 83% had transits moved to another source. Short,
  nothing removed, duplicate flag on, and isolated: 185 stars with 10.5 <= G < 15.5. Three quarters of those show
  double-peaked images.
- **None of the others dimmed.** ATLAS judged 147 of the 164 it could reach. One is confirmed: OS-0014, the star the
  signature was written from. The other 146 are not. Among 105 judged controls, 2 are "confirmed", both on bad rows.
  The signature does not find dimmed stars. (An earlier ASAS-SN version of this test was void: that service shows
  OS-0014 itself as a flat line.)
- **Found on the way:** the current ASAS-SN Sky Patrol attributes OS-0014's V-band photometry to a different camera
  than the older service did and reports V = 12.53 on 23 nights when ATLAS, SkyMapper, NEOWISE and the older ASAS-SN
  data have the star five to six magnitudes down.

## Data (`infra/gcp/gaia_slim.py`, `scripts/02_deficit.py`)

Every Gaia DR3 source brighter than G = 16.5, 24 columns, from the public Parquet copy of `gaia_source` (LSDB HATS;
2,016 partitions; 1.81 billion rows read), on Google Cloud Batch. About two dollars, by job durations and list prices.

| | stars |
|---|---|
| searched (9 <= G < 16) | 77,774,893 |
| with at least 20 neighbours of similar magnitude within 0.5 degree | 74,933,625 |
| and an expectation of at least 6 new transits | 74,026,922 |
| had transits removed in the DR3 cycle (not eligible to be short) | 1,994,344 |
| `duplicated_source` true | 568,067 |

Stars brighter than about G = 12 mostly have too few neighbours within a magnitude and get no statistic.

## The statistic

`new_matched_transits` of the star against the median of its 40 nearest neighbours within a magnitude that lost nothing
and are not duplicates. `ratio` is the star's count over that median; `short` is the difference.

## Tests

### T1, the control is found blind: failed

OS-0014 has ratio 0.375 and is 5 short. The rule also required `short >= 4 x spread`; its neighbours' spread is 1.48, so
the bar was 5.9. Not a candidate. As registered, nothing is claimed from the candidate list.

### T2, the false-alarm rate: failed

6,904 candidates. At |b| > 20 degrees and 11 <= G < 15: 567 of 8,759,081, or 65 per million, against a bar of 30.
86% of candidates have a brighter star within 10 arcsec.

### Amendment 1: a second rule, written knowing OS-0014's numbers

Short: expectation at least 6, ratio at most 0.5, at least 4 short. No spread rule (`work/arms.json`).

| | stars |
|---|---|
| short | 71,903 |
| with a brighter star within 10 arcsec | 64,403 |
| with transits removed | 59,800 |
| duplicated | 2,755 |
| **arm S**: short, nothing removed, duplicated, isolated, 10.5 <= G < 15.5 | 185 |
| **arm I**: the same, not duplicated | 3,906 |

OS-0014 is in arm S by construction and cannot test it. Recorded and not used to select: 76% of arm S have
`ipd_frac_multi_peak` above 2, 58% have no RUWE, 3% are flagged variable. Most are probably close pairs.

### T3, what fraction of deep faders it sees: not measured, and the direction is clear

- Long-period variables with G range above 3 mag (`vari_summary`): 9,944 listed, 5,283 eligible, **0 short**, median
  ratio 1.0.
- R CrB and related stars (the H-0004 calibration list, 74 stars; 66 with ASAS-SN data; 27 with a judgement and a
  statistic): ASAS-SN shows 3 of the 27 more than 2.5 mag below maximum during the year. **None is short.** Their
  ratios are 1.18, 1.26 and 5.08; the last, ASAS-RCB-20, gained 66 transits against 13 expected, because DR3 gathered
  transits an earlier cycle had lost. The other 24 have a median ratio of 1.0. (This judgement rests on the ASAS-SN
  service that failed on OS-0014; it does show these declines, so it is not blind to fading in general.) The first
  version of this test matched one star, because the watch list's ids had been rounded by a float; see below.

So the efficiency for slow, deep fading is consistent with zero, which is good news about Gaia and bad news for the
method. Nothing here measures it for an abrupt drop like OS-0014's, because OS-0014 is the only one known.

### T4', the sky, with ASAS-SN: void

| arm | targets | judged | confirmed |
|---|---|---|---|
| S | 185 | 121 | 1 |
| S controls | 185 | 147 | 1 |
| I | 500 | 418 | 4 |
| I controls | 500 | 421 | 3 |

No arm differs from its controls (p = 0.70 and 0.50), and none of the confirmed stars is quiet in other years. But
OS-0014, in arm S, is not confirmed: the light curve the current Sky Patrol returns for it is flat at V = 12.53
through the event. A test that cannot see its only known positive says nothing about the rest. The same applies to
hunt H-0021's side check ("none of 28 dimmed"), which used the same service and rule.

### The ASAS-SN disagreement (observed; cause unknown)

For OS-0014, at identical exposure times between MJD 57839 and 57911:

| source | camera | what it reports |
|---|---|---|
| ASAS-SN, older service, fetched 27 Oct 2026 (`cases/OS-0014/data/asassn.parquet`) | bf | 17 non-detections (V > 15.7); V = 12.82 and 15.46 on the two nights before |
| ASAS-SN Sky Patrol, current service, fetched 29 Nov 2026 | bh | V = 12.53, steady to 0.01 mag; the two ingress nights absent |
| ATLAS | | 17.7 to 18.8 mag |
| SkyMapper, MJD 57898 | | 18.3 to 19.7 mag in four filters; 12.3 to 13.7 before and after |
| NEOWISE, MJD 57840 | | W1 falling from 12.2 to 14.7 across one day |

For OS-0013 both services use camera bf and agree in shape. A second investigator (hunt H-0025) found the same flat
line independently and ruled out a neighbour's light. Nobody here knows why the current service disagrees; a wrong
camera association for this star is a guess. It matters beyond this hunt: a reader who checks OS-0014 on Sky Patrol
today sees nothing happen.

### T4-ATLAS (amendment 2): failed, with an instrument that sees the control

ATLAS forced photometry, MJD 57230 to 58270, for the 164 arm-S stars north of declination -50 and 120 of their controls
(`scripts/05_atlas.py`, `work/t4_atlas.json`, `work/atlas_vet.csv`). 283 of 284 requests returned; one failed and is
`unavailable`.

| arm | targets | judged | confirmed |
|---|---|---|---|
| S | 164 | 147 | 1 (OS-0014) |
| S controls | 120 | 105 | 2 |

One-sided p = 0.93: arm S does not exceed its controls. The instrument check passes on freshly fetched data: OS-0014 has
6 deep nights of 6 in the window and none outside it. The two "confirmed" controls have nightly fluxes of minus ten
million times their reference: bad rows, not dimmings; the rule should have clipped them and did not.

So of 147 stars with OS-0014's catalogue signature that ATLAS could judge, the only one that dimmed is OS-0014. The
signature is what a close pair leaves far more often than what a vanished star leaves. As a way to find such stars in
DR2 and DR3 it does not work, and its efficiency for any event other than OS-0014's is unmeasured.

## What Oddsky got wrong here, and what caught it

- **A statistic tuned so tightly that it missed its own control.** Caught by registering the control as a test.
- **A sky test whose instrument could not see the control.** Caught only because the control was among the targets
  and I looked at its row. Had OS-0014 lain outside the magnitude range, "no star with the signature dimmed" would
  have been reported as a result. H-0021 did report it, on 28 stars, and a sealed forecast quotes it.
- **A rule committed before its check was read.** The first ATLAS rule was written into the preregistration in the same
  command that ran its instrument check, which failed. Corrected twenty minutes later, before any other star's data.
- **Forty partitions with a report and no table.** Two cloud jobs met on the same files while writing straight to a
  mounted bucket. Caught by counting. The task now writes locally, copies, and reads the copy back.
- **My own ids, rounded by a float, three times in one script chain.** The watch list took each calibration star's id from
  a row pulled out as a record, which turns a 19-digit integer into a float; none of the 73 then matched the catalogue,
  and the first write-up said "the one R CrB star that could be tested". `oddsky doctor`, written the day before from
  eight earlier cases of this mistake, flagged the output table and the test suite refused the commit's check. Fixing
  it took three passes, because the rounding happened in three places. The cloud job was rerun for a dollar.
- **A quota taken by another job** left the second run queued for twenty minutes before I read the reason.

## Limits

- The window is one year (the DR3 cycle), the magnitude range 12 to 16 in practice, and the neighbour rule fails for
  bright stars.
- Arm S's definition was chosen to include OS-0014. It has no independent positive.
- ATLAS covered the south thinly in 2016-17 and saturates near magnitude 12.5; many arm-S stars will not be judged.
- `new_matched_transits` counts transits newly matched in the DR3 cycle, which for a star whose earlier matches were
  repaired is not the same as transits observed in the added year.

## Where it goes

Gaia DR4 (2 December 2026) is expected to list every on-board detection, matched or not. That table, not a count, is
the way to ask whether a star was seen faint, and the tool for it is built and rehearsed (hunt H-0026). For the rate of such events, hunt H-0025 has the first measured answer, from
the infrared: fewer than about 8 in 100 million main-sequence stars a year for occultations of 50 to 200 days.
