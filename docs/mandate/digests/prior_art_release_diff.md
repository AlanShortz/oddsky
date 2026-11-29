> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Prior-art check: Gaia release-to-release mean-G differences as coarse photometric epochs

Date of check: 2026-11-28. Method: web search plus direct reads of arXiv abstracts / full texts (ar5iv, PDF text extraction).
Tags used below: **[read]** = I read the abstract or the relevant passage myself in this session; **[search]** = only seen in a search-engine summary, not opened; **[unverified]** = from background knowledge or inference, not confirmed today.

Limits of this check: no ADS full-text query was possible (no API access), A&A HTML pages returned 403, and the ESA archive documentation pages (dr2_neighbourhood data model, EDR3 validation sect. 8.6 "Time series and variability") returned only a stub. A negative search result is not proof of absence.

---

## 1. Verdict: NOVEL as a population-level method, with four partial precedents and one explicit official warning

No paper was found that uses G_DR3 - G_DR2 (or DR1 vs DR2) systematically as a two-epoch variability / secular-change measurement across a large sample, that combines it with the flux-error scatter proxy to split red from white variability, or that seals predictions for DR4. Roughly 15 differently phrased searches (variables, quasars / changing-look, YSOs / FUors, vanishing stars, R CrB, "photometric analog of proper motion anomaly", `dr2_neighbourhood magnitude_difference`, 2025-2026 arXiv) returned nothing of that kind.

What does exist, closest first:

1. **Inight et al. 2022 (MNRAS; arXiv:2109.14514), Appendix A "From Gaia DR2 to EDR3: improved precision and overall changes due to variability"** [read]. Compares DR2 and EDR3 G, BP, RP, parallax and HR-diagram positions for a set of nova-like cataclysmic variables (count not stated). Attributes small shifts to processing refinements and large shifts to real variability sampled over different windows: DR2 stops 23 May 2016, EDR3 is a weighted mean over 25 Jul 2014 - 28 May 2017. MV Lyr moves by about 1 mag in absolute magnitude because DR2 caught mostly a low state. This is exactly the physical idea, at the level of a handful of objects and as a caveat, not as a method. No general procedure, no calibration removal, no catalogue. **Must be cited as the precedent.** https://arxiv.org/abs/2109.14514

2. **Fabricius et al. 2021 (EDR3 catalogue validation; arXiv:2012.06242), Sect. 4.5.1** [read]. Compares DR2 and EDR3 mean G for 140,635 DR2 RR Lyrae. 2044 differ by more than 0.5 mag, EDR3 fainter; 908 of these are known galaxies misclassified as RR Lyrae, and a dedicated analysis shows the vast majority are extended objects. Conclusion: improved background determination in EDR3, i.e. a processing artefact, not variability. This is a direct warning that the large-|dG| tail is dominated by extended/blended sources. https://arxiv.org/abs/2012.06242

3. **Souchay, Mallet & Masson 2022 (Romanian Astron. J. 32, 95)** [read]. Computes G_EDR3 - G_DR2 for 396,972 LQAC-5 quasars: mean -0.02515 mag, standard deviation 0.142 mag (BP: +0.046 / 0.197; RP: +0.032 / 0.167 in the body text; the conclusion quotes slightly different means). They state explicitly that the differences "should absolutely not be" interpreted as brightness variability, only as calibration differences. So the per-source difference distribution has been published for quasars and the variability reading was explicitly declined (arguably wrongly: 0.14 mag is about what quasar variability plus faint-end noise would give, but they did not test that). https://www.astro.ro/~roaj/32_2/2022_02_02.pdf

4. **Maíz Apellániz & Weiler 2024 (arXiv:2407.21388; Highlights of Spanish Astrophysics; full paper "Weiler et al. in prep.")** [read]. "Differences between Gaia DR2 and Gaia EDR3 photometry: demonstration, consequences, and applications." Treats DR2+EDR3 G/BP/RP as a six-filter system with ten distinct passbands (G split at 13.00 in both releases; BP and RP split at 10.87 in DR2). The "applications" are SED information (Teff of OBA stars from EDR3-DR2 magnitude differences), **not** variability. Relevance: it establishes that G_EDR3 - G_DR2 is a real, SED-dependent colour term that depends on Teff and extinction separately, so a single BP-RP polynomial does not remove it. https://arxiv.org/abs/2407.21388

Official position against the approach: **Riello et al. 2021 (arXiv:2012.01916)** [read via ar5iv]. Sect. 2: the same source_id does not guarantee the same astrophysical source between releases; source-by-source DR2/EDR3 comparison is strongly discouraged in favour of statistical comparison of similarly selected samples. Sect. 9.5: cross-release comparisons "not recommended"; passband differences amount to a few percent and extended-vs-point-source differences reach 0.5 mag or more. Any paper on this idea has to answer that warning head-on. https://arxiv.org/abs/2012.01916

Astrometric analogue (exists, and is the natural framing): **Penoyre, Belokurov & Evans 2022, paper II (arXiv:2202.06963)** [read]. Uses DR2-to-eDR3 differences in proper motion, parallax and local UWE for the Gaia Catalogue of Nearby Stars, cross-matched through `dr2_neighbourhood`; 22,699 binary candidates within 100 pc. Paper I (arXiv:2111.10380) [read abstract] gives the simulations. Hipparcos-Gaia versions: Brandt 2021 HGCA (arXiv:2105.11662) [read abstract]; Kervella et al. 2022 (arXiv:2109.10912) [search]. No "photometric analogue of the proper-motion anomaly" paper was found.

Bottom line: the concept that release differences encode variability is known anecdotally (Inight+22) and the raw difference has been tabulated (Fabricius+21, Souchay+22), but nobody has calibrated it, quantified its noise floor, applied it to the whole catalogue, or used it for year-scale variability demographics. The novelty claim should be worded as "first systematic, calibrated use", not "first to notice".

---

## 2. Related work on mean-photometry variability proxies (all single-release)

| Paper | What it actually did | Status |
|---|---|---|
| Belokurov et al. 2017, arXiv:1611.04614 | Gaia DR1 variability from mean-flux statistics to select RR Lyrae around the Magellanic Clouds | [search] (abstract confirms DR1 variable detection; the flux-error statistic itself not read) |
| Deason et al. 2017, arXiv:1611.04600 | Same DR1 variability idea plus 2MASS/WISE to select Miras around the LMC | [read abstract] |
| Mowlavi et al. 2021, arXiv:2009.07746 | DR2 amplitude proxies in G/BP/RP from published uncertainties; 23,315,874 large-amplitude (>~0.2 mag) candidates, 5.5<G<19 | [read abstract] |
| Andrew, Swihart & Strader 2021, arXiv:2012.04006 | DR2 stars with G uncertainty too large for magnitude and n_obs; ~9.3 million candidates | [read abstract] |
| Guidry et al. 2021, arXiv:2012.00035 | DR2 excess-scatter proxy calibrated on white dwarfs, plus ZTF; 33/33 confirmed | [read abstract] |
| Barlow et al. 2022, arXiv:2112.11463 | ~1200 hot subdwarfs with inflated DR2 flux errors; >90% of 187 vary in TESS | [read abstract] |
| Maíz Apellániz et al. 2023, arXiv:2304.14249 | DR3 astrophysical dispersions s_G, s_BP, s_RP for 145,677,450 sources (G<=17), instrumental term modelled vs magnitude and colour, mapped over the CAMD | [read abstract] |
| Vioque et al. 2020, arXiv:2005.01727 | ML catalogue of Herbig Ae/Be and classical Be stars; uses "photometric variability" as a feature, proxy not named in the abstract | [read abstract] |
| Barlow & Kirby 2026, arXiv:2610.22804 | "Gaia in Technicolor I": variability tracks in the CMD from DR3 epoch photometry of ~11.7M sources; plans ML on DR4 | [read abstract] |
| Eyer 2024, arXiv:2412.02744 | Review of DR3 variables: ~10.5M variable sources, GAPS ~1.3M, 2.5M galaxies with spurious variability | [read abstract] |

Consequence for the idea: the "white" half (scatter from flux_error x sqrt(n_obs)) is thoroughly scooped; Maíz Apellániz+23 already maps it across the HR diagram. The new information is only the release difference, i.e. the low-frequency component. That is where the paper has to live.

Note on the scatter proxy: Riello+21 Eq. 5 gives the uncertainty on the inverse-variance weighted mean including intrinsic scatter between epochs [read]; Mowlavi+21 confirm the published uncertainty is computed from the standard deviation of the flux curve [search]. Exact archive-column wording not retrieved today.

---

## 3. Gaia DR4 (ESA Cosmos, pages last updated 14 Sep 2026)

- **Release date: 2 December 2026** (https://www.cosmos.esa.int/web/gaia/release) [read]. That is four days after this check. **Any sealed prediction has to be committed and timestamped before then.**
- **Observation interval: 25 July 2014 (10:30 UTC) to 20 January 2020 (22:00 UTC), 66 months** (https://www.cosmos.esa.int/web/gaia/dr4) [read]. Same start as DR2/DR3, so DR4 contains both earlier windows plus 32 further months.
- **`epoch_photometry`**: time series aggregated per field-of-view transit in G, BP and RP; DataLink product; about 121.8 billion rows, 7.2 TB [read].
- **`epoch_photometry_ccd`**: G band only at CCD-transit level, about 23 TB [read]. (The page text says both "CCD-transit level" and "FoV level" for this table; apparent typo on ESA's side.)
- **`crowded_field_epoch_photometry`**: about 662.6 million rows for sources in the special crowded-field processing [read]. `xp_epoch_crowding` gives BP/RP crowding per transit. Also epoch XP spectra and RVS epoch spectra.
- **Coverage "all sources"**: the content page as fetched does not state coverage in so many words. Search summaries of ESA text say photometric time series are available for all sources and that DR4 publishes all epoch data for all ~2.8 billion processed sources (about 2 billion in `gaia_source`) [search]. The 121.8 billion row count is consistent with all-source coverage (my inference). Confirm on release day.
- DR5: full 10.5 years, not before end of 2030 [read].

Grading implication: DR4 transits can be cut at the DR2 and DR3 end dates, but DR4 is a new reduction (new calibration, new crowding treatment), so the grade tests "is the brightness change real" and not "can we reproduce DR2". Pre-register the grading statistic as DR4-internal: mean of DR4 transits in months 22-34 minus mean in months 0-22.

---

## 4. Systematics that must be controlled, with published amplitudes

Signal size first (my arithmetic, [unverified]): because DR3 is a superset, F_DR3 - F_DR2 = w x (F_months22-34 - F_months0-22) with w about 12/34 = 0.35 for uniform sampling (per source, roughly 1 - n_obs,DR2/n_obs,DR3, modulo different transit filtering). For a linear trend the two mean epochs are only about 0.5 yr apart, so dG is about 0.5 x slope. A 6 mmag/yr fader gives about 3 mmag; a 100 mmag/yr trend gives about 50 mmag.

1. **Different passbands (SED-dependent, not just colour)**. Riello+21 Sect. 9.5: a few percent. Maíz Apellániz & Weiler 2024: separate G passbands above/below G=13 in both releases, EDR3 bluer than DR2 (less ice contamination on average); G zero points differ by 5-8 mmag between releases; the difference depends on Teff and extinction separately. Calibrate dG on (G, BP-RP, and ideally extinction or a second colour), not a single colour polynomial.
2. **DR2 G magnitude term and discontinuities**. DR2 had a magnitude-dependent G trend (up to ~10 mmag or more per a follow-up, arXiv:2101.07409 [search]; ~3.5 mmag/mag is the figure usually quoted [unverified]) and jumps at G = 13 (2D to 1D window transition, flux loss) and G = 16 (window-class calibration not converged) (Riello+21 Sect. 4.6) [read]. EDR3: no trend above 1 mmag/mag; residual steps at G ~10.8 and 13 of about 0.5 and 1 mmag (Fabricius+21 Sect. 4.4.1) [read]. So the calibration offset is discontinuous in G at 10.87, 13, 16: bin, do not fit a smooth function across them. A star whose magnitude straddles a boundary is a false-positive generator.
3. **Sky-position pattern**. Full-sky map of mean G_EDR3 - G_DR2 is "generally a couple of hundredths of a magnitude" with specific areas larger; interpreted as mostly DR2 errors (Fabricius+21 Sect. 4.4.3) [read]. DR2 had scan-pattern (great-circle) artefacts, removed in EDR3 (Riello+21 Sect. 5). Needs a HEALPix-level correction at a resolution matched to the scanning pattern, per magnitude bin.
4. **Background and extended sources**. DR2 background maps were much coarser; EDR3 adds a local estimate. Residual background of [-0.5, 1.0] e-/s/sample is mmag-level at G=15 and up to ~0.2 mag at G=19 (Riello+21 Table 1) [read]. Extended sources shift by 0.5 mag or more (the 2044 "RR Lyrae"). Faint end (G > 18-19) and anything non-point-like will be dominated by this.
5. **Crowding / blends**. Not corrected in EDR3 (planned for DR4). M4 vs HST: G residuals 0.025-0.03 mag, trending with faintness and flux excess (Fabricius+21 Sect. 4.7.1) [read]. Blending depends on scan angle, and DR2 and DR3 have different scan-angle distributions, so a blended constant star can show a nonzero dG. Cut on neighbours within ~2-4 arcsec, `phot_bp_rp_excess_factor` (corrected C*), `ipd_frac_multi_peak`, `ruwe`.
6. **Cross-match / identity**. Source IDs changed for a large fraction of sources (search summary says ~40%, mostly bright [search]); merges and splits of close pairs change the flux. Penoyre+22 found choosing the neighbour by magnitude difference picks implausible matches; they used smallest separation, then required separation < 100 mas and |dG| < 1 mag, and a single EDR3 source within 4 arcsec [read]. Note the |dG| < 1 cut would remove the most interesting faders; treat that tail separately with image checks.
7. **Outlier rejection and weighting differ between releases**. DR2 outlier rejection was "non optimal for variable sources": RR Lyrae WY Scl has intensity-averaged G = 13.04 but phot_g_mean_mag = 15.25 in DR2 (DR2 validation, arXiv:1804.09375) [search]. So for large-amplitude short-period variables, dG can be a processing difference, not a time-window difference. Also the mean is an inverse-variance weighted flux mean, which is not the time average for a variable source [unverified reasoning]. The white-noise proxy is needed as a veto, not only as a second axis: high scatter plus large dG is ambiguous.
8. **Sampling noise from short-timescale variability**. A purely white variable with scatter s gives dG noise of about s x sqrt(1/n_DR2 - 1/n_DR3); periodic variables with poor phase coverage in DR2 give more. The red/white separation must compare dG against this expectation per source, using n_obs from both releases.
9. **EDR3-specific G corrections**. 6-parameter-solution sources need the Riello G correction, of order 0.01 mag (Fabricius+21 Sect. 4.1) [read]; DR3 `gaia_source` already has it applied while EDR3 does not [unverified]: be explicit about which table is used. Bright blue stars (G < 13, BP-RP < -0.1) carry a 5 mmag/mag trend (Riello+21 Sect. 8.4) [read]. G < 8 needs the saturation correction (Riello+21 App. C.1) and DR2 saturation was worse; exclude G < 8, probably G < 10.9.
10. **Time-variable instrument state**. Contamination (ice) and decontamination epochs fall differently in the two windows; this is absorbed in the calibrations but is the physical reason the passbands differ, and it may leave colour-dependent residuals correlated with scan history [unverified].
11. **Regression to the mean / selection**. Selecting the extreme tail of dG selects extreme calibration errors. The null distribution has to be measured, not assumed Gaussian.

Best available null and truth sets (all inside Gaia, so no passband transfer):
- **GAPS**: DR3 epoch photometry for all 1,257,319 sources in a 5.5 deg cone on Andromeda, variable or not [search, consistent with Eyer 2024 abstract]. Recompute months 0-22 vs 0-34 means from DR3 epochs and compare with the catalogue dG: this isolates the pure reprocessing term from the real time-window term for an unbiased sample.
- **DR3 variables with epoch photometry**: 11,754,237 sources [search]. Same test for known variables, including the GLEAN AGN sample (872,228 [search]).
- Limitation: DR3 epochs are in the DR3 calibration, so they test the time-window half of the model; the DR2-processing half is only testable statistically.

---

## 5. Positive-control populations (2014.6 - 2017.4)

| Control | Expected signal | Usable? | Source / status |
|---|---|---|---|
| MV Lyr and other VY Scl / nova-like CVs | ~1 mag state changes; MV Lyr already shown to shift between DR2 and EDR3 | Yes, the demonstrated case | Inight+22 [read] |
| Quasars / AGN | Red-noise, ~0.1-0.2 mag on year scales; dG scatter 0.14 mag measured | Yes, statistical red-noise control; faint, so background systematics compete | Souchay+22 [read]; changing-look samples from Gaia Alerts (arXiv:2601.14932) and DR3 bimodality (arXiv:2610.16982) [search] |
| FUor Gaia17bpi | ~3.5 mag optical rise; outburst onset modelled Oct-Dec 2014, plateau mid/late 2018 | Yes if it has both DR2 and DR3 entries (faint in quiescence; check) | Hillenbrand+18, arXiv:1812.06640 [read abstract] |
| Gaia18cjb (FUor/EXor hybrid) | ~4.6 mag G rise from Feb 2015 to May 2020 | Yes, rise spans the whole window | arXiv:2403.08698 [search] |
| Gaia18dvy | >~4 mag rise, but in 2018-2019 | No: after the DR3 window. Useful only as a DR4-era object | Szegedi-Elek+20, arXiv:2005.11537 [read abstract] |
| R CrB stars | Multi-mag dust declines and recoveries; R CrB itself in a ~12-year decline from 2007 | Yes for class; individual states in 2014-17 must be checked against AAVSO. Chromatic-PSF astrometry issues noted for the class | Crawford+ 2024, arXiv:2412.16393 [search] |
| Boyajian's star (KIC 8462852) | 6.3 +/- 1.4 mmag/yr fading from 2015, 1.5% total; Kepler: 0.341 +/- 0.041 %/yr then >2% in 200 d | Marginal: predicts dG of only ~3 mmag, at the systematic floor. A sensitivity benchmark, not a control | Simon+18, arXiv:1708.07822 [read abstract]; Montet & Simon 2016, arXiv:1608.01316 [search] |
| Long secondary periods in red giants | 200-1500 d, V amplitude up to ~1 mag, in ~30% of SRVs/OSARGs | Yes, numerous; but periodic on the window timescale, so sign of dG depends on phase. Good for amplitude statistics | Soszyński+ 2014/2021, arXiv:1404.4390, 2103.12748 [search] |
| Classical Be stars (disc build-up / dissipation) | Tenths of a mag over months to years; omega CMa ~0.5 mag V cycles; dissipation ~2x slower than build-up | Yes for LMC/SMC and Galactic Be at G > 11; the famous bright ones are saturated | Labadie-Bartz+ 2017, arXiv:1708.02594; Magellanic Cloud demographics arXiv:2505.08714 [search] |
| Activity cycles of FGK dwarfs | ~10% of 4000 Kepler Sun-like stars show long-term FFI variability; Sun ~0.4 mmag in Stromgren b+y | Not individually: mmag or sub-mmag per year, below the floor. Only a stacked test (dG variance vs rotation/activity proxy) is conceivable | Montet, Tovar & Foreman-Mackey 2017, arXiv:1705.07928 [read abstract; amplitudes not in abstract]; Radick/Lockwood programme [search] |
| YSOs generally | DR3 classifies 79,375 YSOs with light curves; dippers, long-term accretion changes | Yes, as a class with DR3 epochs for truth | Mas et al. 2025/26, arXiv:2503.23530 [search] |
| Negative control | Red clump stars: s_G peaks at <= 1 mmag | Use to measure the null width of calibrated dG | Maíz Apellániz+23 [read abstract] |

---

## 6. Recommendations

- Frame it as the photometric counterpart of Penoyre+22's DR2-eDR3 astrometric differences, cite Inight+22 as the anecdotal precedent, and address Riello+21's "do not compare source by source" explicitly with the GAPS null test.
- Realistic floor after calibration is probably 5-10 mmag per source for clean 13 < G < 17 point sources [my estimate, unverified]; this is a search for >~20 mmag/yr trends individually, and a statistical probe below that.
- The "variability across the HR diagram" map is partly occupied by Maíz Apellániz+23 (white component). The new product is the ratio of year-scale to short-scale power.
- DR4 lands 2 Dec 2026. Seal the predictions (hash plus public timestamp) before that date, with the grading statistic defined on DR4 epochs.
