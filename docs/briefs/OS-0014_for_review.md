# A G dwarf that was more than 99% occulted for three months in 2017 (Oddsky OS-0014)

![The same field in three SkyMapper exposures: March 2016, May 2017, August 2017](../writing/os0014_article/out/three-exposures.png)

![The 2017 occultation in five surveys, and the NEOWISE record from 2014 to 2024](../papers/rnaas_os0014/figure1.png)

**Figure 1.** Top: the field in three 100-second SkyMapper i-band exposures; the marks point at the star, which on 25
May 2017 is at 0.4% of its normal brightness. Bottom left: magnitudes below normal through the event in ASAS-SN V (open
triangles are non-detections), ATLAS c and o, SkyMapper g, r, i and v, Gaia DR4 G, BP and RP, and NEOWISE W1 and W2.
Bottom right: NEOWISE W1, W2 and W1−W2 per visit, 2014 to 2024; the grey band marks the event.

## Abstract

Gaia DR3 6733428488637673984 (2MASS J18330620−3607130; G = 12.46; about 420 pc; Teff ≈ 6000 K) was occulted in spring
2017. It was fainter than normal for about 95 to 105 days, more than 3 mag fainter for at least 72 days, and at least
99.3% blocked at mid-event, nearly grey in g, r, i and v. ATLAS, SkyMapper, NEOWISE, the ASAS-SN Photometry Database and Gaia (DR4, released 2 December 2026) each recorded it; Gaia has the star at G = 18.7, 6.2 mag below normal, with BP−RP unchanged to about 0.1 mag. The ingress took six days and was shallower at 4.6 µm than at 3.4 µm. Afterwards the star's W1−W2
colour reddened by about 0.15 mag and stayed so to 2024. The occulter's size depends on whether the star is a close binary (at least 0.5 AU long if it is single); a dusty disk around an unseen companion is the leading reading. No repeat is seen in 2018 to 2026 or, with one
possible exception in 1924, on a century of Harvard plates. We find no report of the event in SIMBAD, VSX, TNS or the
Gaia alerts; Gaia DR4's variability tables flag the star as an eclipsing variable (probability 0.96, from a light curve without the three deep transits; amplitude 6.2 mag in the short-timescale table; no orbital solution). One data product disagrees: the current ASAS-SN Sky Patrol (v2) shows the star constant through the event.

## 1. Introduction

Long, deep, nearly grey occultations of ordinary stars are rare and each one is informative: ε Aurigae and EE Cep are
eclipsed by disks around companions, and ASASSN-21qj by debris. They are found by chance, usually in one
survey. This star came out of a systematic search of every NEOWISE detection from 2014 to 2024 (146.6 billion
detections, 164.7 million stars at |b| ≥ 10°; hunt H-0002) for Sun-like stars whose infrared brightness changed
abruptly. It was flagged there, and its NEOWISE visit of March 2017 shows it fading by more than two magnitudes within a day. The
analysis was done by AI agents (Claude) using open tools, then attacked by a separate referee agent; no astronomer has
reviewed it. That is what this brief is for.

## 2. Data

All public. Positions and identifiers: J2000 18:33:06.21 −36:07:13.05; TIC 313603515; BP−RP = 0.80; M_G ≈ 4.3;
distance 420 to 426 pc.

| survey | what it contributes | caveat |
|---|---|---|
| ASAS-SN Photometry Database (camera bf), fetched 2026-10-27 | V, 2016 to 2018; the onset, 17 non-detections, the recovery | see section 3.6 |
| ATLAS forced photometry, c and o, 2016 to 2026 | depth of the deep phase; the egress; no repeat since | saturates near the star's normal brightness |
| SkyMapper DR4, u v g r i z | four-filter depth on one night; before and after | one epoch in the event |
| NEOWISE single exposures, W1 and W2, 2014 to 2024 | the infrared ingress; the later colour change | one visit every six months |
| AllWISE 2010 | the star before | |
| Gaia DR2 and DR3 | astrometry, RV scatter, transit counts | no light curve published |
| Gaia DR4 epoch photometry, G, BP, RP, 2014 to 2019 | five transits during the event; before and after | released 2026-12-02; added here the same day |
| DASCH DR7 | 2,348 Harvard plates, 1889 to 1989 | plate limits vary |
| TESS, Sectors 13, 66, 93, 104 | a 1.8-day signal | 21-arcsec pixels |

## 3. Results

**3.1 Onset.** ASAS-SN: normal on MJD 57828.4, 10% down on 57831.35, V = 15.46 (2.76 mag down) on 57837.41.

**3.2 Infrared ingress.** NEOWISE, MJD 57839.9 to 57840.9, nine exposures after cuts: W1 from 1.13 to 3.65 mag down, W2
from 0.41 to 2.03 mag down. The occulter is more transparent at 4.6 µm.

**3.3 Deep phase.** ASAS-SN: undetected on 17 epochs, MJD 57839.3 to 57911.4 (each V > 15.7, so ΔV > 3.0; the stacked
forced flux gives ΔV > 4.1 mag at 3σ). SkyMapper, MJD 57898.6, at the star's position: g 18.58, r 18.30, i 18.31, v
19.13 and 19.65, which is 5.4 to 6.0 mag down. ATLAS: at most 0.3 to 0.7% of normal flux in c and o from MJD 57856 to
57911, so at least 99.3% blocked.

**3.4 Recovery.** ATLAS resolves the egress: 22% of normal on MJD 57922 and 80% on 57926 (later nights are flagged as saturated). ASAS-SN: V = 14.64 on
MJD 57923.3 and normal (12.68) by 57933.3.

**3.5 Controls.** Eight ASAS-SN comparison stars within 0.14 mag have median flux ratios of 0.995 to 1.012 across the
event. SkyMapper field zero points are steady to 0.006 mag. The centroid stays on the star and no neighbour is bright
enough to matter. No Gaia alert (nearest is Gaia16bnn, 1.07° away). TNS: nothing within 60 arcsec (searched
2026-11-30; the same search finds SN 2023ixf).

**3.6 The disagreement.** The current ASAS-SN Sky Patrol (v2, camera bh, fetched 2026-11-29) reports V = 12.53, steady
to 0.01 mag, at the same exposure times where the Photometry Database has 17 non-detections. V2 is 0.17 mag brighter than the database before the event too, so it may not be photometry of this star alone. Three other surveys and Gaia side with the database. Anyone checking Sky Patrol today will see a flat line.

**3.7 Before and after.** Before: photospheric (AllWISE 2010 W1−W3 = −0.18 ± 0.16; NEOWISE flat from 2014 to 2017).
After: about 0.05 mag brighter in the optical than before (ASAS-SN 12.700 to 12.648; SkyMapper 0.04 to 0.07 mag in all
filters), and W1−W2 redder by about 0.15 mag from late 2017 to 2024, with onset between MJD 58008 and 58204, three to
nine months after the recovery.

**3.8 Repeats.** ATLAS 2018 to 2026: none in about 940 nights (scatter 2 to 3%). DASCH: a 95-day vanishing would have
been caught 46% of the time; periods under 12.9 yr are excluded (under 7 yr if only unflagged detections count), 97.6% of periods from 1 to 30 yr are excluded, and
about 93 yr and about 46.5 yr are allowed. In 1924 three plates (30 April to 14 May) miss the star inside a 296-day
gap; on plate ax 488 (limit 14.4) eleven of twelve comparison stars from 12.9 to 13.9 mag are detected (the twelfth is missed on every plate of
the series) and the target is missing. That is 93.0 yr before 2017. But plates of that series and depth miss the star 23% of the time (14 of 60), so this
is weak evidence.

**3.9 Gaia.** RV scatter in DR3 (robust amplitude 51 km/s from 7 transits, 4 of them deblended), RUWE 1.15, `duplicated_source` true. DR3
published no light curve and matched only 3 new transits to the star in the year of the event, where 285 neighbours
gained 6 to 12. DR4 has the light curve (46 transits; baseline G = 12.470):

| MJD | G | below normal | BP−RP (normal 0.81) |
|---|---|---|---|
| 57832.868 | 12.745 | 0.28 mag | (no RP) |
| 57833.044 | 13.008 | 0.54 mag | 1.21 |
| 57867.102 | 18.657 | 6.19 mag | 0.65 |
| 57883.285 | 18.685 | 6.22 mag | 0.76 |
| 57883.359 | 18.674 | 6.20 mag | 0.82 |

So 0.33 to 0.34% of the light at three transits sixteen days apart, grey from BP to RP to about 0.1 mag, and reddened
at ingress (0.74 mag down in BP, 0.34 in RP). After the event the median G is 0.037 mag brighter than before at the
same colour. A forecast of what DR4 would show was sealed on 2026-11-29; its favoured outcome (that these transits
would be missing, 0.55) was wrong and the outcome given 0.30 happened
(`cases/OS-0014/predictions/dr4_occultation_grade.md`).

**3.10 TESS.** A 1.8-day signal of 1.2 to 1.6% in all four sectors, localised on the star in Sector 13 only.

## 4. Analysis

**Size and speed.** Not pinned down, because the star is probably a close binary.

The two Gaia ingress transits are 4.2 hours apart and the blocked fraction rises from 22% to 39% between them. No fixed
pattern of opacity, of any shape, can do that to a star of 1.1 to 1.2 solar radii unless star and pattern move past
each other at 12 km/s or more (`docs/papers/rnaas_os0014/checks/speed_bound.py`; an outside model derived the same
bound blind, `reviews/outside_check_gpt-6.2.md`). If the star is single and that is the occulter's speed, the occulter
is at least 0.5 AU long and a circular orbit has a semi-major axis of at most about 7 AU.

But Gaia DR4's 14 epoch radial velocities of the star (errors 3 to 13 km/s) scatter by 43 km/s, with chi-squared 62 for
12 degrees of freedom about a constant (`checks/epoch_rv.py`). Unless those errors are underestimated twofold the star
is probably a close binary and moves at 20 km/s or more by itself. Then the 12 km/s says nothing about the occulter,
and neither does the slower ASAS-SN ingress (a relative displacement of 1.6 stellar radii in 10.9 days, 1 km/s): an
orbit wider than the star can supply both. All that is then certain is that the opaque part is wider than the star
and its orbit. A radial-velocity orbit would decide it. (This section said 2 km/s and 0.1 AU until 2 December 2026,
then 12 km/s and 0.5 AU for a few hours; case claims C39 and C41.)

**What it is made of.** Grey from v to i (SkyMapper) and from BP to RP (Gaia) at 6 mag of extinction means large
grains or an optically thick screen, not interstellar-type dust. It is not a solid body either: at ingress the star is
redder in Gaia's bands and dimmer at 3.4 µm than at 4.6 µm, so the edge is fine dust that thins with wavelength. The
residual 0.33% is steady over sixteen days and has the star's own colour; scattered starlight around an opaque body
and a small transmitted fraction would both look like that, and nothing here chooses between them.

**Leading reading.** An extended, mostly opaque dusty structure crossing the star: a disk around an unseen companion,
as in ε Aur and EE Cep, on an orbit of decades. A dust cloud from a collision is not excluded. The later W1−W2
reddening may be the same material seen in emission; no causal link is claimed, and the excess fraction and its
roughly 650 K colour temperature depend on whether the photosphere also brightened, so they are not robust.

**Ruled out.** Instrumental causes (three independent surveys, steady comparisons). Blends (the centroid is on the
star). An eclipse within a 1.8-day binary (it cannot last 95 days).

**What this does not tell us.** The mass or nature of the companion, the period, whether the star is young, or whether
the RV variability belongs to the same system. A star this ordinary having an event this deep with no known companion
is the puzzle.

## 5. Conclusion

A Sun-like star was at least 99.3% occulted for about two months in 2017 by something larger than the star that is opaque in the optical and leakier in the infrared. Five instruments saw it, Gaia among them; one current data product does not, for reasons unknown. Nobody appears to have reported it.

What would settle the open questions, in order of cost:

1. **A spectrum.** Lithium (age), Hα (activity or accretion), Na D (gas), and two or three RV epochs (the binary).
2. **Gaia DR4** epoch radial velocities and astrometry (the photometry is in section 3.9).
3. **The 1924 plates** (ax 488, 528, 535), looked at by someone who knows plate defects.
4. **A mid-infrared or SPHEREx spectrum** of the colour change.

What we are asking of a reviewer: does this look real, is anything above wrong or oversold, and is it worth a
spectrum? A draft Research Note is at `docs/papers/RNAAS_OS-0014_draft.md`.

The second, weaker candidate from the same search is OS-0013, a K3 dwarf whose roughly 1000 K infrared excess appeared
abruptly in 2018; see its case.
