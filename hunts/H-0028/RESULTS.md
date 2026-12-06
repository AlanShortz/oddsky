# H-0028 results

Made by `scripts/17_results.py` from the files named in each section. Nothing here is typed by hand.

## 1. The catalogue: dark events confirmed outside Gaia (`work/catalogue.csv`)

36 events on 36 stars. 20 had ended when DR4 stops, 16 had not. 27 began after Gaia DR3's window. Confirmed by: ZTF 20, ATLAS 16. 33 by faint detections, 3 by ZTF non-detections only.

| kind | events |
|---|---|
| cataclysmic variable | 17 |
| R CrB or DY Per | 10 |
| young star | 4 |
| unexplained | 2 |
| main-sequence dipper, published (Tzanidakis et al. 2025) | 1 |
| unexplained (OS-0014: a G dwarf occulted for about 95 days; its own case file) | 1 |
| unexplained (blue and faint like a cataclysmic variable; the catalogued RR Lyrae type cannot be right) | 1 |

The critic reviewed 35 of them; 1 were not reviewed (`work/kills.jsonl`).

Columns: G = normal brightness; colour = BP−RP; M_G = absolute magnitude where the parallax is good to 20%; light = fraction of normal light at the floor of the event; first = MJD of the first dark transit; days = span of Gaia's faint transits (+ if DR4 ends before the star is back); by = who confirmed; known = what catalogues already say of the star.

| source | kind | G | colour | M_G | light | first | days | by | known |
|---|---|---|---|---|---|---|---|---|---|
| 457696389658069632 | R CrB or DY Per | 9.44 | 3.35 | -1.6 | 4.1% | 58716 | 135+ | ZTF | class RCB; VSX DY Per (DYPer); SIMBAD V* DY Per (RC*) |
| 229989043365962496 | R CrB or DY Per | 9.8 | 4.97 | -0.8 | 5.7% | 58014 | 753+ | ZTF | class RCB; VSX V0414 Per (LB:); SIMBAD IRC +40070 (C*) |
| 6826788566384202496 | R CrB or DY Per | 11.06 | 1.68 | -4.9 | 0.3% | 58236 | 567+ | ZTF | class RCB; VSX U Aqr (RCB); SIMBAD V* U Aqr (RC*) |
| 4062270988769495552 | R CrB or DY Per | 12.34 | 2.76 |  | 0.9% | 57831 | 231 | ATLAS | class LPV; VSX Gaia DR3 4062270988769495552 (L) |
| 6760583299100595200 | R CrB or DY Per | 13.3 | 1.63 |  | 0.4% | 58585 | 222+ | ATLAS | class RCB; VSX ASASSN-V J190309.89-302037.0 (RCB); SIMBAD ASASSN-V J190309.89-302037.0 (RC*) |
| 4170843810605815040 | R CrB or DY Per | 13.35 | 3.04 | -2.1 | 1.4% | 58348 | 418+ | ATLAS | class RCB; VSX IRAS 17550-0753 (RCB); SIMBAD IRAS 17550-0753 (RC*) |
| 5962697118452441088 | R CrB or DY Per | 13.4 | 3.5 |  | 0.1% | 57642 | 701 | ATLAS | class RCB; VSX Gaia DR2 5962697118452441088 (RCB); SIMBAD IRAS 17324-3639 (RC*) |
| 4059484139162110720 | R CrB or DY Per | 13.5 | 4.44 | -0.7 | 3.8% | 58716 | 52+ | ATLAS | class LPV; Gaia alert Gaia19edi; VSX Gaia19edi (DYPer:); SIMBAD 2MASS J17280237-2913412 (LP?) |
| 2083760150252527104 | R CrB or DY Per | 14.01 | 2.0 |  | 0.3% | 58039 | 654 | ZTF | class RCB; VSX ASASSN-V J202514.28+472731.5 (VAR); SIMBAD UCAC4 688-081415 (RC*) |
| 2169557928773377024 | R CrB or DY Per | 14.36 | 5.22 | 0.7 | 1.9% | 58196 | 730+ | ZTF | class RCB; VSX ZTF J210409.72+515736.5 (M); SIMBAD BC 279 (RC*) |
| 4474002634076551680 | cataclysmic variable | 14.49 | 0.42 | 5.2 | 1.5% | 57274 | 53 | ATLAS | VSX V0380 Oph (NL/VY); SIMBAD V* V380 Oph (CV*) |
| 6172949550133714048 | cataclysmic variable | 14.5 | 0.23 | 5.4 | 9.1% | 58110 | 93 | ATLAS | VSX GSC 06742-00051 (NL/VY); SIMBAD ATO J213.4592-29.8897 (V*) |
| 387544008745199360 | cataclysmic variable | 15.49 | 0.1 | 4.4 | 5.7% | 58647 | 211+ | ZTF | Gaia alert Gaia19cyj; VSX HV And (NL/VY); SIMBAD V* HV And (CV*) |
| 5392305812066120960 | cataclysmic variable | 15.66 | 0.16 | 4.4 | 0.9% | 57439 | 654 | ATLAS | VSX ASASSN-17qj (NL/VY:); SIMBAD ASASSN -17qj (HS?) |
| 2006109065688505472 | cataclysmic variable | 15.76 | 0.46 | 5.4 | 3.3% | 58717 | 217+ | ZTF | Gaia alert Gaia19elx; VSX CP Lac (NA/VY); SIMBAD V* CP Lac (No*) |
| 1949023968145705344 | cataclysmic variable | 16.35 | 0.42 | 4.9 | 4.6% | 58417 | 424 | ZTF | class S; VSX MGAB-V204 (NL/VY); SIMBAD GALEX J214903.0+345905 (HS?) |
| 2085300016283506304 | cataclysmic variable | 16.45 | 0.59 | 5.2 | 5.2% | 58509 | 185 | ZTF | Gaia alert Gaia19asz; VSX Gaia19asz (NL/VY); SIMBAD Gaia 19asz (CV?) |
| 1832260604991335296 | cataclysmic variable | 16.5 | 0.68 | 7.6 | 9.9% | 58579 | 56 | ZTF | Gaia alert Gaia19bgg; VSX SERIV 131 (NL/VY) |
| 4084751702252935040 | cataclysmic variable | 16.62 | 0.4 | 6.6 | 1.5% | 58438 | 285+ | ZTF (non-detections) | VSX ZTF19aaprdmx (NL/VY) |
| 5712185733507082240 | cataclysmic variable | 16.84 | 0.48 | 5.5 | 2.4% | 58370 | 341+ | ZTF | VSX MGAB-V292 (NL/VY) |
| 1956270643125484928 | cataclysmic variable | 16.95 | 0.23 | 4.7 | 8.5% | 57510 | 28 | ATLAS | class S; VSX ZTF18absksnc (UGZ+VY) |
| 5604727232302198400 | cataclysmic variable | 17.0 | 0.15 | 3.7 | 9.6% | 58255 | 261 | ATLAS | VSX Gaia DR3 5604727232302198400 (NL/VY) |
| 6111807250404250112 | cataclysmic variable | 17.22 | 0.54 | 6.4 | 6.9% | 58007 | 342 | ATLAS |  |
| 4240058750463318272 | cataclysmic variable | 17.39 | 0.78 | 6.2 | 9.9% | 57298 | 209 | ATLAS | VSX Gaia24dlv (NL/VY) |
| 2207301311100850560 | cataclysmic variable | 17.81 | 1.41 | 7.4 | 7.4% | 58783 | 96+ | ZTF | VSX VSSP J225923.86+625945.6 (NL/VY) |
| 3553773038698989952 | cataclysmic variable | 17.86 | 0.28 | 6.4 | 6.2% | 57161 | 376 | ATLAS | class S; VSX ZTF19aachvbn (CV); SIMBAD ZTF19aachvbn (CV*) |
| 94030341782339968 | cataclysmic variable | 18.17 | 0.26 | 9.6 | 8.3% | 58490 | 217+ | ZTF | VSX BMAM-V450 (CV) |
| 2082534881979041280 | main-sequence dipper, published (Tzanidakis et al. 2025) | 13.6 | 1.17 | 6.0 | 2.4% | 58156 | 102 | ZTF | class ECL; VSX ASASSN-V J201504.29+462719.9 (RCB:) |
| 1833311158287283584 | unexplained | 15.98 | 1.25 | 3.2 | 2.7% | 57935 | 0 | ATLAS |  |
| 420785642573832576 | unexplained | 17.82 | 2.88 | 9.7 | 6.9% | 58760 | 17+ | ZTF |  |
| 6733428488637673984 | unexplained (OS-0014: a G dwarf occulted for about 95 days; its own case file) | 12.45 | 0.81 | 4.3 | 0.3% | 57867 | 16 | ATLAS | class ECL |
| 4510405299420128128 | unexplained (blue and faint like a cataclysmic variable; the catalogued RR Lyrae type cannot be right) | 16.88 | 0.66 | 6.6 | 2.6% | 58709 | 106+ | ZTF (non-detections) | VSX PS1-3PI J184651.19+150824.4 (RRAB) |
| 2016307791941936896 | young star | 13.06 | 2.07 | 3.5 | 8.2% | 58684 | 74 | ZTF | class YSO; VSX NSVS J2342265+633740 (L); SIMBAD EM* GGR 156 (Mi*) |
| 3216517706809394560 | young star | 14.66 | 2.06 | 6.8 | 9.2% | 57273 | 227 | ATLAS | class YSO; VSX V2730 Ori (WTTS); SIMBAD V* V2730 Ori (TT*) |
| 2162947424350344448 | young star | 16.96 | 2.59 | 7.3 | 6.4% | 58675 | 147+ | ZTF | class YSO; VSX Gaia DR3 2162947424350344448 (YSO); SIMBAD 2MASS J20512441+4413043 (Or*) |
| 169806449790496896 | young star | 17.33 | 3.0 | 9.4 | 5.7% | 58338 | 53 | ZTF (non-detections) | class YSO; VSX Gaia DR3 169806449790496896 (YSO); SIMBAD Gaia DR3 169806449790496896 (LP?) |


## 2. Significant in Gaia alone, and what the outside surveys said (`work/sky_counts.json`, `work/gaia_only_untested.csv`)

Dark tier M and X events, isolated, at least 4 event visits, beating 98% of their own shuffles (amendments A4, A9), planted stars removed:

| depth | events | expected_by_chance | share |
|---|---|---|---|
| dark | 98 | 7 | 7% |
| deep | 320 | 34 | 11% |
| shallow | 113 | 4 | 4% |

Of the dark ones that have a `gaia_source` row: 18 are close pairs (a neighbour of half the star's flux or more within 5 arcsec), of which the outside surveys confirmed 0; of the others, 31 are confirmed, 6 refuted and 40 could not be judged by any survey.

Of those, 21 have a quiet stretch before the event (amendment A10) and are listed in `work/gaia_only_untested.csv`; by kind:

| kind | events |
|---|---|
| R CrB or DY Per | 8 |
| cataclysmic variable | 4 |
| long-period variable | 4 |
| young star | 3 |
| unexplained | 1 |
| other catalogued | 1 |

Median G 15.7; 13 began before ZTF; 16 lie south of ZTF's limit.

## 3. Controls (`work/sky_plants_summary.json`, `work/named_controls.json`, `work/slice_c_summary.json`)

- Planted events: 33,118 hidden before the search. Recovered as candidates passing the in-search checks: 3,614, against 3,694.7 expected from injections (ratio 0.978, p = 0.026).
- Blind vetting: ZTF and ATLAS gave a verdict on 270 planted events and confirmed 0.
- Prediction sealed before the key was opened (A7): 73 of 78 refuted events are planted; 0 of 11 confirmed ones.
- Gaia Science Alerts that faded by 2.5 mag or more before 20 January 2020: 14; with a deep transit in this run 11; dark candidates 8; in the catalogue 4.
- OS-0014 and Josh's star: both recovered on the 1% slice without their positions being given; see README.

Named controls from memory (section 5.4(b), amendment A12; `work/memory_controls.csv`): 33 resolved, 33 searched, 19 testable (an outside light curve 1.5 mag down for at least 7 days inside DR4's window), 7 recovered. In cells where the search's efficiency is 0.8 or more: 4 of 8 recovered, so F5 did not happen (by the letter: exactly half is not fewer than half).

| name | kind | gaia_g | outside_series | run_days | efficiency | recovered |
|---|---|---|---|---|---|---|
| KH 15D | occultation or dipper | 17.09 | ZTF zg | 13.0 | 0.0 | no |
| RW Aur | occultation or dipper | 12.25 | AAVSO V | 559.0 | 0.85 | no |
| AA Tau | occultation or dipper | 14.7 | AAVSO V | 55.0 | 0.2 | no |
| V409 Tau | occultation or dipper | 12.8 | AAVSO V | 37.0 | 0.22 | no |
| V854 Cen | R CrB | 7.09 | AAVSO Vis. | 161.0 | 0.84 | no |
| RY Sgr | R CrB | 6.3 | AAVSO Vis. | 66.0 | 0.22 | no |
| S Aps | R CrB | 9.25 | AAVSO Vis. | 163.0 | 0.84 | yes |
| U Aqr | R CrB | 12.4 | AAVSO V | 596.0 | 0.68 | yes |
| Z UMi | R CrB | 10.93 | AAVSO V | 452.0 | 0.85 | yes |
| ES Aql | R CrB | 11.03 | AAVSO V | 190.0 | 0.84 | no |
| SV Sge | R CrB | 9.62 | AAVSO Vis. | 215.0 | 0.84 | yes |
| UW Cen | R CrB | 9.71 | AAVSO Vis. | 297.0 | 0.85 | no |
| V CrA | R CrB | 15.29 | AAVSO V | 1721.0 | 0.7 | yes |
| WX CrA | R CrB | 11.31 | AAVSO V | 779.0 | 0.68 | yes |
| AM Her | cataclysmic variable | 14.51 | AAVSO V | 826.0 | 0.66 | no |
| MV Lyr | cataclysmic variable | 12.79 | AAVSO V | 227.0 | 0.84 | yes |
| KR Aur | cataclysmic variable | 18.63 | AAVSO V | 1269.0 | 0.32 | no |
| V794 Aql | cataclysmic variable | 15.5 | ZTF zg | 100.0 | 0.49 | no |
| VY Scl | cataclysmic variable | 13.68 | AAVSO Vis. | 21.0 | 0.01 | no |


Check K7, scan angle (amendment A12; `work/k7.csv`): fails on catalogue 3 of 36; close pair 6 of 18; gaia only 4 of 25; refuted 4 of 6. Confirmed events that fail are graded C, not removed; Gaia-only events that fail are removed.

## 4. Efficiency (`work/sky_efficiency.csv`; 8,230,704 injected events in 4,115,352 real light curves)

Share of injected events that come back as a candidate passing the in-search checks (what an event needs before an outside survey is asked), by normal brightness; light remaining 3%:

| G | 20 d | 50 d | 100 d | 200 d | 400 d | 800 d |
|---|---|---|---|---|---|---|
| <13 | 0.01 | 0.22 | 0.59 | 0.84 | 0.85 | 0.68 |
| 13-15 | 0.01 | 0.20 | 0.58 | 0.85 | 0.86 | 0.66 |
| 15-17 | 0.01 | 0.17 | 0.49 | 0.79 | 0.83 | 0.70 |
| 17-18 | 0.00 | 0.02 | 0.11 | 0.36 | 0.59 | 0.66 |
| 18-19 | 0.00 | 0.00 | 0.04 | 0.21 | 0.35 | 0.32 |
| 19-20 | 0.00 | 0.00 | 0.01 | 0.07 | 0.12 | 0.10 |
| >20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

The same for events significant in Gaia alone (isolated, 4 event visits, shuffle test):

| G | 20 d | 50 d | 100 d | 200 d | 400 d | 800 d |
|---|---|---|---|---|---|---|
| <13 | 0.00 | 0.00 | 0.04 | 0.46 | 0.78 | 0.63 |
| 13-15 | 0.00 | 0.00 | 0.05 | 0.46 | 0.75 | 0.58 |
| 15-17 | 0.00 | 0.00 | 0.04 | 0.44 | 0.73 | 0.63 |
| 17-18 | 0.00 | 0.00 | 0.02 | 0.29 | 0.55 | 0.62 |
| 18-19 | 0.00 | 0.00 | 0.01 | 0.19 | 0.35 | 0.31 |
| 19-20 | 0.00 | 0.00 | 0.00 | 0.07 | 0.12 | 0.10 |
| >20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Null row (30% of the light remaining, which must not be found): found in 1.0% of 1,646,431 trials; worst brightness bin 2.8% (failure F7 happened; all of it is tier H).

## 5. The rate (`work/rate.json`, `work/rate_cells.csv`)

Closed dark events significant in Gaia alone, whole sky, July 2014 to January 2020. Events the outside surveys could not judge count as 0.838 of an event, the share confirmed among those judged (31 of 37). Durations of 50 to 800 days are weighted equally per logarithmic step; the efficiency is close to zero at 50 and 100 days, so events there are assumed, not counted. The same events over the 200-800-day steps alone give a rate about 1.6 times lower (see docs/papers/rnaas_h0028).

| stars | kind | events | weighted | per star per year | 90% interval |
|---|---|---|---|---|---|
| G < 17 | all classes | 13 | 11.86 | 6.3 × 10^-8 | 3.7 × 10^-8 to 1.0 × 10^-7 |
| G < 17 | unexplained | 1 | 1.0 | 5.3 × 10^-9 | 2.7 × 10^-10 to 2.5 × 10^-8 |
| G < 17 | R CrB or DY Per | 4 | 3.51 | 1.9 × 10^-8 | 6.3 × 10^-9 to 4.2 × 10^-8 |
| G < 17 | cataclysmic variable | 5 | 4.68 | 2.5 × 10^-8 | 9.7 × 10^-9 to 5.2 × 10^-8 |
| G < 17 | main-sequence dipper, published (Tzanidakis et al. 2025) | 1 | 1.0 | 5.3 × 10^-9 | 2.7 × 10^-10 to 2.5 × 10^-8 |
| G < 17 | young star | 2 | 1.68 | 8.8 × 10^-9 | 1.6 × 10^-9 to 2.8 × 10^-8 |
| G 17 to 19 | all classes | 2 | 2.0 | 1.1 × 10^-8 | 1.9 × 10^-9 to 3.3 × 10^-8 |
| G 17 to 19 | unexplained | 0 | 0.0 | 0 | 0 to 1.0 × 10^-8 |
| G 17 to 19 | cataclysmic variable | 2 | 2.0 | 1.1 × 10^-8 | 1.9 × 10^-9 to 3.3 × 10^-8 |

From events that ZTF judged (March 2018 on, declination above −31°), with ZTF's chance of judging measured on the planted events:

| stars | kind | events | per star per year | 90% interval |
|---|---|---|---|---|
| G < 17 | all classes | 1 | 5.1 × 10^-8 | 2.6 × 10^-9 to 2.4 × 10^-7 |
| G < 17 | unexplained | 0 | 0 | below 1.2 × 10^-7 |
| G < 17 | cataclysmic variable | 1 | 5.1 × 10^-8 | 2.6 × 10^-9 to 2.4 × 10^-7 |
| G 17 to 18 | all classes | 0 | 0 | below 2.8 × 10^-7 |
| G 17 to 18 | unexplained | 0 | 0 | below 2.8 × 10^-7 |
| G < 18 | all classes | 1 | 3.6 × 10^-8 | 1.8 × 10^-9 to 1.7 × 10^-7 |
| G < 18 | unexplained | 0 | 0 | below 8.3 × 10^-8 |
| G < 18 | cataclysmic variable | 1 | 3.6 × 10^-8 | 1.8 × 10^-9 to 1.7 × 10^-7 |


## 6. The critic (`work/kills.jsonl`)

57 events reviewed: 42 survives, 9 kill, 6 survives_reclassify.

- **1870766846523805952** (kill): The ZTF 'confirmation' is three missing nights and nothing else, and missing is this star's normal state in ZTF. In the graded band (zg, field 688:57) the star has a point on only 217 of 594 nights on which its 30 comparison stars were measured (37%); outside the window the rate is 0.367 (n=591), so 0 of 3 in the window has probability 0.63^3 = 0.25 by chance. The same thing continued after the event ended: Gaia has…
- **2082534881979041280** (survives, reclassify): The event is real and well measured outside Gaia: ZTF has the star 2.2-4.9 mag down in g (deepest +4.88 on 58207) and 1.8-4.3 mag down in r on every one of ~25 nights from 58207 to 58299, in two fields each, back to normal by 58311-58326; same object (0.03-0.11 arcsec, no neighbour within 8 arcsec, nearest Gaia source 8.4 arcsec at G=18.0). Gaia's dark transits (58155.5: 0.040, 0.038; 58196.6: 0.020, 0.024; 58257.8:…
- **4510405299420128128** (survives, reclassify): The fade is real: ZTF follows it down continuously in r (field 539:61, 0.10 arcsec from the Gaia position) from +0.5 mag on 58663 to +2.5 by 58688 and +3.2 to +3.5 on 58697-58749, about 80 measured faint r points before and inside the window, plus g at +3.3 to +4.2 (58727-58779); the registered verdict counts only 2 faint + 16 missing in g but the r detections make it solid. Detection rate outside the window is 0.91-…
- **5392305812066120960** (survives, reclassify): Real and strong in Gaia alone: a smooth decline (0.85 at 57229, 0.64 at 57294-57299, 0.41 at 57344, 0.33 at 57397), then 15 transits at 0.8-4% of normal from 57438 to 57833, recovery through 0.22 (57945), 0.36 (57987), 0.63 (58044) to normal at 58095. ATLAS forced photometry at the position (no Gaia source within 5 arcsec) agrees: 390-540 uJy in o on 57404-57405 (baseline 1784), then flux consistent with zero on 6 ni…
- **1869182106677024640** (kill): There is no event here; this is a dwarf nova (VSX: MASTER OT J205355.86+341410.0, type UG) seen between outbursts. (1) The ZTF confirmation is void. In the graded band (zg 688:43) the star is detected on 9 of 50 good nights in the window (18%) and on 20% of 540 good nights outside it: the 41 'missing' nights are its normal detection rate (binomial p = 0.63). ZTF never measured it faint in the window: 0 faint points,…
- **4070441150505142784** (kill): Killed as an outside-confirmed event, not as a brightness change. The star is a Mira (IRC -20394 = NSV 24014; Gaia LPV, VSX M) and Gaia shows its pulsation: minima at 57105-57129 (0.09-0.11), 57645 (0.13), 58156-58205 (0.05-0.06) and 58530-58767 (0.04-0.09), maxima near 57787 (1.6) and 58350, period roughly 520-550 days. The catalogued 'event' is the fourth consecutive minimum of a periodic star, so it is a repeater…
- **4158857793840748032** (survives, reclassify): Real, and not unexplained: a young star in a long deep fade. Gaia: 0.166 on the first transit (56915), 0.052-0.085 on six visits from 57076 to 57325, then a slow climb 0.45 (57452), 0.54, 0.80 (57648), 0.94 (57699), 1.0 from 57827 to 58349; then it fades again to 0.85 (58528), 0.72 (58548) and is still at 0.85-0.90 when DR4 ends. Redder when fainter (BP/RP flux colour 1.70 normal, 1.95-2.0 at 0.72-0.80). ATLAS, clean…
- **6111807250404250112** (survives, reclassify): Real, and it looks like a cataclysmic variable in a low state, not an unexplained star. Gaia: flickers by up to 30% inside single visits in its high state (0.68 and 1.00 on 57607; 0.80-1.06 on 57729), fades 0.75 (57827), 0.68 (57953), 0.26 (57988), then 0.04-0.10 on six visits from 58007 to 58277, 0.17-0.22 (58291-58330), 0.53 (58368), 0.76 (58381), 1.03 (58476). Two earlier short drops (0.35 on 56898, 0.52 on 57047)…
- **4056131758348838144** (kill): Not an event: two bad Gaia transits beside a star 7.5 times brighter, 'confirmed' by ATLAS photometry that is pure noise. Gaia: the star has a G=15.27 neighbour 1.24 arcsec away (the Gaia sources within 2 arcsec carry 7.5 times its flux, within 5 arcsec 8.9 times; 37 sources within 10 arcsec; l=359.2 b=-2.3). The whole event is two transits: 58019.812 at 0.0098 of normal, and 58343.877 at 0.077; the next transit, 583…
- **2928433466932925568** (kill): This star did not go dark. It is V435 CMa, the classical nova Nova CMa 2018, and the 'event' is the star before it erupted. Gaia: 61-85 e/s on 57382, 57387, 57924, 57930 (G about 21), 127 e/s on 58200.93, then 1,048,511 e/s on 58233.16 (341.85 times the 'normal' level: the nova near maximum), 371 e/s on 58355 (0.12), 1018-1110 (58370), 2386 (58408), 3100-3400 on 58441-58538, fading to 0.77 by 58817. The search's 'nor…
- **4062270988769495552** (survives, reclassify): Real and deep, and 'long-period variable' undersells it: this looks like an R CrB star that nobody has listed. Gaia: 1.0-1.36 (56911-57319), a shelf at 0.47-0.60 (57455-57693), then 0.008-0.011 on three visits (57830, 57981, 58061), 0.18 (58206), a second shelf at 0.44-0.49 (58344-58395), 0.74-1.03 (58531-58769). Redder as it fades (BP/RP colour 1.95 at 1.3, 2.2-2.4 at 0.45-0.6). A drop of 5 mag for at least 231 days…
- **4122848440120425600** (kill): A catalogued Mira at the bottom of its cycle. This is OGLE-BLG-LPV-237281 (IRAS 17194-1809; SIMBAD Mi*), VSX type M, period 775.8 days, I-band amplitude 4.09 mag. Gaia shows the cycle twice: maxima at 1.65-1.88 (56911-56945), 1.39 (57827) and 1.59 (58578); minima at 0.04-0.06 (57451-57604, the catalogued event) and 0.08-0.09 (58344-58396); the two minima are about 800-850 days apart. A star that swings between 1.9 an…
- **6243287920310099968** (kill): This kills the ATLAS confirmation, not the Gaia event. The Gaia fade is real as far as Gaia goes: a disc-bearing M star in Upper Sco (parallax 6.69 mas; AllWISE W1=10.77, W2=10.26, W3=9.02, W4=6.56; VSX and VarWISE: YSO) at 0.41-0.59 (57074-57120), 0.05-0.26 (57215-57449), 0.026-0.033 on 57588-57775, 0.06 (57825), 1.08 (57963), 20 deep transits. But the catalogue admits an event only if a survey outside Gaia shows th…
- **4323325938600482176** (kill): This star did not go dark; it brightened and stayed bright. It is Gaia17bpi, a published FU Orionis outburst (Hillenbrand et al. 2018, ApJ 869, 146; 49 papers in SIMBAD, VSX type FUOR). Gaia: 0.02-0.04 on its only transits before the outburst (57281, 57382), then 0.15 (57825), 0.25-0.33 (57925-57930), 0.39-0.57 (57982-58086), 0.76-0.81 (58202-58256), 1.0 from 58356 and 0.7-1.4 to the end. The 'normal level' is the ou…
- **50121894684550400** (kill): A catalogued carbon Mira doing what it has done for fifteen years. This is MLS 100905:040110+182808 (IRAS 03582+1819; SIMBAD C*), VSX type M, period 510 d, range 13.7 to 19.0 mag. ZTF r since 2018: 16.9 (58290-58530), 20.9 (58710, the catalogued event), 19.0 (59100), 14.2 (59460), 16.2 (59670), 13.4 (59940), 17.0 (60270), 20.6 (60690), 18.4 (60960): a range of 7.5 mag, with a second minimum as deep as the event six y…

2 confirmed events were removed from the catalogue by a kill.
