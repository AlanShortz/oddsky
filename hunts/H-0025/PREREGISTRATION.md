# H-0025 preregistration: the infrared census of stars that went dark, 2014-2024

Written 2026-11-29, before the all-sky run, and before any candidate's light curve in another survey was fetched.
Anything decided later is an amendment at the end of this file, dated, with what was already known when it was made.

## What was already known when this was written

- The detection code (`src/oddsky/sky/neowise_fade.py`) and its thresholds were written today and run on one HEALPix
  pixel, 11960, which holds OS-0014. **OS-0014 was used to design the statistic** (its event is chromatic, 1.6 mag in
  W1 and 0.7-0.9 in W2, and its W2 baseline shifts by 0.19 mag afterwards; the cuts were set so as not to lose it). It
  is a design control, not a blind one. In that pixel the code searched 14,045 stars and returned one event: OS-0014.
- The existing lists (inventory in `work/inventory.json`): run sky3lens (H-0008) kept 1,095 fades (821 not at an
  edge) among 194.7 M stars, selected as 1-3 visits fainter by at least max(0.2 mag, 6 sigma) in both bands, **grey to
  0.1 mag + 15%**, every other visit within max(0.15 mag, 4 sigma), from visit medians. Run sky4long (H-0009) has no
  fade branch. H-0007 kept 87 + 9 fades from two smaller passes. H-0016 looked at 14 of the 821 at frame level and
  found 5 artifacts. None of these selections can hold OS-0014 (not grey), none can hold a star that drops out of the
  catalogue, and light curves were stored for event stars only, so no efficiency can be measured from what is stored.
  **A re-read of NEOWISE is needed.** Its cost is in `COST.md`.
- No positive control other than OS-0014 has been looked at with this code.

## The search

Run `sky5fade`: `infra/gcp/neowise_fade_job.py` over the 10,145 HEALPix (nside 32) pixels of
`infra/gcp/pixels_sky1.txt` (|b| >= 10 deg), every AllWISE source with 7.5 < W1(AllWISE) < 14.0, NEOWISE-R single
exposures of all years (2013-12-13 to 2024-08-01, T = 10.63 yr). The Galactic plane is left out because a 6 arcsec
beam there blends stars and the optical checks fail for the same reason.

Frames are grouped into the pixel's epochs (gaps longer than 30 days). A frame is good in a band with the cuts of the
earlier passes (frame quality, SAA, Moon, cc_flags clean, ph_qual A or B, one fit component, unsaturated). Per star and
epoch: the number of good frames, their median, and their **bright-side level**, the k-th brightest good frame with
k = 1 + floor(0.2 (n - 1)). An epoch is measured with at least 4 good frames in each band.

**Searched star (the parent set).** Baseline W1 in (8.0, 13.5] and W2 > 7.0; at least 12 measured epochs; at least 6
good W1 frames per quiet epoch on average; at most 2 expected epochs in which the star is seen but not measurable; at
most 5% of its frames with a second AllWISE source within 3 arcsec (the deblend flips of H-0007). The baseline and
scatter of each band are the median and 1.4826 MAD (floor 0.02 mag) of the measured epochs after one pass that drops
epochs beyond max(0.2 mag, 4 sigma).

**Event.** Each epoch of a searched star is one of:

- quiet: measured, both medians within max(0.2 mag, 4 sigma) of the baseline;
- down: measured, bright-side level fainter than the baseline by at least max(0.5 mag, 6 sigma) in W1 **and**
  max(0.25 mag, 6 sigma) in W2. No colour condition: the event may be grey or chromatic;
- dark: not measured, although each of the star's six nearest reference stars (AllWISE W1 9.0-12.5, at least 12
  measured epochs, the sixth within 15 arcmin) has at least 6 good frames in both bands at that epoch; and no frame
  of any quality shows the star with SNR >= 3 within 0.75 mag of its baseline in either band; and no frame there was
  fitted with more than one component;
- other: measured, neither quiet nor down.

A star holds an event when: it has at least one down or dark epoch; all its down, dark and other epochs lie in one
block of at most 6 consecutive epochs; every "other" epoch in the block is fainter than baseline in W1 and not
brighter than the quiet tolerance in W2; no quiet epoch lies inside the block; there are at least 3 quiet epochs before
the block and 3 after it, and at least 10 in all. Events at the edge of the survey are therefore not counted, and
neither are stars that dip twice.

How the failure modes of earlier hunts are met: a minority of bad frames cannot carry an event (bright-side level;
H-0016); a star lost to flags is not dark if any frame shows it (latents, Moon, SAA); coverage gaps are not dark
(neighbours); association flips between close pairs are cut at the star level (`n_allwise`) and at the epoch (fit
components); the AllWISE profile-fit failure of H-0016 touches only the AllWISE magnitude used to choose which sources
are read, not the baseline, which is NEOWISE's own. The wrong-star failure (H-0009) is met at vetting: the optical
star is the Gaia DR3 source nearest the NEOWISE position, and a candidate with a second Gaia star within 6 arcsec that
is less than 3 mag fainter is flagged `blend` and reported separately.

## Positive controls

1. OS-0014: must be an event. Design control (see above).
2. Named objects, listed here from memory before looking any of them up in the run. A control tests something only
   if the run has it in the parent set and a published event of at least 0.5 mag lies inside 2014.0-2024.6; for
   each, `work/controls.csv` will say whether it was in range, and whether it was returned:
   ASASSN-21co, ASASSN-V J060000.76-310027.83, ASASSN-V J213939.3-702817.4, ASASSN-V J192114.84+624950.8,
   ASASSN-21js, ASASSN-21qj, ASASSN-24fw, Gaia21bcv, Gaia17bpp, Gaia20cdd, Gaia20fgk, TYC 2505-672-1, EE Cep,
   VVV-WIT-08, EPIC 204376071, PDS 110, V1400 Cen, KIC 8462852, epsilon Aur; R CrB stars: R CrB, Z UMi, U Aqr, S Aps,
   V854 Cen, RY Sgr, W Men, HV 5637, HV 12842, ES Aql, SV Sge.
   **Expectation, stated now:** most are out of range (saturated, in the plane, too faint, or their events fall
   outside 2014-2024), and R CrB stars are dominated at 3-5 microns by warm dust that does not fade when the star
   does. I expect at most a few to be testable. If fewer than three are testable, the write-up says the named
   controls test nothing and that the sensitivity rests on injection alone.
3. Injection (below) is the control with statistical power.

## Efficiency by injection

One searched star in 500 (a fixed hash of the AllWISE id) keeps all its frames. Synthetic occultations go into those
frames with `oddsky.analysis.injection.neowise_trials`: trapezoid in magnitude (ingress and egress 10% of the duration
each), midpoint uniform in the survey window, duration {10, 20, 50, 100, 200, 400, 700, 1000} days, W1 depth
{0.5, 1, 2, 3, 4.5, 6} mag, W2 depth equal to it (grey) or half of it (the OS-0014 ratio); each frame's SNR scales
with its flux, its magnitude gains the corresponding noise, and a measurement below SNR 3 is lost. At least 1,000
trials per cell, stars drawn at random from the sample, so the efficiency is an average over the searched stars
including the variable ones. The same `detect` decides. Reported: recovered fraction with 68% Clopper-Pearson
intervals by duration, depth and law, and by baseline W1 in three bins (8-10, 10-12, 12-13.5).

False alarms: (a) the sign-flip control, the same rule for brightenings (faint-side level, no dark channel), run on
every searched star in the same job; (b) depth-zero trials on the sample. The dark channel has no mirror; its false
alarms are measured only by the optical vetting and by the controls below.

## Vetting

Every fade candidate if there are at most 600; otherwise a random 600 (seed 25) and every candidate with W1 depth
>= 2 mag or a dark epoch count >= 2. An equal number of controls: sample stars that hold no event, each paired with a
candidate (nearest in baseline W1 among those not yet used) and given that candidate's event epochs. Candidates and
controls go through the same script.

Surveys: ASAS-SN Sky Patrol (V and g), ZTF (g, r; from 2018, dec > -30), and ATLAS forced photometry (c, o) for
candidates that the first two leave untested and that are deeper than 1 mag or dark. For each survey, band and camera:
baseline = median of good points more than 30 days outside [t_prev, t_next] (the quiet epochs that bracket the block),
scatter = 1.4826 MAD. In-event points are those within 5 days of a down or dark NEOWISE epoch. A point is *faint* if it
is fainter than the baseline by at least max(0.3 mag, 5 scatter), or is an upper limit that is at least 0.5 mag
fainter than the baseline; *normal* if within max(0.15 mag, 3 scatter) of it.

- **confirmed (long)**: at least 2 in-event points on at least 2 nights, at least 80% of them faint.
- **confirmed (brief)**: at least 1 faint point within 1.5 days of the NEOWISE epoch, and normal points within the
  5 days: a real event shorter than about ten days (an eclipse). Counted, and kept apart.
- **refuted**: at least 3 in-event points on at least 2 nights, at least 80% of them normal.
- **untested**: anything else, including no source, no points in the window, a saturated or too-faint star, and every
  failed query (recorded as `unavailable`, never as a negative).

A candidate confirmed by one survey and refuted by another is `conflict` and is looked at by hand, with the reason
written down. The false-confirmation rate is the confirmed fraction among the controls.

## Novelty and class

Each confirmed event: `oddsky librarian RA DEC`, VSX by cone, Gaia DR3 parallax, colour and absolute magnitude. Class
from the data only: long-period eclipsing binary (known period, or a grey, flat-bottomed event on a star with a
catalogued period), R CrB-type, young star (above the main sequence with infrared excess, or in a known association),
dust occultation of a main-sequence star (chromatic or irregular, on the main sequence, no excess before), giant with
a long eclipse, unknown. The strongest wording allowed is "apparently unreported", with the list of what was checked.

## What will be claimed

1. N searched stars, T years, the efficiency table.
2. Counts: candidates, confirmed (long, brief), refuted, untested, conflicts; the same for controls.
3. A rate per star per year for confirmed long events, per class and in all, as n / (N T eff f), where eff is the
   injection efficiency averaged over the duration-depth cells stated with it and f is the vetted fraction; 90%
   Poisson intervals (`oddsky.analysis.ratelimit`). Where n = 0, the 90% upper limit. Beside it, the limit that
   treats every untested candidate as real, which is the honest ceiling.
4. Whether such a rate has been published, with the searches run.

If the confirmed list is empty, the result is the upper limit and is reported as a null.

## What would embarrass this method

- The sign-flip control returning as many events as the search (then down events are noise).
- Controls confirmed at a rate comparable to the candidates (then the vetting confirms anything).
- Depth-zero trials returning events at a rate that explains the candidates.
- OS-0014 not returned by the cloud run.

## Amendments

**A1, 2026-11-29, while the all-sky job was running; no candidate list existed and no candidate's optical data had
been fetched.** The vetting code was tried on OS-0014, whose optical event is known. ASAS-SN Sky Patrol through
`pyasassn` (the v2 service) returns for the right star (asas_sn_id 506806465731, 0.03 arcsec from the position) a
V-band light curve that is flat at 12.53 through the whole event (MJD 57839-57911), where the Sky Patrol v1 series
stored in the case (`cases/OS-0014/data/asassn.parquet`) has 17 non-detections and SkyMapper, ATLAS and NEOWISE saw the
star 3-6 mag down. With the preregistered window the two v2 points near the NEOWISE epoch are both "normal". The same
service does show ASASSN-21qj's 2021-22 dimming in g and U Gem's variability in V, so the fault is not general, but
its frequency is unknown. Consequences, fixed now:
- an ASAS-SN verdict of "refuted" is recorded as `refuted_asassn_only` unless ZTF or ATLAS also refutes, and is
  reported in its own column, not added to "refuted";
- ASAS-SN can still confirm (a fault that hides an event does not invent one);
- every candidate that is dark or at least 1 mag deep in W1 and is not confirmed or refuted by ZTF goes to ATLAS, not
  only those ASAS-SN leaves untested;
- OS-0014 is run through the same grading with ATLAS as a positive control of the vetting, and the result is reported
  whatever it is.

**A2, same time.** For a block of several epochs the in-event window is [t_first - 5 d, t_last + 5 d], the first and
last down or dark epochs, not "within 5 days of each": the job did not store the dates of the middle epochs. For a
one-epoch event the two are the same. "Near" (1.5 d) refers to the first and last epoch.

**A3, 2026-11-29, all-sky job still running; still no candidate list and no candidate's optical data.** OS-0014 went
through the vetting as its positive control (`work/vet_control_os0014.json`) and came out **untested**: ZTF does not
reach it, ASAS-SN (v2) shows nothing (A1), and ATLAS, which shows the star 6 mag down, has its first image 15 days
after the NEOWISE epoch, outside the 5-day window. A rule that cannot confirm the best-attested event Oddsky has is too
narrow to carry a census alone. Added, and tuned on OS-0014 (so OS-0014 is a design control of this test too):
- **bracket test.** Between the two quiet NEOWISE epochs that bracket the block, (t_prev, t_next), the longest unbroken
  run of faint points of a survey (same definitions of faint and normal; any normal point of any band of that survey
  breaks the run). `seen` if the run has at least 3 points on at least 2 nights; `not_seen` if the survey has at least
  10 usable points in the bracket and no such run; else `untested`. As in A1, ASAS-SN alone cannot say `not_seen`.
- ATLAS sites are pooled per band (they share a photometric system; OS-0014's faint points and its baseline come from
  different sites), and an ATLAS baseline is trusted to o or c = 12.0, not 12.5.
- The 5-day verdict stays the primary one. The census counts an event as confirmed if the 5-day rule confirms it
  **or** the bracket test sees it, and reports the two counts separately. The same test runs on the controls with
  their paired brackets; its false rate there is reported and is expected to be the share of stars that vary by
  0.3 mag for days (eclipsing binaries among them), which is why the 5-day rule is the stricter evidence.
- ATLAS requests use the window [t_prev - 400 d, t_next + 400 d], because a full-survey request took more than ten
  minutes per star.
OS-0014 by this test: ATLAS `seen`, 24 consecutive faint points on 8 nights, MJD 57855.6-57923.5, up to 6.1 mag.

**A4, 2026-11-29, after the all-sky run and the injection finished; six candidates' ZTF light curves had been
downloaded and none had been opened or graded.** What was known: 239 candidates (217 dark, 22 down), 26 sign-flip
events, 25,861,633 searched stars; 214 of the 217 dark candidates have no associated frame at all in their dark epoch,
57 of them in the second half of 2015, 17 in one LMC pixel. Two changes:
- **ZTF comes from the SNAD mirror** (db.ztf.snad.space, the public data release, good detections only). IRSA's
  ZTF light-curve service timed out on every request today. Candidates and controls use the same source.
- **Position test** (`scripts/08_position_test.py`), for every candidate, before its optical verdict is read: all
  NEOWISE detections within 5 arcsec at IRSA, whatever AllWISE source they were tied to. A dark or down epoch with
  at least 3 detections at SNR >= 3 within 0.75 mag of the star's baseline (window: 25 days either side) is
  `reassociated`: the star was there and the catalogue tied it to another source or to none. Such a candidate is an
  artifact of the association whatever the optical surveys say, and is counted as refuted by NEOWISE itself. The
  injection cannot model this failure, so the efficiency is unchanged and the false alarms it removes are reported.
The clustering in 2015 and in the LMC is the reason: it is what an association fault looks like and not what
occultations look like.

**A5, 2026-11-29, after the position test ran; optical data downloaded for ZTF and partly for ASAS-SN, none graded.**
A4 was worded wrongly for the down channel. Its rule ("at least 3 detections within 0.75 mag of the baseline") is met
by the star's own faint frames whenever a down event is shallower than 0.75 mag in either band: it flagged 16 of the
22 down events, OS-0014 among them, although every detection in their windows is the star's own
(`work/position_test.csv`, `n_seen_other` = 0 for all 22). Corrected: for a **dark** epoch A4 stands as written
(any detection near the baseline within 25 days, the star's own included, means the star was there: 144 of 217); for a
**down** epoch only detections the search did not read count (tied to another source, to none, or farther than
2 arcsec from the AllWISE position: 0 of 22). Of the 144, 80 have such unread detections (median offset from the
AllWISE position 2.07 arcsec, just past the reader's 2 arcsec limit), and 64 have the star's own detections within
25 days of an epoch in which it had none; those 64 lie in pixels near the ecliptic poles, where NEOWISE coverage is
not a one-day visit and the pixel-wide epoch grid cuts it.

**A6, 2026-11-29, after the first grading with ZTF and ASAS-SN.** ATLAS was asked only for the 57 dark or
at-least-1-mag candidates that ZTF had neither confirmed nor refuted **and** that the position test had not already
shown to be artifacts, with their 57 paired controls, not for the 144 artifacts as A1 would have had it: an optical
test of a star that NEOWISE itself shows was there adds nothing, and the queue took about two hours for 114 requests.
Also decided after results were known, and marked as such in the write-up: the classes "cataclysmic variable low
state", "active galactic nucleus" and "long-period variable", which the preregistered list of classes did not have;
the vetting completeness without ASAS-SN (30%) used to correct the limits; and the SkyMapper look at one untested
candidate, which is outside the vetting and changes no count.
