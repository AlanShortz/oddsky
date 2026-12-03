# Referee report: RNAAS_OS-0014_draft.md (DRAFT v2)

**Verdict: FIX THEN SUBMIT**

reviewed-sha256: 44ac2b44cbf6394b888edcaef56582aaa88758ef64764da274ec871adf9cbcda

The event is real: I recomputed the ASAS-SN, NEOWISE, SkyMapper, ATLAS and Gaia DR4 numbers from the case files with my own code and they hold. Eight things are wrong as written. The largest are the length (about 2,040 countable words against 1,350), a Geometry paragraph that the note's own Gaia transits contradict, and a plates paragraph that claims more than the plates give.

## Errors (must fix)

**1. Length.** RNAAS: "The 1,500 word count limit includes title, headers, captions, and references with 150 words reserved for the required abstract", and "Acknowledge people, facilities, and software in a Note but remember that these count against your 1500 word limit" (https://journals.aas.org/research-note-preparation-guidelines). So 1,350 words for everything but the abstract. My count: abstract 145 (passes); title 13, body 1,112, caption 70, acknowledgments 571, references 268: about 2,040. The acknowledgments must be cut; they alone are 42% of the allowance. Replace the whole section with (104 words):

> This work used data from ESA's Gaia mission (https://www.cosmos.esa.int/gaia), processed by DPAC, which is funded by national institutions, in particular those in the Gaia Multilateral Agreement; NEOWISE and AllWISE through IRSA (doi:10.26131/IRSA144, doi:10.26131/IRSA1); ATLAS; SkyMapper DR4 (doi:10.25914/5M47-S621); TESS through MAST; DASCH; and ASAS-SN. The acknowledgment texts these projects request are reproduced in full in the repository. The analysis and a first draft of the text were produced with the help of AI tools (Claude AI models and the open-source Oddsky tooling) under my direction, with a separate AI referee step. I reviewed the analysis and the text and take full responsibility for the content.

Put the verbatim texts in the repository so that sentence is true. With that and the replacements below the file is still about 1,555 countable words. The further cuts I would make, with their savings, are listed under "Cuts to reach 1,350".

**2. "It was found in an all-sky search … The search covered 1.77 × 10⁸ AllWISE sources at |b| ≥ 10° and recovered ASASSN-21qj blindly."**
Three faults. (a) 176.9 M is the row count of the first pass, of which about 12 M are phantom rows from the id bug; the real count is 164.7 M (`hunts/H-0002/README.md`, `BUG-2026-10-28.md`). claims.py labels the number "sky2 input count"; sky2 is 164.7 M. (b) ASASSN-21qj is at b = −2.2°, outside the cut; the README says the sky was "|b| ≥ 10°, plus ASASSN-21qj's pixel". A calibrator whose pixel was added on purpose was not recovered blindly. (c) |b| ≥ 10° is not all-sky. Replace with:

> It was found in a search of the NEOWISE-R single-exposure catalog (Mainzer et al. 2014) for main-sequence stars that change in the infrared, like ASASSN-21qj before its dimming (Kenworthy et al. 2023). The search covered 1.65 × 10⁸ AllWISE sources at |b| ≥ 10°; ASASSN-21qj (b = −2°), added as a test, was recovered.

**3. Geometry: "The occulted fraction rose from 10% to 92% in about 6 days. For a sharp edge … at least about 2 km s⁻¹ … a ≲ 250 AU".**
The two Gaia transits in the same note rule this model out. Between MJD 57832.868 and 57833.044 (4.2 hr) the star went from 0.275 to 0.539 mag down in G (22% to 39% occulted) and from 0.41 to 0.74 mag down in BP. A sharp edge at constant speed gives 1.3–1.5 km s⁻¹ before that pair, 13–15 km s⁻¹ across it and 1.7–2.0 km s⁻¹ after it. For any straight edge of monotonic opacity the rate of change is bounded by v × (central strip brightness), so the Gaia pair requires v ≳ 12 km s⁻¹ (13 for a uniform disk, 12 with limb darkening u = 0.6, R = 1.1 R☉). "About 6 days" is the ASAS-SN sampling interval, not the ingress time. At 12 km s⁻¹ the size limit is 0.5 AU (72 d) and the circular-orbit limit is a ≲ 7 AU (P ≲ 17 yr), not 250 AU. "Smaller than its orbit" reproduces 1.4 AU only if it means the orbital radius (95 d at circular speed; 0.9 AU for the diameter). Replace the paragraph body with (94 words):

> ASAS-SN has the star 10% occulted on MJD 57831.3 and 92% on 57837.4, but between the two Gaia transits, 4.2 hr apart, the occulted fraction in G rose from 22% to 39%. A straight edge of monotonic opacity crossing a 1.1–1.2 R☉ star needs at least about 12 km s⁻¹ for that, so the occulter is at least about 0.5 AU across and a circular orbit around a ~1.1 M☉ star has a ≲ 7 AU; a clumpy edge relaxes both limits. An occulter smaller than its orbital radius needs a ≳ 1.4 AU.

Abstract: "at least about 0.1 AU across" is still true as a weaker bound; "at least about 0.5 AU across" matches the new paragraph. The author should re-derive this and add it to claims.py; I checked it with my own code only (`.context/referee_os0014/j.py`). Note the consequence: a circular orbit is then confined to P ≈ 13–17 yr by the plates, a testable statement.

**4. A century of plates.** Five statements fail.
- "the plates exclude all periods shorter than 12.9 yr": reproduced only under the script's exact assumptions (95-day event, one plate detection suffices, all detections used). With unflagged detections only (aflags = 0, 421 plates) the shortest allowed period is 7.0 yr; requiring two detections, 5.0 yr; with the 72-day deep phase, 7.0 yr. 97.6% of 1–30 yr reproduces (97.59%).
- "periods near 93 and 46.5 yr remain allowed" reads as if they were the survivors. 38% of all periods from 30 to 130 yr remain allowed.
- "A 95-day event would have been caught 46% of the time": the script computes the fraction of 95-day windows that contain a normal detection, i.e. where an event is ruled out. That is not the chance that the plates would have shown one.
- "the twelfth is missed on every plate of the series": six ax plates were checked (`dasch_1924_comparison.csv`); the series has 179 plates of this field.
- "it is the only such plate in the century … I cannot attribute the miss to plate quality": claims.py tests "limit ≥ 14.3, star missing, no normal detection within 50 days", not what the sentence says (comparison stars were examined on six plates only). ax 488's nearest normal detection is 54.9 days later, so with a 55-day window there is no such plate. More important, the ax series misses this star on 14 of its 60 plates with limit ≥ 14.3 (23%), 13 of them with the star detected within 50 days; plates within 1.15 mag of the star miss it 13% of the time. Only 8 deep plates in the century are isolated by the 50-day rule, and ax 488 is the only ax one. A plate-quality miss there has a prior of roughly one in four to one in eight. It can be attributed to plate quality.

Replace the paragraph body with (134 words):

> DASCH DR7 (Grindlay et al. 2012) has 2,348 plates from 1889 to 1989, with the star detected on 1,176. Phased on 2017, and combined with ASAS-SN and NEOWISE, these detections exclude 97.6% of periods between 1 and 30 yr (all below 12.9 yr; below 7 yr if only unflagged detections count) and 62% of those from 30 to 130 yr, if repeats resemble 2017. Periods near 93 and 46.5 yr are among those allowed, and one plate fits them: ax 488 (1924 April 30, limit 14.4), 93.0 yr before the 2017 event, misses the star with no detection within 50 days, while eleven of twelve comparison stars from 12.9 to 13.9 mag are detected. But ax plates this deep miss the star 23% of the time, so I do not claim an earlier event.

Abstract: "Harvard plates exclude periods under 12.9 yr" → "Harvard plates exclude most periods under 30 yr".

**5. SkyMapper: "v = 19.1–19.7, which is 5.4–6.0 mag below normal and nearly grey; field-star zero points agree to 0.006 mag."**
(a) The g, r and i measurements of that night carry flags = 3 (neighbour, deblended) and use_in_clipped = 0; the neighbour 4.2″ away is detected separately at g = 19.39 (`smss_B_20170525_field.csv`). The text does not say so. (b) The two v exposures, eight minutes apart, are 19.13 ± 0.27 and 19.65 ± 0.04; "5.4" comes from the poor one. (c) I cannot reproduce 0.006. Unflagged field stars brighter than 16 mag differ from their catalogue magnitudes by medians of 0.001–0.013 mag in the five frames. The field file is in the case, contrary to claims.py's note. Replace from "at g = 18.58" with:

> at g = 18.58, r = 18.30, i = 18.31 and v = 19.65 ± 0.04 (a poorer v exposure gives 19.13 ± 0.27), which is 5.4–6.0 mag below normal and nearly grey; g, r and i carry blend flags from a neighbour 4.2″ away, and field stars match their catalogue magnitudes to about 0.01 mag.

**6. "ASAS-SN V photometry (Shappee et al. 2014; Kochanek et al. 2017; first Sky Patrol, camera bf)".**
The light curve is not from Sky Patrol. `data/external/README.md` says "OSU ASAS-SN photometry database (Sky Patrol v2 was down)", the file is `asassnV_B_AP59688822.csv`, and its columns are that database's. The ASAS-SN Photometry Database (asas-sn.osu.edu/photometry) is a different product with its own citation request: Shappee et al. (2014) and Jayasinghe et al. (2019, the Catalog of Variable Stars III paper; I read this through a page summary, so confirm it on the page and take the reference from ADS). Replace with "(Shappee et al. 2014; Jayasinghe et al. 2019; ASAS-SN Photometry Database, camera bf)", swap the reference, and in "A discrepant product" replace "the earlier Sky Patrol light curve" with "the Photometry Database" (twice; text under 10).

**7. "The 1.8 × 10⁷ photospheric stars in the same search drift by only +0.02–0.03 mag in W2."**
18.1 M is the first, bugged pass (the fixed pass has 24.5 M; claims.py's note says sky2). The README says they drift "0.02-0.03 mag *fainter*"; in a sentence about reddening a bare "+" is ambiguous. Replace with:

> Quiet photospheres in the same search drift 0.02–0.03 mag fainter in W2 by 2024; this star brightened by 0.19 mag.

**8. "ATLAS shows no repeat between 2018 and 2026."**
True of the 908 nights observed (isolated low nights at MJD 59337, 59409, 59815, 59891 and 60087 are single nights with normal neighbours). But the yearly gaps are 93–152 days, five of them longer than 105 days, so a 2017-like event can hide in one. Case claim C25 says so; the note does not. Replace with:

> ATLAS shows no repeat between 2018 and 2026 outside its yearly gaps of 93–152 days.

## Overclaims

**9. "I report a previously unrecognised occultation".** SIMBAD has no object within 10″ and VSX none within 18″ (queried today); the Gaia Science Alerts list has nothing within an hour of arc. Gaia DR4's own variability tables came out today and were not checked (the archive refused my query, error 429). Replace with "I report an occultation, not listed in SIMBAD or VSX, of the field G dwarf".

**10. "The infrared and Gaia ingress … make this a well-constrained long, single occultation of a field main-sequence star."** Delete the sentence. The occulter's speed, size and orbit are uncertain by an order of magnitude (finding 3), "single" contradicts the plates paragraph, and it saves 33 words.

**11. "A discrepant product … I do not know the cause."** The data hold a clue the text omits: Sky Patrol V2.0 gives V = 12.53 before the event too, 0.17 mag brighter than the database's 12.70 (which is what G = 12.46, BP−RP = 0.80 predicts), and the two ingress nights are absent. Replace "I do not know the cause. The four other data sets agree with the earlier light curve." with:

> It is 0.17 mag brighter than the database before the event as well, so it may not be photometry of this star alone. The four other data sets agree with the database.

**12. "Gaia DR3 … lists a variable radial velocity (robust amplitude 51 km s⁻¹ from seven transits)".** The DR3 row has rv_nb_deblended_transits = 4. Replace with "lists a scattered radial velocity (robust amplitude 51 km s⁻¹ from seven transits, four of them deblended)". Also, a 51 km s⁻¹ amplitude means a close pair; that companion cannot be the "unseen companion" carrying the occulter at a ≳ 1.4 AU. One clause in Interpretation ("a third body, if the star is a close binary") would prevent the confusion.

**13. Abstract: "reddened by 0.15 mag some months later and remains so".** NEOWISE ended in 2024. Replace "remains so" with "stayed so through 2024".

**14. "at least 99.3% occulted through the deep phase".** ATLAS starts on MJD 57855.6. From 57839 to 57855 only ΔV > 3 mag (94%) is known. Replace "through the deep phase" with "from MJD 57856 to 57911". The abstract's "for about two months" is fine (55 days). "Near-total" in the title is acceptable.

**15. "eight comparison stars stay within 0.14 mag".** The largest deviation in the 21 epochs from MJD 57831 to 57934 is 0.144 mag (AP59688823, V = 14.3). Write "within 0.15 mag".

## Minor

16. Caption: "ATLAS c and o nightly means" are medians of flux (`figure1.py`). The figure normalises ATLAS to the median after MJD 58100, the text to the 2018 median (4% apart in o).
17. Figure, panel (a): the non-detection triangles point up on an inverted axis; a limit meaning "fainter than this" should point down. Otherwise the figure shows what the caption says. `dbf_figure1.csv` matches the plotted points.
18. "ΔV > 4.1 mag (3σ)": I get 4.08 with the quoted errors and 4.03 with the scatter of the 17 fluxes. The stack is itself a 4.5–5σ detection at 1.5% of normal flux, which is what Gaia sources within ASAS-SN's 16″ aperture supply (1.3%). "ΔV > 4.0" is safer.
19. "~1.8-day signal centred on the star in Sector 13": my periodogram gives 1.99 d in Sector 13 and 1.79–1.85 d in the other three. Write "a 1.8–2.0-day signal".
20. All five event transits carry phot_ccd_proc_flags = 128 on the astrometric-field CCDs and no other transit does. Look the bit up in the DR4 documentation before submitting.
21. "3–9 months after the occultation ended": 2.5 and 8.9 months from MJD 57933.
22. "d ≈ 420 pc": 1/ϖ is 426 pc; GSP-Phot gives 418. Acceptable. The coordinates are the DR3 position moved to epoch 2000.0 (verified); "J2000" alone does not say that.
23. claims.py. (a) `c.number("The four other data sets", 4)` compares a constant with itself. (b) Six "external" notes say the data are not in the case when they are: forced fluxes, comparison stars, SkyMapper field, DR3 RV row, AllWISE row, DASCH scan. They should be recomputed. (c) Two notes cite sky2 for sky1 numbers (finding 2, 7). (d) "only such plate" tests a different property from the sentence (finding 4). (e) "SkyMapper in six filters" counts filters, not the brightening. (f) No check covers the Gaia ingress rate.

## Cuts to reach 1,350

After findings 1–15: title 13, body about 1,119, caption 70, acknowledgments 104, references about 246 (Grindlay et al. 2009 dropped; DASCH asks only for the 2012 paper): about 1,555. Candidates, in the order I would take them:

| cut | words |
|---|---|
| "Gaia DR3 had matched only three new transits … six to twelve." (already counted above) | 21 |
| Analogues: keep ε Aurigae, drop EE Cep and Gaia17bpp with their two references | 42 |
| TESS sentence and Ricker et al. 2015 | 31 |
| Acknowledgments: drop the DPAC funding clause and the DOIs' labels, to about 75 words | 29 |
| Wright et al. 2010 (the AllWISE DOI stays in the acknowledgments) | 21 |
| Shingles et al. 2021 (ATLAS says the service "can be cited as") | 20 |
| Requested follow-up as one sentence plus the repository sentence | 15 |
| Caption: drop "The data behind the figure are provided." and tighten | 15 |
| "After MJD 57950 the median G is 0.037 mag brighter…": fold into "Before and after" as "(Gaia DR4: 0.037 mag)" | 12 |
| SkyMapper: drop the parenthesis on the poorer v exposure and write "5.8–6.0 mag" | 9 |

These total 194 beyond the first row and land at about 1,360; one more sentence has to go. Recount after editing; the AAS office's count is final.

## What I checked and how

- **Recomputed with my own code** (`.context/referee_os0014/*.py`, pandas on the case's parquet and raw external files, not claims.py): every ASAS-SN number in the text; the 17-flux stack; the eight comparison stars; NEOWISE single exposures and visits; SkyMapper per-visit photometry, flags and field offsets; ATLAS nightly medians from the raw forced-photometry file (0.34–0.67%; egress 22%, 32%, 80%, 94%); ATLAS 2018–2026 nightly medians and gaps; Gaia DR4 transits, depths, colours, (BP+RP)/G ratio (1.11–1.24 in the deep phase against 1.29 normally, so no sign of blended BP/RP flux); DR3 transit bookkeeping (3 added; 285 comparison stars gained 6–12); the DASCH period scan under five variants; the 1924 comparison table; deep-plate miss rates; geometry with a uniform and a limb-darkened disk.
- **The 16 externals.** Hold: 0.5% within 6″ (0.54%, three sources at 4.4–5.7″; note this exceeds the star's own 0.33% residual); RV amplitude 51.1 km s⁻¹, 7 transits; W1−W3 = −0.179 ± 0.161; "about 0.05 mag" brighter (ASAS-SN 0.02–0.05, SkyMapper 0.04–0.07 in six filters, Gaia 0.037); 97.6%; windows near 93 and 46.5 yr; three 1924 plates (ax 488, 528, 535; four shallower ones also miss); the ~93-yr window. Hold with a caveat: ΔV > 4.1 (finding 18); a ≳ 1.4 AU (finding 3); TESS (finding 19; pixel localisation not re-run). Fail or need rewording: 0.14 mag (15); 0.006 mag (5); 1.8 × 10⁷ and the W2 drift (7); 1.77 × 10⁸ (2).
- **paper-check**: 99 recomputed, 16 external, 0 failures on this hash. It passes with findings 2–8 present.
- **Internal consistency**: abstract, text, caption and figure agree with one another except where noted (16, 14).
- **References**: all 18 entries are cited and every citation is listed; forms match `.context/rnaas_refs.md`. I did not redo that check. One reference is wrong for the product used (finding 6).
- **RNAAS rules**: read today at journals.aas.org/research-note-preparation-guidelines and /research-notes. One figure or one table, not both (one two-panel figure: passes). Abstract required, 150 words (145: passes). The page says nothing on AI tools; the note's statement is present.
- **Web lookups**: SIMBAD (Harvard mirror), AAVSO VSX, Gaia Science Alerts list (27,076 alerts, to January 2025; nearest is 64′ away).

## Limits of this review

- Gaia DR4 variability and classification tables were not queried (archive error 429 on release day). "Not listed" in finding 9 does not cover them.
- The ≥ 12 km s⁻¹ bound in finding 3 is my derivation from two transits and has had no second check. It assumes the two G fluxes are sound (BP agrees) and a monotonic edge.
- The hunt-level numbers (1.65 × 10⁸, the W2 drift) were read from the hunt README, not re-queried.
- TESS pixel localisation, the GOST scanning-law predictions and the on-board detection table were not re-run.
- The ASAS-SN Photometry Database citation was read through an automated page summary, not the page itself. The meaning of Gaia flag bit 128 was not looked up.
- I did not inspect plate ax 488 or any image.
- Whether the author list and affiliation count toward the limit is not stated by RNAAS; I left them out.

## Re-check of v3

**Verdict: SUBMIT, with one condition the author owns.** Nothing in the text must change.

document-sha256: 4b11cda4f23f005cef115389118ce62ccb0f5b1f6114389eb7fa4892a945b5da

Condition: `docs/papers/rnaas_os0014/ACKNOWLEDGMENTS.md` is not yet tracked in git. The note says the acknowledgment texts "are reproduced in full in the repository"; commit and push it (with the receipts) before submitting. The repository itself is public today (`gh repo view`: PUBLIC; the page returns 200).

### What I checked

- **Findings 1–15 of the first report**: all applied or removed with the sentence they concerned. The search sentence, SkyMapper sentence, product name, W2 drift, ATLAS gaps, Geometry and plates paragraphs match the data as I recomputed them for v2.
- **"For a circular orbit that speed implies a period under about 17 yr, most of which the plates exclude."** Correct. At 12.0 km s⁻¹ around 1.1 M☉, a = 6.8 AU and P = 16.9 yr. I reran the period scan from 0.3 yr: the plates with ASAS-SN and NEOWISE exclude 100% of periods from 0.3 to 1 yr and 99.8% from 1 to 16.9 yr (allowed: 12.90, 14.05–14.06 yr). Under the three weaker variants (unflagged detections only, two detections required, 72-day event) the figure is 99.1–99.6%. "Most" understates it.
- **"this star brightened by 0.19 mag"**: W2 visit median 11.0915 before MJD 57800, 10.898 after 58100; 0.193 mag.
- **"by 0.037 mag in Gaia G"**: 0.0369 (23 transits after MJD 57950 against 18 before 57800).
- **Abstract, "at least about 0.5 AU across if that edge is straight"**: 12.0 km s⁻¹ for 72 days is 0.50 AU. The monotonic condition is in the text; the abstract's shorter form is acceptable.
- **Abstract, "exclude most periods under 30 yr"**: 97.6% by the script's scan; 92.4–96.1% under the weaker variants.
- **"0.17 mag brighter than the database before the event"**: 0.166–0.168.
- **`fastest_fade` in claims.py**: honest. The stellar strip profile is symmetric and falls from the centre, so the k brightest strips are the k central ones and their sum is the largest share any straight monotonic edge can cover in that distance. It returns 13.2 km s⁻¹ (uniform, 1.1 R☉) and 12.1 (u = 0.6), the values I derived independently for v2.
- **Words, by the RNAAS rule**: abstract 147 (limit 150). Title 13, body 1,002, caption 56, acknowledgments 87, references 173, three section headers: 1,334 (limit 1,350); 1,339 with the author and affiliation lines. Whole file 1,500.
- **Citations**: twelve references, each cited; every citation in the text is in the list. Jayasinghe et al. 2019, MNRAS, 485, 961 is "The ASAS-SN catalogue of variable stars III" (arXiv:1901.00009), and asas-sn.osu.edu/photometry, read directly this time, asks for exactly "Shappee et al. (2014)" and "The ASAS-SN Catalog of Variable Stars III: Jayasinghe et al. (2019b)".
- **paper-check**: 107 recomputed, 8 external, 0 failures on this hash. I reproduced six of the eight externals in the first report (0.01 mag, 0.5%, W1−W3, 97.6%, 62%, the 93 and 46.5 yr windows); 1.65 × 10⁸ and the W2 drift were read from the hunt README.
- **Figure**: triangles now point down; ATLAS is normalised as in the text.

### Recommended, not blocking

- "that speed" in Interpretation has its antecedent two paragraphs up. "12 km s⁻¹" in its place costs one word.
- Figure, panel (a), still plots the poorer v exposure (19.13 ± 0.27, 5.4 mag down) that the text no longer mentions; the text says 5.8–6.0. Drop the point or keep it and accept the mismatch. The caption no longer says the event visit is omitted from panel (b).
- "Requested follow-up": the list lacks "and" before "the Gaia DR4 epoch radial velocities". There is a double space after "30 yr" in the plates paragraph.
- claims.py: `"exclude most periods under 30 yr"` is tested as "shortest allowed period > 12 yr", which is not what the phrase says; the 97.6% that supports it is external. `"d ≈ 420 pc"` accepts 415–430 (1/ϖ is 426).

### Limits of this re-check

- The meaning of Gaia flag bit 7 is taken from the coordinator's quotation of the DR4 data model; I did not read the page.
- Gaia DR4 variability tables were still not queried. "Not listed in SIMBAD or VSX" is what the text now claims and is what I verified.
- The 12 km s⁻¹ bound rests on my derivation and the author's re-implementation of the same argument; no third party has checked it.
- The Jayasinghe reference was confirmed by a web search result and the arXiv listing, not on ADS.
- I did not open the .docx build. The limits listed under the first report otherwise stand.

## Re-check of v5

**Verdict: FIX THEN SUBMIT (two sentences and one abstract clause).**

re-checked-sha256: 7df00472a637e763e87b78e86dc0f5af02798be4cdcb80a7dc0027f3f4a0f4b5

The retreat from 12 km s⁻¹ as the occulter's speed is right, and I should have raised it in v3. But the fallback that replaced it has the same weakness, and the text says it has none.

### Must change

**A. Geometry: "What holds either way is weaker: … so the occulter moved at ≳ 1 km s⁻¹ and, covering the star for 72 days, is ≳ 0.04 AU long."**
It does not hold either way. The 1.6 stellar radii is a relative displacement between two single epochs (MJD 57828.37 and 57839.31), and a star in a binary moves by up to its orbit's diameter between two epochs. For the binary the note itself now proposes, 2a₁ = K P/π: with K = 20 km s⁻¹ (half the 43 km s⁻¹ span) that is 1.3 stellar radii at P = 1.9 d and 2.8 at P = 4 d. So the star's own orbit can supply most or all of the 1.6 radii, and the occulter's speed, and with it the 0.04 AU, has no lower limit from this pair. The surrounding epochs do not rescue it: ASAS-SN observes at nearly the same hour every two or three nights, so for periods near 1 or 2 d (where the best sinusoid and the TESS signal sit) successive epochs catch the star at nearly the same orbital phase. A pattern that changes rather than moves (dust forming in place) evades both limits as well. Also, the first limit is V > 15.749, which is 93.97% occulted, not "more than 94%"; claims.py accepts 93.5. Replace the sentence with (5 words shorter):

> The slower change is no firmer: the star went from normal to at least 94% occulted within 10.9 days, a relative displacement of at least 1.6 stellar radii (≳ 1 km s⁻¹), but a binary orbit wider than the star could supply that too.

Keep the next sentence ("Only if the star is single and the occulter rigid …") as it is.

**B. Abstract: "and at least 0.04 AU long."** Follows from A. Replace "The occulter is mostly opaque, with a dusty edge, and at least 0.04 AU long." with:

> The occulter is mostly opaque, with a dusty edge.

If a size is wanted in the abstract, "; if the star is single and the occulter rigid it is at least 0.5 AU long" is true and brings the abstract to 150 words by my count, with no margin.

**C. "so unless those errors are underestimated twofold the star is a close binary."** Insert "probably" (one word; the net of A and C is four words shorter). The arithmetic is right and the reading is the likeliest one, but "is" is more than 13 transits at signal-to-noise 3–6 carry. Details below.

### (a) The radial velocities

Recomputed from `data/gaia_dr4_epoch_rv.csv` with my own code: 14 transits, errors 3.2–12.6 km s⁻¹; without the ingress transit, weighted mean +2.7 km s⁻¹, χ² = 62.3 for 12 degrees of freedom, range 43.5 km s⁻¹. With errors ×1.5, p = 0.006; ×2, p = 0.21. "Twofold" is the right threshold.

For the claim:
- `radial_velocity_error` is already the corrected one. The DR4 data model says it includes "a correction to mitigate the original known underestimation"; χ² with the raw errors is 88.
- `rv_validity_flag` is true for all 14, so the filter in `epoch_rv.py` is correct and removes nothing. The flag is the documented way to select valid epoch velocities.
- The scatter does not come from deblending. Bit 56 of `radial_velocity_status` (and `grvs_invalid_reason` = 4) marks five of the 13 transits as deblended; the four most deviant (+21.8, +12.9, −21.7, −18.5 km s⁻¹; 3.2–4.6σ) are not among them. The six transits with valid G_RVS alone give χ² = 43.7 for 5.
- `rv_outlier_probability` is 0.01–0.03 for those four. It is 0.54 for the ingress transit, which is rightly left out.
- `rv_assumed_sb2` is false for all; the double-lined table is empty.

Against it:
- Three transits carry it. Without the three most deviant, χ² = 15.8 for 9 (p = 0.07).
- Expected signal-to-noise per transit is 3.1–6.2. The documentation I could reach gives no reliability threshold and no statement that the corrected errors are Gaussian at this level. `vbroad` for the same transits runs from 0 to 108 km s⁻¹ (all flagged invalid), which shows how loosely the line profile is constrained.
- A single star rotating in 1.9 d has v ≈ 30 km s⁻¹ at the equator. Broad lines at this signal-to-noise are a plausible cause of underestimated errors, and the TESS signal fits that reading as well as a synchronised binary.
- "Close" is a further step: it follows from K ≈ 20 km s⁻¹ only for a companion no more massive than the star (then P ≲ 0.8 yr).

Not checked: whether DR4's own non-single-star or `rvs_two_body_orbit` tables list the star. If they do, cite that; if they do not, it is mild evidence against.

### (c) The abstract's new sentences

"Gaia radial velocities suggest the star is a close binary" is acceptable with "suggest". "at least 0.04 AU long" fails (B). "BP−RP unchanged" lost its "to about 0.1 mag"; the three values are 0.65, 0.76 and 0.82 against 0.81. Recommended, not required: restore "to 0.1 mag" if B frees the words.

### (d) Words

Abstract 146 (limit 150). Title 13, body 1,014, caption 56, acknowledgments 81, references 173, three headers: 1,340; 1,345 with author and affiliation. The coordinator counts 1,346; the difference of six is the three headers and how "±", "=" and "≳" standing alone are split, and either count passes. After A–C: 1,336 by my count, abstract 140.

### (e) What the cuts touched

- Citations: twelve references, all cited; every citation is listed. "Gaia Collaboration 2023" after Teff is a correct use.
- The 12 km s⁻¹ statement, as now worded for any fixed pattern, is right: the most light any fixed pattern can newly cover after a shift d is the part of the disk outside its shifted copy, 2d/(πR) for small d on a uniform disk, which gives 13.2 km s⁻¹; limb darkening lowers it to about 12. "1.6 stellar radii" for 94% is also right (1.73 for a uniform disk, less with limb darkening).
- Caption and figure: unchanged from v3 and consistent with the text, except the poorer v point noted before.
- Acknowledgments: "with a separate AI referee step" was dropped; nothing requires it.
- paper-check: 114 recomputed, 7 external, 0 failures. Two checks will need to follow the text: "more than 94% occulted" (tolerance 93.5) and the two "0.04 AU long" phrases.

### Limits of this re-check

- `checks/speed_bound.py` gave no output within two minutes here; I checked the bound analytically, not by rerunning the 4,000 screens. I did not read the outside model's report.
- DR4 documentation: I read the data-model page for `rvs_epoch_parameters_single` through an automated summary. Section 6.4.8.7, which describes the error correction, was not reachable.
- I did not fit orbits beyond rerunning `epoch_rv.py` (best sinusoid P = 0.99 d, K = 21 km s⁻¹, which lies on the one-day alias and is not in the text).
- Limits listed in the earlier sections stand.

## Re-check of v6

**Verdict: SUBMIT.** Nothing in the text must change.

document-sha256: 06d7e28d807ae7c0b3f39f6630e9aa02d5efaf97f7b9b4f0ba319203d5065019

### What I checked

- **Hash**: verified with shasum.
- **A, B and C of the v5 re-check**: applied as written. Geometry now reads "The slower change is no firmer … but a binary orbit wider than the star could supply that too", followed by the single-and-rigid limits (12 km s⁻¹, 0.5 AU, a ≲ 7 AU). The abstract no longer gives a size. The radial-velocity sentence says "probably". "to about 0.1 mag" is back in the abstract.
- **Nothing else moved**: I re-read the abstract, Geometry and the radial-velocity sentence and compared the rest against v5; the remaining differences from the committed v3 are the cuts already reviewed in v5.
- **Words**: abstract 144 (limit 150). Title 13, body 1,010, caption 56, acknowledgments 81, references 173, three headers: 1,336 (limit 1,350); 1,341 with author and affiliation. Whole file 1,499.
- **paper-check**: 112 recomputed, 7 external, 0 failures on this hash. "at least 94%" is now tested as rounding to 94 (the value is 93.97). The new orbit check (K = 21.5 km s⁻¹, P = 1.9 d, diameter above one stellar radius) agrees with my figure of 1.3 radii at K = 20.

### Limits of this sign-off

- Gaia DR4's non-single-star, orbit and variability tables are still unqueried (archive error 429). The text claims only "not listed in SIMBAD or VSX" and "probably a close binary", which do not depend on them; a listing there would be worth one clause.
- The condition from the v3 re-check stands: `ACKNOWLEDGMENTS.md` and the receipts must be committed and pushed before submission, since the note says they are in the repository.
- The limits listed under the v5 re-check stand (DR4 error-correction section not read; `speed_bound.py` not rerun here; outside model's report not read).

## Re-check of v7

**Verdict: FIX THEN SUBMIT (three words).**

re-checked-sha256: 216a3674a694f20397c604beb749a714e019b6a7a25934c9ac82105cc87a8173

### Must change

**"with a short-timescale amplitude of 6.23 mag and no period or orbit."**
"No period" is contradicted by the table the same clause cites. `vari_short_timescale` gives this star `frequency` = 40.056 d⁻¹ (a 36-minute period) beside the 6.23 mag amplitude (`data/gaia_dr4_vari_short_timescale.csv`). The value is surely spurious, from 46 transits with one event, but the catalogue lists it and a reader who opens the row will see it. What the tables support is that no eclipsing-binary, rotation or orbit table has the star. claims.py tests the phrase against the `in_vari_*` membership flags, so it passes while the frequency is there. Replace "and no period or orbit" with (one word shorter):

> and no orbital solution

### Checked and correct

- **Hash**: verified with shasum.
- **"DR4 flags the star as a variable, class eclipsing binary (probability 0.96 …)"**: `classifier_best_class_name` ECL, probability 0.9556; `prob_ea_eb` 0.807. The `gaia_source` row has phot_variable_flag VARIABLE and best class ECL. Fairly worded: it reports the label and does not adopt it.
- **"from 43 transits that omit the three deep ones"**: `vari_summary` has num_selected_g_fov = 43 of the 46, faintest 13.008, which is the second ingress transit; the three at G = 18.66–18.68 are the ones missing. `in_vari_classifier_result` is true, so the classifier worked from that series. The sentence matters and is right: the label rests on the two ingress points, not on the event.
- **"short-timescale amplitude of 6.23 mag"**: 6.2298, from all 46 transits.
- **No orbit**: `in_vari_eclipsing_binary`, `in_vari_rotation_modulation` and `in_vari_compact_companion` are false. The empty non-single-star and orbit tables are as recorded in `TABLES_2026-12-02.md`; no file can show an absent row, so that part rests on the record.
- **Abstract, "Gaia DR4 flags the star as an eclipsing variable, and its radial velocities suggest a close binary."** Accurate. `vari_rad_vel_statistics` (range 55.6 km s⁻¹ over 14, scatter 2.08 times the errors) agrees with the note's own numbers.
- **"not listed in SIMBAD or VSX"**: still true and still fair. It is a statement about those two catalogues, and the DR4 label, published today, is disclosed four paragraphs later.
- **Shortened Geometry sentence** ("The slower ASAS-SN ingress … is no firmer: a binary orbit wider than the star supplies that too."): same content as v6.
- **Cuts**: "(an upper limit)" without its reason, the Sky Patrol sentence without "constant to 0.01 mag", and the abstract without the distance are all still true. The dropped sentence "The edge of the occulter reddens; its body does not." leaves the two facts it summarised in place.
- **Words**: abstract 147 (limit 150). Title 13, body 1,009, caption 56, acknowledgments 81, references 173, three headers: 1,335 (limit 1,350). After the fix: 1,334.
- **paper-check**: 114 recomputed, 7 external, 0 failures. The new classifier and transit-count checks test what the sentences say. The "no period or orbit" check does not (above).

### Limits of this re-check

- I read the stored rows, not the archive. The `vari_*` rows came from the Potsdam mirror according to the record.
- Limits listed under the v5 and v6 re-checks stand.

## Re-check of v8

**Verdict: SUBMIT.** Nothing in the text must change.

document-sha256: d9020bfc1e95b5fc0a2c8723bb00af51d6cf7bee1966e41cb051d6be1b148ce1

### What I checked

- **Hash**: verified with shasum.
- **Scope of the change.** HEAD holds v6 (hash 06d7e28d…, confirmed). `git diff HEAD` shows the v7 changes reviewed above and nothing else, with the last clause of the Gaia DR4 paragraph now reading "and no orbital solution". The v7 text itself was never committed, so I compared against v6 plus my v7 notes, not against a stored v7.
- **The fix**: "no orbital solution" is what the tables support (no row in the eclipsing-binary, rotation, non-single-star or orbit tables) and no longer denies the short-timescale frequency.
- **Words**: abstract 147 (limit 150); everything else 1,334 (limit 1,350).
- **paper-check**: 114 recomputed, 7 external, 0 failures on this hash.

### Limits of this sign-off

- The empty Gaia DR4 orbit tables rest on the record in `cases/OS-0014/predictions/dr4/TABLES_2026-12-02.md`; I read stored rows, not the archive.
- Limits listed under the v5, v6 and v7 re-checks stand, including the author's condition that the acknowledgment texts and receipts be pushed before submission.

## Re-check after submission (figure embedded)

**Verdict: the file is the submitted v8 text with a new header and an embedded figure.** Nothing in the text must change.

document-sha256: 1592b045bbb77e86d9cec24128757d1a714f90d4db9051bd2a5902d16b5b9fb6

### What I checked

- **Hash**: verified with shasum. `origin/main` (fetched) holds the v8 text, hash d9020bfc…, confirmed.
- **Diff.** `git diff origin/main` shows two hunks and no others: the first line "# DRAFT v8, not submitted. Research Notes of the AAS" replaced by the submitted header plus one italic line of links, and one image line above the Figure 1 caption. The title, author, abstract, body, caption, acknowledgments and references are byte-identical to v8.
- **Header against `SUBMISSION.md`**: "2 December 2026" and "AAS84426" match the record (submitted 2026-12-02, manuscript AAS84426). "The text below is the note as submitted" is true by the diff.
- **Links**: the four targets of the italic line and `figure1.png` exist in the checkout.
- **paper-check**: 114 recomputed, 7 external, 0 failures on this hash.

### Limits

- That the note was submitted, and under that number, I take from `SUBMISSION.md`; I did not see the journal's site or open the merged PDF to compare it with the text.
- This file is no longer the word-counted manuscript: the header and link line add words that were not submitted. The counts under "Re-check of v8" describe what the journal received.

## Re-check after submission (figure moved after the abstract)

**Verdict: a pure move.** No wording changed; nothing in the text must change.

document-sha256: 4b34df22efe4c3d6828d7ef4e9146db7ec69b1aff239ee7d61153ce3e503275b

### What I checked

- **Hash**: verified with shasum. `origin/main` (fetched) holds the previous page, hash 1592b045…, confirmed.
- **Diff.** `git diff origin/main` shows one block of six lines (the image line, a blank line, the three caption lines, a blank line) removed from above "## Acknowledgments" and the same six lines added between the abstract and the "---" rule. The removed and added lines are identical, and the two files have the same lines when sorted, so nothing else differs.
- **paper-check**: 114 recomputed, 7 external, 0 failures on this hash.

### Limits

- The order now differs from the manuscript the journal received, where the caption follows the text. The header's "The text below is the note as submitted" remains true of the wording, not of the layout.
- Limits listed under the earlier sections stand.
