DRAFT v2, not submitted

**Stars that went dark in Gaia DR4: a whole-sky search with measured completeness**

Alan Shortz¹

¹ Oddsky (independent)

## Abstract

I searched 1.2 × 10¹¹ transits in Gaia DR4 for stars that fall to 10% of their normal brightness or less for months
to years. The rules were registered in advance (changes are dated), 33,118 synthetic events were hidden in the data,
and an event is accepted only if ZTF or ATLAS also shows the star faint. Of 1.65 × 10⁹ searched stars, 36 events pass,
mostly cataclysmic variables and R CrB stars. Four have no catalogue explanation, two of them known before the search.
One, on the A-type star Gaia DR4 1833311158287283584, lasted at most 436 days in 2017; for at least 109 days Gaia saw
the star at 3% of normal or not at all. For stars brighter than G = 17, closed dark events of 200–800 days that Gaia
alone detects occur at about 4 × 10⁻⁸ per star per year, almost all on known variables.

---

**Search.** Gaia DR4 publishes the photometry of every transit of 2,751,275,248 sources, from 25 July 2014 to
20 January 2020 (Gaia Collaboration 2016, 2026). A star is searched if it has at least 20 valid G transits in 10
visits: 1,646,115,190 stars. An event is a run of transits that are not at the star's normal level, with transits at
25% of normal or less in at least two visits a week or more apart (or in one visit, plus scans in which Gaia saw the
star's neighbours but not the star, making four in three visits over 14 days or more), on a star that is otherwise
steady; it is dark if the fainter half of its faint transits lies at 10% or less. Eight checks for known artifacts
run, four inside the search and four on candidates, among them a scan-angle test using Gaia's commanded scanning law.
The rules, the controls and what would count as failure were fixed in a prediction document before the search read
any light curve but OS-0014's; its 13 dated amendments, several made with results in hand, are public with the code.
Three registered failures happened: as first coded, half of what the rule found was chance, and a channel for faint
stars found nothing; the in-search checks alone pass 37,232 candidates; and 1% of injected 70% dimmings (2.8% near
Gaia's limit) are read as events.

**Controls.** OS-0014 (Shortz 2026) and an M dwarf found on the day of the release by Josh (x.com/joshuawolk),
Gaia DR4 420785642573832576, are recovered, but the rules were written knowing their light curves: they show that the
code works, not that the search is sensitive. Of the 33,118 planted events, 3,614 were recovered, against 3,695
expected from injection; ZTF and ATLAS gave a verdict on 270 of them and confirmed none. Of 19 variable stars named in
advance that an outside light curve shows 1.5 mag or more down for a week inside DR4, 7 were recovered, against 10.9
expected from injection.

**Confirmation.** Dark candidates, and those significant against shuffles of their own visits, were compared with
ZTF light curves (Bellm et al. 2019; Masci et al. 2019; through the SNAD viewer, Malanchev et al. 2023) and, for a
subset, ATLAS forced photometry (Tonry et al. 2018; Shingles et al. 2021). An event is accepted if a survey shows the
star 0.75 mag or more below normal on at least three points over two nights in the window of Gaia's faint transits,
or on a run of ten or more faint ATLAS points between the quiet Gaia transits that bracket it (how OS-0014 and
Gaia DR4 1833311158287283584 enter); three events rest on ZTF non-detections. Two further AI agents reviewed the
accepted events and removed nine.

**Results.** 36 events pass: 17 cataclysmic variables in low states, 10 R CrB or DY Per stars, 4 young stars, a
main-sequence dipper candidate already published by Tzanidakis et al. (2025), and 4 that no catalogue explains:
OS-0014, Josh's star, the star below, and Gaia DR4 4510405299420128128, a blue dwarf (M_G ≈ 6.6) at 3% of its
brightness in 2019, listed in VSX as an RR Lyrae star, which its luminosity excludes; it is probably an uncatalogued
cataclysmic variable.

**Gaia DR4 1833311158287283584** (α = 300.70432°, δ = +23.48505°; G = 15.98, BP − RP = 1.25,
ϖ = 0.28 ± 0.04 mas, Teff ≈ 8400 K from Gaia DR4) stays within 5% of its normal brightness in all 85 transits
outside 2017. It is missing from all seven of Gaia's scans from MJD 57826.0 to 57922.8, is at 2.7% of normal on
MJD 57935.0, at 56–66% from MJD 57985.1 to 58059.4, and back to normal on MJD 58202.5 (Figure 1b). ATLAS o-band
fluxes on 12 nights from MJD 57826.6 to 57930.6 are all below 15% of normal. A G = 18.19 star 1.25″ away lies inside
the ATLAS beam, so ATLAS cannot measure the minimum. For at least 109 days Gaia saw the star at 3% of normal or not at
all; the whole event lasted at most 436 days. Gaia DR4 flags the star as variable, with no class, and the ATLAS
variable-star catalogue (Heinze et al. 2018) lists it as a candidate stochastic variable flagged dubious; VSX, the
Gaia alerts, SIMBAD and ADS full text have nothing, so the event appears unreported. At M_G ≈ 3 before extinction the
star is far too faint for an R CrB star. A single passage of an extended, nearly opaque body in front of it would
fit; spectra and monitoring would tell.

**Completeness and rate.** Into 4,115,352 real light curves I injected 8,230,704 synthetic events. At 3% of normal
brightness, 79–86% of events lasting 200–400 days on stars of G = 13–17 come back as candidates, and 22% or less of
events lasting 50 days or less at any brightness (Figure 1a). Real stars do worse: of 8 named variables in cells where
injections give 80% or more, 4 were recovered. Injection cannot test whether Gaia's cross-match keeps a star that
fades. For the about 1.56 × 10⁸ searched stars brighter than G = 17, closed dark events significant in Gaia alone (at
least four Gaia visits) occur at 6.3 × 10⁻⁸ per star per year (90% interval 3.7 × 10⁻⁸ to 10.0 × 10⁻⁸), mostly on
known variables. The efficiency is that test's own (29–41% at 200–400 days), with injected durations of 50 to 800
days weighted equally per logarithmic step; the shortest two are barely seen, so events there are assumed, not
counted, and events of 200–800 days alone occur at 3.9 × 10⁻⁸. Seven of the 13 events, all on catalogued variables or
young stars, could not be tested outside Gaia and count at the confirmed fraction, 31 of 37. For events no catalogue
explains (one: Gaia DR4 1833311158287283584) the rate is 5.3 × 10⁻⁹ (90% interval 0.03 × 10⁻⁸ to 2.5 × 10⁻⁸).

**Limits.** The search misses stars dark at one Gaia visit with no missed scans, stars that dim often, and stars
noisy enough that a dark transit counts as normal. It rarely finds events on stars fainter than G ≈ 19, two thirds of
those searched. A further 21 events significant in Gaia alone could not be checked by any survey; they are listed for
follow-up.

**Figure 1.** (a) Share of injected events at 3% of normal brightness recovered as candidates, against duration, by G
magnitude. (b) Gaia DR4 1833311158287283584: Gaia G (filled), Gaia scans with no transit (ticks; seven scans in four
visits), ATLAS o nightly medians (open), relative to normal.

## Acknowledgments

This work used data from ESA's Gaia mission (https://www.cosmos.esa.int/gaia), processed by DPAC; the Zwicky
Transient Facility; ATLAS; SIMBAD; and the AAVSO VSX and International Database. The search, the analysis and a first
draft of the text were carried out by an AI agent (Claude Fable 5.2, Anthropic) through the open-source Oddsky tooling
under my direction; separate AI agents audited the code and reviewed the events. I reviewed the analysis and the text
and take full responsibility for the content. Code, prediction document, catalogue and receipts for every number:
https://github.com/AlanShortz/oddsky (hunts/H-0028).

## References

Bellm, E. C., Kulkarni, S. R., Graham, M. J., et al. 2019, PASP, 131, 018002
Gaia Collaboration, Prusti, T., de Bruijne, J. H. J., et al. 2016, A&A, 595, A1
Gaia Collaboration, Brown, A. G. A., Vallenari, A., et al. 2026, A&A, submitted (Gaia Data Release 4: content and properties)
Heinze, A. N., Tonry, J. L., Denneau, L., et al. 2018, AJ, 156, 241
Malanchev, K., Kornilov, M. V., Pruzhinskaya, M. V., et al. 2023, PASP, 135, 024503
Masci, F. J., Laher, R. R., Rusholme, B., et al. 2019, PASP, 131, 018003
Shingles, L., Smith, K. W., Young, D. R., et al. 2021, TNSAN, 7, 1
Shortz, A. 2026, RNAAS, submitted
Tonry, J. L., Denneau, L., Heinze, A. N., et al. 2018, PASP, 130, 064505
Tzanidakis, A., Davenport, J. R. A., Caplar, N., et al. 2025, ApJ, 991, 118
