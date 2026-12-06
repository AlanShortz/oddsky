**Verdict: FIX THEN SUBMIT**

# Referee report: RNAAS_H-0028_draft.md (DRAFT v1)

reviewed-sha256: 3d72992f4eb8704a30398387b718656f07809099303e4bcb5fd6c9f93e7c541c

This is a systematic result, and the RNAAS policy of 29 October 2026 does not bar it. It is a whole-sky search of every
Gaia DR4 transit. The rules were registered before the search, it reports blind planted events, it measures completeness,
and it gives a rate. The numbers in the note are honest: `paper-check` passes, and I recomputed the parts that matter
with my own code. But several sentences say more than those numbers support, and some say something different:

- The event rule and the confirmation rule, as written, would not admit the note's own headline star.
- The rate is computed in a way the text does not describe. The abstract places it next to an efficiency (about 80%)
  that it does not use, and part of it rests on an assumption about short events.
- A published variable-star catalogue lists the headline star.
- The preregistration is described as stricter than it was, and the registered failures are not mentioned.

All of this can be fixed within the length limit. The replacements below take the note to 149 words of abstract and
1,335 words for everything else. I counted them by applying every replacement to a scratch copy.

## Errors (must fix)

**1. "stays within 4% of its normal brightness in all 85 transits outside 2017".** This is false. Three of the 85 quiet
transits are more than 4% from the median: +4.6% (MJD 57073.59), +4.0% (57449.64) and +5.0% (58369.25). The robust
scatter is 0.5%. The receipt only checks `<= 0.05`, so it passes a sentence that says 4%. Replace with:

> stays within 5% of its normal brightness in all 85 transits outside 2017

**2. The event rule as written excludes Gaia DR4 1833311158287283584.** The note says an event needs "transits at 25% of
normal or less in at least two visits a week or more apart". That is tier M. This star is tier X. It has deep transits at
one visit only (two transits on MJD 57935.0, `duration_min_d` 0.07). It qualifies only by counting the seven expected
scans in which Gaia recorded its neighbours but not the star (`n_absent` = 7). The Limits paragraph then says the search
"misses stars dark at a single Gaia visit", which is the headline star's situation. Replace:

> with transits at 25% of normal or less in at least two visits a week or more apart, on a star that is otherwise steady;

with

> with transits at 25% of normal or less in at least two visits a week or more apart (or in one visit, plus scans in which Gaia saw the star's neighbours but not the star, making four in three visits over 14 days or more), on a star that is otherwise steady;

In Limits, replace "The search misses stars dark at a single Gaia visit, stars that dim often, and stars noisy enough
that a dark transit counts as normal; dark events on stars fainter than G ≈ 19 fall below Gaia's limit and are not
found." with:

> The search misses stars dark at one Gaia visit with no missed scans, stars that dim often, and stars noisy enough that a dark transit counts as normal. It rarely finds events on stars fainter than G ≈ 19, two thirds of those searched.

(Recovery at G 19–20 is 7–12% at 200–800 days, not zero. The searched stars fainter than G = 19 number 1.08 × 10⁹ of
1.65 × 10⁹.)

**3. The confirmation rule as written excludes the same star, and OS-0014.** The window "of Gaia's faint transits" for
1833311158287283584 is MJD 57933–57937. ATLAS has one faint point in it (`atlas_n_faint` = 1). Both this star and
OS-0014 (`atlas_n_faint` 1, run 21) were confirmed by the ATLAS bracket test (A9: an unbroken run of at least 10 faint
points between the quiet Gaia transits that bracket the event). For this star the run is 62. Three further events rest
on ZTF nights on which the star was not detected (`confirmed_how`). Replace "An event is accepted if a survey shows the
star faint by 0.75 mag or more on at least three points over two nights in the same window." with:

> An event is accepted if a survey shows the star 0.75 mag or more below normal on at least three points over two nights in the window of Gaia's faint transits, or on a run of ten or more faint ATLAS points between the quiet Gaia transits that bracket it (how OS-0014 and Gaia DR4 1833311158287283584 enter); three events rest on ZTF non-detections.

**4. What the rate is a rate of.** I reconstructed `scripts/14_rate.py` and `rate.json`.

- (a) It counts only events significant in Gaia alone: dark, closed, tier M or X, at least four event visits, isolated,
  shuffle test passed, A10 and K7 applied. The note says "closed dark events" and nothing more. These are 13 events,
  not the 36 in the catalogue.
- (b) It is corrected by that channel's efficiency, which is 0.29 at 200 days and 0.41 at 400 days at G < 17. That is
  not the 79–86% the paragraph quotes, and not the "about 80%" the abstract puts in the sentence before the rate.
- (c) The exposure is the mean over injected durations of 50, 100, 200, 400 and 800 days, weighted equally per step.
  Per step it is 0.2, 26.9, 272.5, 419.9 and 227.5 × 10⁶ star-years. The 50- and 100-day steps are nearly unseen, so
  6.3 × 10⁻⁸ assumes that events of 50–100 days are as common per logarithmic step as the long ones, without counting
  any. With only the 200–800-day steps, the same events give 3.9 × 10⁻⁸ (I get 3.87 × 10⁻⁸). RESULTS.md section 5 and
  the README call 6.3 × 10⁻⁸ "the rate of events of roughly 150 to 800 days". That label is wrong by a factor of 1.6;
  correct it there too.
- (d) Seven of the 13 events were never tested outside Gaia. Three are LMC R CrB stars, two are CVs and two are young
  stars, all already catalogued as variable or young. They are weighted at 31/37. Stating this is honest, and the
  weighting is conservative for catalogued R CrB stars, but the reader must be told it is more than half the sample.
- (e) "156,236,400" is 400 × the 1-in-400 sample, so it is an estimate. Write "about 1.56 × 10⁸".
- (f) "90% upper bound 2.5 × 10⁻⁸" is the top of a 90% central interval, so it is a 95% one-sided limit. The 90%
  one-sided limit for n = 1 is 2.05 × 10⁻⁸.

Replace the whole Completeness and rate paragraph after its first sentence ("Into 4,115,352 real light curves I injected
8,230,704 synthetic events.") with:

> At 3% of normal brightness, 79–86% of events lasting 200–400 days on stars of G = 13–17 come back as candidates, and 22% or less of events lasting 50 days or less at any brightness (Figure 1a). Real stars do worse: of 8 named variables in cells where injections give 80% or more, 4 were recovered. Injection cannot test whether Gaia's cross-match keeps a star that fades. For the about 1.56 × 10⁸ searched stars brighter than G = 17, closed dark events significant in Gaia alone (at least four Gaia visits) occur at 6.3 × 10⁻⁸ per star per year (90% interval 3.7 × 10⁻⁸ to 10.0 × 10⁻⁸), mostly on known variables. The efficiency is that test's own (29–41% at 200–400 days), with injected durations of 50 to 800 days weighted equally per logarithmic step; the shortest two are barely seen, so events there are assumed, not counted, and events of 200–800 days alone occur at 3.9 × 10⁻⁸. Seven of the 13 events, all on catalogued variables or young stars, could not be tested outside Gaia and count at the confirmed fraction, 31 of 37. For events no catalogue explains (one: Gaia DR4 1833311158287283584) the rate is 5.3 × 10⁻⁹ (90% interval 0.03 × 10⁻⁸ to 2.5 × 10⁻⁸).

(This drops "36–59% at G = 17–18" to make room. Panel (a) shows it.)

**5. The abstract.** Four faults:

- "On the A-type star …, one was below 3%" does not parse ("one" has no referent).
- "below 3% of normal for at least 109 days" is stronger than the data. Gaia measured the star once, at 2.7% (MJD
  57935.0). Before that it is absent from seven scans. ATLAS, whose beam holds a G = 18.19 neighbour (13% of the
  star's flux), shows the blend below 15%, not below 3%.
- "shows the star dark": the confirmation threshold is 0.75 mag (50%).
- The "about 80%" sentence and the rate sentence are coupled as described in finding 4.

Replace the abstract with (149 words by my count; the AAS office's count is final):

> I searched 1.2 × 10¹¹ transits in Gaia DR4 for stars that fall to 10% of their normal brightness or less for months to years. The rules were registered in advance (changes are dated), 33,118 synthetic events were hidden in the data, and an event is accepted only if ZTF or ATLAS also shows the star faint. Of 1.65 × 10⁹ searched stars, 36 events pass, mostly cataclysmic variables and R CrB stars. Four have no catalogue explanation, two of them known before the search. One, on the A-type star Gaia DR4 1833311158287283584, lasted at most 436 days in 2017; for at least 109 days Gaia saw the star at 3% of normal or not at all. For stars brighter than G = 17, closed dark events of 200–800 days that Gaia alone detects occur at about 4 × 10⁻⁸ per star per year, almost all on known variables.

"Weeks to years" becomes "months to years". The significant channel finds 0–5% of 100-day events and nothing at 50
days, and the candidate channel finds 22% or less at 50 days.

**6. "The rules, the controls and what would count as failure were fixed in a prediction document before any light curve
was read".** This is false as stated. PREREGISTRATION section 1 says OS-0014's DR4 light curve had been read and "the
statistic below was written knowing those numbers". The cuts were also written knowing Josh's star's depth, duration and
date. The rules then changed with results in hand: A3 and A4 after F3, A4 redefining significance, A9 and A10 changing
the ZTF, ATLAS, close-pair and open-at-start rules. The rate estimator is not the registered one (A9). Three registered
failures happened (F3 for the rule as coded and for tier H, F6 and F7), and the note does not mention any of them.
Replace the sentence with:

> The rules, the controls and what would count as failure were fixed in a prediction document before the search read any light curve but OS-0014's; its 13 dated amendments, several made with results in hand, are public with the code. Three registered failures happened: as first coded, half of what the rule found was chance, and a channel for faint stars found nothing; the in-search checks alone pass 37,232 candidates; and 1% of injected 70% dimmings (2.8% near Gaia's limit) are read as events.

Then delete "Gaia alone is not enough: 37,232 candidates pass the in-search checks." from Confirmation, since it moved
here. (For "half": 182 dark M/X events against 88 expected by chance, A9.)

**7. "Appears unreported" is incomplete: the star is catalogued.** The ATLAS DR1 variable-star catalogue (Heinze et al.
2018, AJ 156, 241; VizieR J/AJ/156/241) has ATO J300.7043+23.4850 at 0.01″. It is class STOCH with P(dubious) = 1,
built from ATLAS's first two years, and its long-fit range runs from o = 15.73 to 18.03, which looks like the start of
this event. Gaia DR4 also sets `phot_variable_flag` = VARIABLE, with no classifier class. The hunt's prior-art step
(`vet/prior_art/1833311158287283584.json`) searched VSX, VarWISE and three AGN catalogues, and ADS abstracts only for the
2MASS name. It did not search the ATLAS, ASAS-SN or ZTF variable catalogues, nor ADS full text. I searched those
(details below) and found only the ATLAS entry. Replace from "The star was missing or at 3%" to the end of the paragraph
with:

> For at least 109 days Gaia saw the star at 3% of normal or not at all; the whole event lasted at most 436 days. Gaia DR4 flags the star as variable, with no class, and the ATLAS variable-star catalogue (Heinze et al. 2018) lists it as a candidate stochastic variable flagged dubious; VSX, the Gaia alerts, SIMBAD and ADS full text have nothing, so the event appears unreported. At M_G ≈ 3 before extinction the star is far too faint for an R CrB star. A single passage of an extended, nearly opaque body in front of it would fit; spectra and monitoring would tell.

The R CrB clause is needed. A fast fall, then a minimum, then a slow climb with a standstill near 60% is what R CrB
declines look like, and a time-domain referee will ask. `abs_g` = 3.2 at ϖ = 0.28 mas leaves it several magnitudes too
faint even with A_G ≈ 2. The case's "no infrared excess" would also argue against it, but NEOWISE is not used in the
note and I would not add it. Its beam (6.1″) contains the same neighbour.

**8. Missing citations for data the note uses.**

- ATLAS forced photometry: the server asks for Shingles et al. (2021, TNSAN 7, 1). Smith et al. (2020, PASP 132,
  085002) is also requested; add it if words allow.
- ZTF light curves came from the SNAD mirror of the public data release (`scripts/08_ztf.py`). Cite the ZTF data paper,
  Masci et al. (2019, PASP 131, 018003), and the SNAD viewer, Malanchev et al. (2023, PASP 135, 024503).
- Add Heinze et al. 2018 (finding 7).
- The named controls rest on AAVSO V and visual light curves, so the AAVSO International Database must be
  acknowledged.

Replacements: "(Bellm et al. 2019)" → "(Bellm et al. 2019; Masci et al. 2019; through the SNAD viewer, Malanchev et al.
2023)"; "(Tonry et al. 2018)" → "(Tonry et al. 2018; Shingles et al. 2021)"; in the acknowledgments, "SIMBAD; and the
AAVSO VSX." → "SIMBAD; and the AAVSO VSX and International Database." Add these references, all checked on ADS:

> Heinze, A. N., Tonry, J. L., Denneau, L., et al. 2018, AJ, 156, 241
> Malanchev, K., Kornilov, M. V., Pruzhinskaya, M. V., et al. 2023, PASP, 135, 024503
> Masci, F. J., Laher, R. R., Rusholme, B., et al. 2019, PASP, 131, 018003
> Shingles, L., Smith, K. W., Young, D. R., et al. 2021, TNSAN, 7, 1

**9. References as listed.**

- "Gaia Collaboration, Brown, A., Vallenari, A." should be "Brown, A. G. A." The "content and properties" paper has
  no ADS record today. About 40 DR4 papers are on arXiv (2612.xxxxx), but not this one. Use the exact wording on
  ESA's DR4 credit page on the day of submission, and add the arXiv number if it has appeared.
- "Shortz, A. 2026, RNAAS, submitted (AAS84426)": a manuscript number is not a reference. Write "Shortz, A. 2026,
  RNAAS, submitted", or the published reference if it exists by then (no ADS record today). Citing a submitted note is
  routine, but the reader cannot retrieve it. The repository's case file (cases/OS-0014) is the retrievable source, and
  the editor may ask for it.

## Overclaims

**10. "Two known events were recovered without their positions being given".** Literally true, but the prediction
document calls OS-0014 a "design control: recovering it shows the code runs, not that the search is sensitive". A4 made
Josh's star one too, and A3's depth rule was "decided knowing which way it moves that star". Josh's star also has no
identifier in the note. Replace the first sentence of Controls and the named-control sentence:

> OS-0014 (Shortz 2026) and an M dwarf found on the day of the release by Josh (x.com/joshuawolk), Gaia DR4 420785642573832576, are recovered, but the rules were written knowing their light curves: they show that the code works, not that the search is sensitive.

> Of 19 variable stars named in advance that an outside light curve shows 1.5 mag or more down for a week inside DR4, 7 were recovered, against 10.9 expected from injection.

("Dark episode" contradicted the note's own definition of dark, 10%. Testable means 1.5 mag, about 25%. The 10.9 is
the sum of the injection efficiencies of the 19 cells.)

**11. "4 that no catalogue explains".** Two of the four are the design controls, so the search found two new ones. One
of those, 4510405299420128128, is "a cataclysmic variable that no catalogue lists as one" by the hunt's own README.
Meanwhile 6111807250404250112, which has no catalogue entry at all, is classed as a CV from its light curve, and
4062270988769495552 (VSX "L", Gaia LPV) as R CrB. The same evidence is treated in two ways. Replace from "and 4 that no
catalogue explains." to "and the star below." with:

> and 4 that no catalogue explains: OS-0014, Josh's star, the star below, and Gaia DR4 4510405299420128128, a blue dwarf (M_G ≈ 6.6) at 3% of its brightness in 2019, listed in VSX as an RR Lyrae star, which its luminosity excludes; it is probably an uncatalogued cataclysmic variable.

**12. Completeness against real stars.** The note quotes 79–86% and never says that real named variables in cells of
efficiency ≥ 0.8 were recovered 4 times in 8. Injection predicts 6.8, and P(≤ 4) is 0.027 at 0.84. F5 "did not
happen" only because exactly half is not fewer than half. Finding 4's replacement includes this. The README says all
the misses "have nameable causes", but it gives none for ES Aql (a tier M block at 0.8%, no candidate) or UW Cen (one
candidate, not matched). Fix the README.

**13. "ATLAS o-band fluxes on 10 nights from MJD 57885.6 to 57930.6".** This is correct but omits evidence that helps.
With the same cuts, ATLAS o on MJD 57826.6 is 2.8 ± 4.4% of normal, the same day as the first Gaia absence, and 57853.6
is also low. Twelve nights from 57826.6 to 57930.6 are all below 15% (largest 14.1%). ATLAS c is at 6–8% on 57893–57901.
Replace with:

> ATLAS o-band fluxes on 12 nights from MJD 57826.6 to 57930.6 are all below 15% of normal.

Change the receipt window in claims.py from `between(57880, 57935)` to `between(57820, 57935)`.

## Missing

**14. Acknowledgment of AI use.** "Produced with the help of AI tools" understates the record. The README names the
investigator as an AI agent (claude-fable-5.2), which wrote the prediction document, ran the search and vetting, and
wrote the hunt pages. The OS-0014 submission named the model, and this note should too. Replace "The analysis and a
first draft of the text were produced with the help of AI tools (Claude AI models and the open-source Oddsky tooling)
under my direction; separate AI agents reviewed the method and the events." with:

> The search, the analysis and a first draft of the text were carried out by an AI agent (Claude Fable 5.2, Anthropic) through the open-source Oddsky tooling under my direction; separate AI agents audited the code and reviewed the events.

"I reviewed the analysis and the text and take full responsibility" can only be made true by the author.

**15. Josh.** The credit in the text is right in spirit, and the prediction document requires it ("credited by name
wherever his star appears"). But the README records that "no one has been contacted, Josh included". Before
submission, someone should ask Josh whether he agrees to be named and how he wants to be credited: full name, handle,
or an acknowledgment line. That is outbound contact, so it is the author's call. Do not guess his surname from the
handle. Whatever the answer, give his star's Gaia DR4 identifier (finding 10).

**16. Optional, if words allow.** 939 of the first 1,121 "significant" events were the blind plants. That is the
clearest demonstration that the plants did their job.

## Minor

17. "closed" is never defined in the note. If words allow, write "dark events that begin and end inside DR4" (+4 words).
18. The headline star: RUWE in DR4 is 1.41. DR3 parallax is 0.382 ± 0.048 against DR4's 0.281 ± 0.038. The K6
    (split/merge) check flagged it, so the DR3-to-DR4 source mapping changed near a 1.25″ pair. Gaia has no BP or RP
    at the two 2.7% transits, so K3 could not test the deepest point (ATLAS covers it). None of this changes the
    result, but the case file should say it, and "Teff ≈ 8400 K" is GSP-Phot for a reddened, blended star. The case
    title's "missing from Gaia's scans from February 2017" is wrong: the star was last normal on MJD 57766.5
    (13 January 2017) and first absent on 57826.0 (14 March).
19. "at 56–66%": the lowest is 55.5%. Acceptable.
20. Critics: 35 of 36 catalogue events were reviewed; V380 Oph was not (A13). "reviewed the accepted events" is close
    enough.
21. Tzanidakis et al. 2025 is real (2025ApJ...991..118T, "A Systematic Search for Main-sequence Dipper Stars Using the
    Zwicky Transient Facility", Tzanidakis, Davenport, Caplar, Bellm, …; the reference is correct). It reports 81
    dipper candidates. I could not confirm from ADS full text or VizieR that 2082534881979041280 is one of them. Put
    the identifier the paper uses in cases/OS-0040, and consider "a dipper candidate already published".
22. Figure 1. It is legible at full width and the caption matches both panels: (a) is `found_weak` at residual 0.03,
    "recovered as candidates"; (b) is Gaia G filled, absent scans as ticks, ATLAS o nightly medians open.
    - The seven absent scans fall in four visits and show as four ticks. "seven scans in four visits" in the caption
      would stop a reader counting.
    - The legend in (b) sits beside the ATLAS point at MJD 58262; lower right is clear.
    - The yellow G 19–20 curve has weak contrast on white.
    - ATLAS before the event sits at 0.84–0.97 of the post-event normal, a normalisation or season effect. It does not
      affect the text.
    - Panel (a) shows no G < 13 curve, which the abstract does not need.
23. claims.py, after the edits: update the receipts for 5%, 12 nights, 1.56 × 10⁸ (rounded), 3.9 × 10⁻⁸ (exposure over
    the 200–800-day steps), 29–41%, 10.9 and 4 of 8, 7 of 13, 0.03 × 10⁻⁸, 13 amendments and "two thirds". Also add
    every new identifier. `c.every("stays within 4% …", … <= 0.05)` is the kind of receipt that checks a number while
    the sentence says more: tighten tolerances to the stated precision.
24. `docs/papers/rnaas_h0028/` (receipts, figure, data) is untracked and not on `origin/main`. The acknowledgments
    promise "receipts for every number" at the public repository (verified PUBLIC), so commit them before submitting.
25. ZTF and ATLAS ask for acknowledgment texts the word budget cannot hold. As for OS-0014, put them in the repository.
    If the editor insists, "The acknowledgment texts these projects request are in the repository" (12 words) still
    fits, at 1,347.

## Suggested cuts if over length

The note as it stands is within the limit: abstract 149, everything else 990. With every replacement above it is
abstract 149 and the rest 1,335 (title 13, body 1,047, caption 43, acknowledgments 90, references 139, headers 3), 1,340
with the author lines, against 1,350. To keep that I applied two cuts already: "I read all 121,844,977,911 transits."
(duplicated in the abstract), and the K1–K4 list, which became "Eight checks for known artifacts run, four inside the
search and four on candidates, among them a scan-angle test using Gaia's commanded scanning law." If the office's count
comes out higher, cut in this order:

| cut | words |
|---|---|
| "Of the 33,118 planted events, 3,614 were recovered, against 3,695 expected from injection;" (keep the 270/none clause) | 13 |
| "A further 21 events significant in Gaia alone … listed for follow-up." | 20 |
| "(α = …°, δ = …°;" keep only the Gaia ID | 6 |
| "Two further AI agents reviewed the accepted events and removed nine." (the acknowledgment covers the agents) | 11 |

The journal's page (journals.aas.org/research-note-preparation-guidelines, read today) says 1,500 words "includes title,
headers, captions, and references" with "150 words reserved for the required abstract", and that acknowledgments count.
It does not say 1,000. One figure or table: one two-panel figure passes.

## What I checked and how

- **paper-check** on this hash: 71 recomputed, 2 external, 0 failures, reviewed False.
- **Gaia light curve of 1833311158287283584**, recomputed from `data/os0041_gaia_g.csv` and the run's raw parquet:
  - 85 quiet transits, max deviation 5.0% (finding 1);
  - 2.68% and 2.64% on MJD 57934.95 and 57935.03, with BP and RP absent;
  - 55.5–66.1% from 57985.1 to 58059.4, with BP at 0.52–0.69 and RP at 0.60–0.73 of normal, roughly grey;
  - normal on 58202.5;
  - expected-scan table: 11 absent of 97 (7 inside the event, 4 elsewhere, 4.4%), first absent 57825.996, last
    57922.773;
  - 109 = 57935.0 − 57826.0; 436 = 58202.5 − 57766.5.
- **ATLAS**, from the raw reply (`data/os0041_atlas_raw.csv`) with the figure's cuts: o baseline 1,668 µJy, c 1,204.5
  µJy; the nightly values in finding 13. The neighbour was confirmed through VizieR (CfA mirror), Gaia DR3: 1.249″,
  G = 18.157. The case's "2.1″" comes from rounded coordinates.
- **Catalogue rows** of all four unexplained events and every ATLAS-confirmed event (confirmation route, finding 3);
  K7 table; named-control table (finding 12; P(≤4 | 8, 0.84) = 0.027).
- **Rate**: rebuilt the 13-event pool from `catalogue.csv` and `gaia_only_untested.csv` with the script's selection
  (6 confirmed + 7 × 0.838 = 11.86) and the exposure from `efficiency_by_duration` and T = 2,005 days. 189.4 × 10⁶
  star-years reproduces; finding 4.
- **Prediction document and amendments** A1–A13, README, RESULTS, `kills.jsonl` (57 reviews, 9 kills), `killed.csv`,
  `scripts/14_rate.py`, `scripts/08_ztf.py`, `scripts/08b_atlas.py`.
- **Prior art for 1833311158287283584** (6 December):
  - VizieR (CfA mirror): VSX B/vsx (none within 10″), ATLAS DR1 variables J/AJ/156/241 (found, finding 7), ASAS-SN
    variables II/366 (none), ZTF periodic variables J/ApJS/249/18 (none), Gaia DR3 classifier I/358 (none), GCVS
    (none);
  - Gaia Science Alerts list, 27,076 alerts: nearest 34′;
  - ADS full text for the Gaia ID, the 2MASS name in three forms and the ATLAS name: nothing.
- **References** on ADS: Bellm 2019, Gaia 2016, Tonry 2018 and Tzanidakis 2025 are correct. The four added ones are as
  given in finding 8. Gaia DR4 overview and Shortz 2026: no record.
- **Words**: whitespace tokens on the Markdown with emphasis markers removed; "1.2 × 10¹¹" counts as 3. Every
  replacement was applied to a scratch copy and recounted. Abstract 149 and rest 1,335 are for that copy.
- **Figure**: looked at `figure1.png` and read `figure1.py`; finding 22.

## Limits of this review

- SIMBAD (CDS and the Harvard mirror) and ESA's Gaia TAP did not answer today (503 / no connection). I relied on the
  hunt's 4 December SIMBAD lookup and could not query DR4's own variability tables or the neighbour's DR4 epoch
  photometry. With the latter one could test whether the neighbour took the star's transits in the seven absent
  scans. ATLAS shows the blend faint on the dates around three of the four absent visits, so I do not think it matters.
- I did not download any Gaia DR4 bulk file or re-run the search, the injections or the vetting. Efficiencies, plant
  counts and verdicts are taken from the run's outputs.
- I could not find the text of the RNAAS policy of 29 October 2026 on journals.aas.org (research-notes,
  preparation-guidelines and news pages). I judged "systematic" on the policy as summarised in the brief.
- I did not read the AAS reference-style guidance on "submitted" works. Finding 9 is my judgement, not a quoted rule.
- The R CrB argument in finding 7 rests on the DR4 parallax of a source with RUWE 1.41. A parallax error of 2σ does not
  rescue it, but I did not model extinction.
- No person has checked this report.

## Re-check of v2

**Verdict: SUBMIT, on three conditions that change no text.** If any of them changes the text, the hash below no longer
applies, and the changed sentence must be checked again.

Conditions:

1. **Publish the receipts.** `docs/papers/rnaas_h0028/` (claims.py, data/, figure1.py, figure, this report) and the
   note itself are still untracked, and none of it is on `origin/main`. The README, RESULTS and OS-0041 edits are
   uncommitted. The acknowledgments promise "receipts for every number" at the public repository. Commit, merge and
   push before submitting.
2. **The author's own items (findings 9, 14 and 15).** Check the Gaia DR4 overview reference against ESA's credit page
   on the day; it has no ADS or arXiv record today. Only Alan can make "I reviewed the analysis and the text" true. Ask
   Josh about being named. If Josh wants different credit, or the Gaia reference gains an arXiv number, the text
   changes: re-run paper-check and this re-check.
3. **Word count.** It is tight but passes. The AAS office's count is final; if it reports more than 1,350 outside the
   abstract, take the first rows of the cuts table above.

### What I checked

- **Hash.** `shasum -a 256` gives `12cc0866f67d3fd71cd0a9fd973baf2ebebcc2ef72e0d571fe6d40cb7936111c`, as the
  coordinator reports.
- **paper-check.** 84 statements recomputed, 5 external, 0 failures. The five externals are the 13 amendments, A9's
  182 against 88, the nine kills, and my two catalogue lookups. All five match what I found.
- **Findings 1–11, 13 and 14.** All are in the text as written, word for word apart from three changes:
  - "dipper candidate" (my minor 21);
  - "seven scans in four visits" in the caption (minor 22);
  - the two cuts.

  I read each replaced sentence against the data again:
  - 5.0% maximum deviation;
  - tier X wording;
  - the bracket-run confirmation;
  - 3.9 × 10⁻⁸ (3.87);
  - 29–41%;
  - 7 of 13, all on stars catalogued as variable or young (VSX or SIMBAD for each, including 528559089429976192, SIMBAD
    Y*O);
  - 10.9 and 4 of 8;
  - 12 ATLAS nights from 57826.6 to 57930.6, all below 15% (largest 14.1%);
  - "two thirds" (65%);
  - 0.03–2.5 × 10⁻⁸.
- **New receipts.** The 5% receipt now compares the printed number (4.999% rounds to 5). The ATLAS window is
  57820–57935. The 3.9 × 10⁻⁸ and the abstract's "about 4 × 10⁻⁸" are recomputed from `efficiency_by_duration`, as I
  did. "Seven scans in four visits" is checked. "All on catalogued variables or young stars" and "probably an
  uncatalogued cataclysmic variable" have no receipt. I checked the first by hand; the second is a judgement the
  hunt's critic made. Either is acceptable.
- **Did the edits break anything or add a new overclaim?** No. The abstract, body and caption agree with one another:
  - "about 4 × 10⁻⁸ … 200–800 days" in the abstract matches "3.9 × 10⁻⁸" in the body;
  - "at 3% of normal or not at all" appears in both;
  - "two of them known before the search" matches Controls and Results.

  The search sentence and Limits no longer contradict the headline star. The AI statement in the acknowledgments
  matches "Two further AI agents" in Confirmation. Every citation in the text is in the list and every reference is
  cited (10 entries). The four added references match ADS as given in finding 8.
- **Words, by the journal's rule** (1,500 including title, headers, caption, acknowledgments and references; 150 of
  them for the abstract):

  | part | words |
  |---|---|
  | abstract | 149 |
  | title | 13 |
  | three headers | 3 |
  | body | 1,048 |
  | caption | 46 |
  | acknowledgments | 90 |
  | references | 139 |
  | everything but the abstract | 1,339 (limit 1,350) |
  | with the author lines | 1,344 |

  The coordinator's 1,347 differs only in how tokens like "1.2 × 10¹¹" and "200–800" are split. Counting each number
  in scientific notation as one word gives an abstract of 143 and 1,323 for the rest. Every way I count, it passes.
- **Figure.**
  - The legend is now lower right and clear of the data.
  - The G 19–20 curve is legible.
  - The caption matches both panels.
  - One trivial gap: the ATLAS night at MJD 57853.6 (−0.16 of normal) is below the y-axis floor of −0.15, so panel (b)
    shows 11 of the 12 nights the text counts. `ylim(-0.2, 1.2)` in figure1.py would show it. Optional; it changes no
    text.

### Outside the note (not conditions)

- `hunts/H-0028/README.md` item 5 still reads "closed dark events of roughly 150 to 800 days happen at about 6 × 10⁻⁸".
  RESULTS.md is fixed; the README is not. Replace from "for stars brighter than G = 17" to "nearly all on known kinds of
  variable star" with:

  > for stars brighter than G = 17, closed dark events significant in Gaia alone happen at about 6 × 10⁻⁸ per star per year if durations of 50 to 800 days are equally common per logarithmic step (90% interval 4 to 10 × 10⁻⁸), and at 3.9 × 10⁻⁸ counting only 200 to 800 days, the durations the search sees well; nearly all are on known kinds of variable star.

- Optional: add a receipt for "all on catalogued variables or young stars" (the `vsx_type` and `simbad_otype` of the
  seven untested rate events).

document-sha256: 12cc0866f67d3fd71cd0a9fd973baf2ebebcc2ef72e0d571fe6d40cb7936111c
