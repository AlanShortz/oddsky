> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Public astronomical archive status — verified 2026-11-28

Method: every claim below was fetched on 2026-11-28 (UTC evening; some server timestamps read 2026-11-29 UTC) from the URL next to it, or tested live with an anonymous `curl` against the endpoint. Nothing here is from memory.

Legend:
- **[page]** = read from the official page at the URL.
- **[live]** = I ran an anonymous request against the endpoint and it answered as described.
- **[search]** = seen only in a web-search snippet, official page not fetched. Treat as a lead, not a fact.
- **COULD NOT VERIFY** = page failed to load or did not state it. Not guessed.
- **[inference]** = my arithmetic or reading, not a statement on the page.

---

## 0. Things that change this week's plan

1. **The Gaia ESA Archive is offline right now.** It went down 25 Nov 2026 12:00 CET and reopens 2 Dec 2026 12:00 CET with DR4. [page] https://www.cosmos.esa.int/web/gaia/news (item 2026-10-08). [live] `https://gea.esac.esa.int/archive/` and `https://gea.esac.esa.int/tap-server/tap/availability` both return "The Gaia Science Archive is temporarily unavailable due to preparations for DR4."
   - Gaia DR3 is still queryable without an account at partner mirrors: ARI `https://gaia.ari.uni-heidelberg.de/tap` (table `gaiadr3.gaia_source`) [live], GAVO `https://dc.g-vo.org/tap` (`gaia.dr3lite`) [live], AIP `https://gaia.aip.de/tap` (availability 200) [live], NOIRLab Data Lab `https://datalab.noirlab.edu/tap` (schema `gaia_dr3`) [live].
   - VizieR TAP (`https://tapvizier.cds.unistra.fr/TAPVizieR/tap`) returned no data to my test query within the timeout. COULD NOT VERIFY it is up.
2. **Gaia DR4 is 2 Dec 2026, ~12:00 CET** (confirmed, see section 1). Epoch products are served by DataLink, not ADQL, and total ~400 TB.
3. **IRSA TAP on the NEOWISE single-exposure table is slow.** A 5-arcsec cone on `neowiser_p1bs_psd` took 91 s and returned 313 rows [live]. Budget for that, or use the Parquet on S3.
4. **Rubin: nothing but alerts, Solar System data and simulated DP0 is open to non-data-rights holders.** DP1 and Early DP2 are proprietary for 2 years after release. (Section 2.)
5. **New since mid-2026 and public:** Euclid DR1-Foundation (12 Nov 2026), SPHEREx DR1 (Nov 2026), eROSITA-DE DR2 (31 Jul 2026), SDSS DR20 (30 Jul 2026), HSC v4 (30 Jun 2026), CSC 2.2 (Oct 2026), 5XMM-DR15 (XSA v18.0, 8 Jun 2026), LAMOST DR12 v2.0 (11 Sep 2026), PS1 DR2 on VO-TAP (29 Sep 2026). (Section 11.)

---

## 1. Gaia

### (a) Latest public release
- Gaia DR3 (13 June 2022) plus the Focused Product Release of 10 October 2023 remain the latest until 2 Dec. [page] https://www.cosmos.esa.int/web/gaia/release
- General rule stated by ESA: "individual epoch observations and transits will be released only with the final catalogue", with subsets alongside variable-star solutions. [page] https://www.cosmos.esa.int/web/gaia/release  (DR4 nevertheless lists full epoch products, below.)

### (b) DR4: official date and contents
- **Date: "Gaia DR4 (based on 66 months of data) 2 December 2026".** [page] https://www.cosmos.esa.int/web/gaia/release
- "Coming up: 2 December 2026 at ~12:00 CET." [page] https://www.cosmos.esa.int/web/gaia/data-release-4
- Announced 7 May 2026; "first principal data release", first 5.5 years of observations. [page] https://www.cosmos.esa.int/web/gaia/news
- The Italian DR4 event programme lists "12:00 Gaia DR4 archive opening"; ESA public event in Madrid 14:45–16:30 CET. [page] https://www.cosmos.esa.int/web/gaia/dr4-events
- **Baseline: 66 months, 25 July 2014 to 20 January 2020.** Reference epoch J2017.5, ICRS aligned to Gaia-CRF4, times in TCB. [page] https://www.cosmos.esa.int/web/gaia/dr4
- **Volume: about 400 TB, mostly epoch-level; DR3 was about 10 TB.** ~2.8 billion processed sources. [page] https://www.cosmos.esa.int/web/gaia/dr4
- DR5: "not before the end of 2030", based on the full 10.5 years. [page] https://www.cosmos.esa.int/web/gaia/release

### DR4 table list (from the contents page, last updated 14 Sep 2026; "content may change")
Source: [page] https://www.cosmos.esa.int/web/gaia/dr4 . "TAP" = ADQL-queryable in the archive; "DL" = DataLink per-source product.

Main catalogue (TAP):

| Table | Rows | Size |
|---|---|---|
| gaia_source | 2,000,033,276 | 586 GB |
| all_source_astrometry | 2,793,009,568 | 610 GB |
| all_source_photometry | 2,793,009,568 | 755 GB |
| all_source_flags | 2,793,009,568 | 44 GB |
| all_source_rvs | 312,247,580 | 28 GB |
| spurious_signal (new) | 1,984,198,752 | 182 GB |
| dr3_neighbourhood | 2,448,832,159 | 29 GB |
| optical_pair | 10,487,303 | 207 MB |

Epoch / time-series products:

| Table | Records | Size | Access |
|---|---|---|---|
| epoch_astrometry | 129,625,750,708 | 62 TB | DL |
| epoch_image | 129,754,155,338 | 113 TB | DL |
| epoch_photometry | 121,845,163,512 | 7.2 TB | DL |
| epoch_photometry_ccd | 121,845,163,512 | 23 TB | DL |
| xp_epoch_spectrum | 121,070,897,406 | 119 TB | DL |
| xp_epoch_crowding | 62,849,341,218 | 1.1 TB | DL |
| rvs_epoch_spectrum | 6,910,785,949 | 49 TB | DL |
| rvs_epoch_parameters_single | 6,910,423,894 | 323 GB | DL |
| rvs_epoch_parameters_double | 787,312 | 128 MB | DL |
| rvs_transit_description | 9,020,054,046 | 175 GB | TAP |
| vari_epoch_flags | 22,216,717,970 | 158 GB | DL |
| nss_epoch_flags | 2,677,248,510 | 20 GB | DL |
| onboard_detection_af_xp | 154,760,472,468 | 1.9 TB | TAP |
| onboard_detection_rvs | 10,069,932,438 | 141 GB | TAP |
| sso_observation | 60,542,356 | 13 GB | TAP |
| sso_xp_epoch_spectrum | 8,656,146 | 6.9 GB | DL |
| grav_lens_observation | 329,166,843 | 20 GB | TAP |
| crowded_field_epoch_astrometry / _photometry | 662,551,394 each | 46 GB / 15 GB | DL |
| ap_rvs_epoch / ap_xp_epoch | 363,457 / 355,690 | 165 MB / 28 MB | TAP |

Mean spectra: xp_continuous_mean_spectrum 1,824,229,813 (22 TB, DL); xp_summary 1,824,229,813 (55 GB); rvs_mean_spectrum 250,022,127 (1.8 TB, DL).

Non-single stars: nss_two_body_orbit 5,901,111; nss_acceleration_astro 3,365,947; nss_resolved_pair 22,829,105; nss_multiplicity 229,083,823; nss_multiple_orbits 16,681; nss_masses 4,323,300; nss_non_linear_spectro 79,653; nss_vim_fl 3,775; plus `_supp` variants; rvs_two_body_orbit 638,966.

Variability: vari_summary 403,061,676; vari_classifier_result 315,099,329; vari_unsupervised 101,836,005; vari_rotation_modulation 18,237,848; vari_short_timescale 8,386,659; vari_long_period_variable 4,437,454; vari_eclipsing_binary 2,392,500; vari_agn 1,966,371; vari_rrlyrae 246,380; vari_yso 218,341; vari_flaring_star 89,355; vari_cepheid 19,339; vari_compact_companion 6,224; vari_microlensing 1,360; vari_planetary_transit 1,007; vari_pms_oscillator 323; vari_rad_vel_statistics 15,249,549.

Astrophysical parameters: ap_class 1,791,382,242; ap_xp 999,939,280; ap_xp_supp 998,978,501 (643 GB); ap_rvs / ap_chem 35,825,564; ap_emission 42,249,078; ap_hot 13,045,699; mcmc_samples_gsp_phot 998,981,564 (9.3 TB, DL).

Other: science_alerts 10,856; sso_alerts 22,476; sso_source 436,551; qso_candidates 5,370,820; galaxy_candidates 8,120,093; gaia_crf4 4,196,349; crowded_field_source 19,719,087; gaia_source_environment 217,242,690; commanded_scan_law 17,327,341; gaia_gap 30,162; bam_observation 14,611,182 (2.3 TB); simulations (gaia_source_simulation, gum_mw, gum_galaxy, gum_qso, gum_sn).

Performance-verification tables (22, TAP): bh_two_body_orbit, gaia_exoplanet_candidates, rv_combined_orbital_solutions, nearest_stars_dynamics, resolved_pair_orbit, gbms*, lmc_smc_members, m31_m33_members, asteroid tables, and three NSS alternative-validation tables. `cluster_members`, `cluster_means` and `epoch_photometry_time_delays` are marked "expected 2027". [page] https://www.cosmos.esa.int/web/gaia/dr4

Per-product magnitude limits: not stated on the contents page. COULD NOT VERIFY.

### Released early (verified)
- **Draft DR4 data model**, dated 2026-06-26: `https://anonftp.cosmos.esa.int/pub/GAIA_PUBLIC_DATA/Gaia_DR4/dr4-prerelease/gaia-dr4-prerelease-draft-data-model_2026-06-26.zip`. [page] https://www.cosmos.esa.int/web/gaia/dr4
- **Pre-release of epoch astrometry for 12 sources** (June 2026), including Gaia BH3 (4318465066420528000), Gaia-4 (1457486023639239296), HD 114762; file `gaia-dr4-prerelease-epoch-astrometry_2026-06-26.zip` in the same anonftp directory. [page] https://www.cosmos.esa.int/web/gaia/dr4-prerelease
- Tools: `https://github.com/esa/gaia-supdate`, `https://github.com/esa/gaia-jupyter-notebooks/tree/main/data-release-4-tutorials`, `https://github.com/esa/gaia-bhthree/tree/gaia-dr4-prerelease`. [page] https://www.cosmos.esa.int/web/gaia/dr4-prerelease , https://www.cosmos.esa.int/web/gaia/dr4-software-tools
- Earlier pre-release paper: Gaia BH3 (A&A 686, L2, 2024). About 90 DR4 papers are listed; most have no link yet. [page] https://www.cosmos.esa.int/web/gaia/dr4-papers
- No new Focused Product Release after 10 Oct 2023 is listed. [page] https://www.cosmos.esa.int/web/gaia/release

### (c) Access on day one
- Gaia ESA Archive (`https://gea.esac.esa.int/archive/`, TAP at `https://gea.esac.esa.int/tap-server/tap`) via ADQL/TAP plus DataLink for epoch-type products; partner centres CDS, ASDC, ARI, AIP, Flatiron "will serve all or part of the data". [page] https://www.cosmos.esa.int/web/gaia/dr4 , https://www.cosmos.esa.int/web/gaia/data-release-4
- Python: `astroquery.gaia`. [page] https://www.cosmos.esa.int/web/gaia/data-release-4
- **Breaking archive changes (14 Oct 2026):** DataLink structures RAW and INDIVIDUAL renamed `DATAMODEL_GAIA` and `DATAMODEL_STANDARD`; max 5 parallel jobs per user, queue of 50, extra jobs rejected; query time-outs, max rows and max sources per DataLink request changed (numbers are in the archive user guide, which is offline until 2 Dec). [page] https://www.cosmos.esa.int/web/gaia/news
- Bulk download of DR4 (CDN directory): not described on the DR4 contents page. A 2025-12-17 news item reportedly mentions bulk download but I could not read its text. COULD NOT VERIFY.
- Which partner centre will hold epoch data on day one: COULD NOT VERIFY.

### (d) Limits / policy
- Epoch products are DataLink-only, so "all light curves where X" means: select source_ids by ADQL, then fetch in batches. 7.2 TB of epoch photometry does not fit a laptop; per-source pulls do.
- Use requires ESA citation and acknowledgement text. [page] https://www.cosmos.esa.int/web/gaia/dr4-prerelease
- "The final, detailed release contents will be decided on only after completion of the validation work." [page] https://www.cosmos.esa.int/web/gaia/release

### (e) Volume
~400 TB total; gaia_source 586 GB. [page] https://www.cosmos.esa.int/web/gaia/dr4

---

## 2. Rubin Observatory / LSST

Sources: Early Science page, last updated 19 Nov 2026 [page] https://rubinobservatory.org/for-scientists/resources/early-science ; recent releases [page] https://rubinobservatory.org/for-scientists/data-products/recent-data-releases ; data policy [page] https://rubinobservatory.org/for-scientists/data-policy ; https://dp1.lsst.io/ ; https://dp2.lsst.io/

| Product | Status | Who can use it |
|---|---|---|
| DP0 (0.2, 0.3), simulated | Available | Public, shareable with non-rights-holders |
| DP1 | Released 30 June 2025. LSSTComCam, seven ~1 deg² fields, data 24 Oct – 11 Dec 2024 | "proprietary (until 2 years after release)"; RSP account needs data rights. World-public about 30 June 2027 [inference] |
| Early DP2 (EDP2) | "Available now (released July 27 2026)". LSSTCam Apr 2025 – Jan 2026; deep coadds + all catalogs; coadds ~3000 deg², single-epoch catalogs ~15,000 deg² | Proprietary 2 years; data-rights holders only |
| DP2 complete | Target "Dec 15 2026" (adds visit and difference images) | Same |
| Prompt Products Database (PPDB) | Target "Nov 30 2026" | Data policy says PPDB contents are public |
| Prompt images / direct source catalog | Target Jan–Mar 2027; 80-hour embargo | Proprietary 2 years |
| DR1 | "The current expectation window is Jul-Nov 2028" | Proprietary 2 years |
| Alerts | "Alerts began streaming in February 2026" (24 Feb 2026 per recent-releases page); limited scale until DR1 because templates are still being built | "world public and have no proprietary period" |
| Solar System data via MPC | Flowing | Public |

- Data rights holders: US and Chilean scientists/students, named international in-kind lists. [page] https://rubinobservatory.org/for-scientists/data-policy
- **Programmatic access without an account: none for DP1/DP2.** `https://data.lsst.cloud/api/tap` returns 401 Authorization Required to anonymous queries. [live]
- **Brokers** (full-stream): ALeRCE https://science.alerce.online/ , AMPEL https://ampelproject.github.io/ , ANTARES https://antares.noirlab.edu/ , Babamul https://babamul.caltech.edu/ , Fink https://fink-broker.org/ , Lasair http://lasair.lsst.ac.uk/ , Pitt-Google https://pitt-broker.readthedocs.io/en/latest/ . Downstream: SNAPS https://snaps.nau.edu/ , POI Broker https://poibroker.uantof.cl/ . [page] https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers (last updated 25 Oct 2026; still worded in the future tense).
- Babamul began operations 25 Feb 2026. [search] https://www.ztf.caltech.edu/new/babamul-goes-live.html
- Per-broker live status, nightly alert volume, and which brokers allow account-free API pulls: COULD NOT VERIFY (not checked broker by broker).
- LSST survey start date: not stated on the pages read. COULD NOT VERIFY. https://www.lsst.org/about/project-status refused the connection.
- DP1/DP2 volume: not stated. COULD NOT VERIFY.

---

## 3. SPHEREx (IRSA)

- Timeline: QR1 July 2025 (now retired); QR2 October 2025; QR2 header fix 10 April 2026; **QR3 from September 2026; DR1 November 2026.** [page] https://irsa.ipac.caltech.edu/Missions/spherex.html
- **DR1 content:** Level 2 spectral images (0.75–5.0 µm), which are reprocessed QR2 images, plus a Spectral All-Sky Cube (HiPS) in the 102 nominal channels. DR1 + QR3 form one uniformly processed set. [page] https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_dr1.html
- **Cadence:** Quick Release spectral images are released "on a weekly basis". With DR1, QR2 "are no longer returned in IRSA or VO searches"; direct download stays until February 2027. [page] https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_qr.html
- **Catalogues:** only SPLICES ("Target List of Ice Sources") is listed; no all-sky source/spectrophotometry catalogue is public. There is a Spectrophotometry Tool (forced photometry on demand). Also 3I/ATLAS spectral images. [page] https://irsa.ipac.caltech.edu/Missions/spherex.html
- **Account-free access:**
  - IRSA TAP `https://irsa.ipac.caltech.edu/TAP`, tables `spherex.obscore`, `spherex.observation`, `spherex.plane`, `spherex.artifact`. [live]
  - Row counts and time span from `spherex.obscore` [live]: `spherex_dr1` 945,725 images, MJD 60789.75–61174.49 (2025-04-24 to 2026-05-14); `spherex_dr1_deep` 233,681; `spherex_qr3` 397,109, MJD 61174.5–61332.0 (to 2026-10-19); `spherex_qr3_deep` 95,125.
  - S3 `s3://nasa-irsa-spherex/` (us-east-1), prefixes `dr1/`, `qr3/`, `qr2/`, anonymous (`--no-sign-request`). [live] and [page] https://irsa.ipac.caltech.edu/cloud_access/
  - On-prem browse `/ibe/data/spherex/dr1/level2`; SIA; astroquery IRSA module. [page] overview_dr1.html
- Epoch-level: yes in the sense that every exposure is a separate image with a timestamp. No light-curve table.
- Policy: cite DOI 10.26131/IRSA678 (images) and 10.26131/IRSA679 (cube). [page] overview_dr1.html
- Volume: COULD NOT VERIFY (not stated; the explanatory supplement PDF exceeded the fetch size limit). About 1.77 million image files across DR1 + QR3 [live count above].

---

## 4. Euclid

- Q1: March 2025. ERO: May 2024. A "Q2" entry exists at IRSA with no date on the page. [page] https://irsa.ipac.caltech.edu/Missions/euclid.html
- **DR1 happened: "DR1-Foundation" was released 12 November 2026; the complete DR1 is expected mid-2027** (adds higher-level clustering and weak-lensing products). [page] https://irsa.ipac.caltech.edu/data/Euclid/docs/overview_dr1.html and https://www.cosmos.esa.int/web/euclid/euclid-dr1
- Content: ~1,900 deg² of the Wide Survey plus Deep Fields; about 13 months of observations (spring 2024 – spring 2025); >900 million galaxies; spectra for >160 million sources; MER mosaics, VIS/NIR stacks, MER/PHZ/SPE catalogues, SIR 1D combined spectra. [page] both URLs above
- Volume: "approximately 1.8 PB" (IRSA) / "1.7 million GB" for the Wide Survey results (ESA). [page] same
- **Account-free access:**
  - IRSA TAP tables already live [live]: `euclid_dr1_mer_catalogue_wide_survey`, `..._deep_survey`, `..._wide_mode`, `..._deep_mode`, `euclid_dr1_phz_photo_z_wide`, `euclid_dr1_phz_classification_wide`, `euclid_dr1_spectro_z_spe_galaxy_candidates_wide_survey`, `euclid_dr1_spectro_line_features_spe_line_features_wide_survey`, `euclid.observation_euclid_dr1`, `euclid.objectid_spectrafile_association_dr1`; plus the full `euclid_q1_*` set.
  - IRSA says catalogues are being added "incrementally over the coming weeks", so the list is not final. [page] overview_dr1.html
  - S3 `s3://nasa-irsa-euclid-dr1/dr1` and HATS Parquet at `contributed/dr1/hats`; `nasa-irsa-euclid-q1`, `nasa-irsa-euclid-q2`. Anonymous listing works. [live] and [page] https://irsa.ipac.caltech.edu/cloud_access/
  - ESA archive TAP `https://easidr.esac.esa.int/tap-server/tap` answers availability 200 [live]; its DR1 table names were not checked. COULD NOT VERIFY.
- Time domain: essentially single-epoch for the Wide Survey; Deep Fields are repeated but DR1 has no light-curve product on the pages read.
- DR2 date: not on the pages read. COULD NOT VERIFY.

---

## 5. WISE / NEOWISE / unWISE / unTimely / CatWISE

- **NEOWISE Reactivation Final release: 14 November 2024.** Year 11 data taken 13 Dec 2023 – 1 Aug 2024, combined with years 1–10. Single-exposure Source Database: **199,762,421,143 detections**; 26,888,166 single-exposure image sets. [page] https://irsa.ipac.caltech.edu/data/WISE/docs/release/NEOWISE/ ; release list [page] https://irsa.ipac.caltech.edu/Missions/wise.html
- **Single-exposure tables are still queryable with no account** via `https://irsa.ipac.caltech.edu/TAP`:
  - `neowiser_p1bs_psd` (NEOWISE-R L1b source table). Cone test at M31 nucleus, 5 arcsec: 313 rows, MJD 56672.97–60519.01 (to 2024-07-27), **91 s** wall time. [live]
  - Also `neowiser_p1bs_frm`, `neowiser_p1bm_frm`, `neowiser_p1ba_mch`, `allwise_p3as_mep` (AllWISE Multiepoch Photometry), earlier-phase L1b tables. [live, TAP_SCHEMA]
- **Reject Tables:** `allsky_4band_p3as_psr` (WISE All-Sky Reject Table) and `allwise_p3as_psr` (AllWISE Reject Table) are listed in IRSA TAP_SCHEMA [live; listing only, I did not run a query against them]. AllWISE Reject Table bulk: https://irsa.ipac.caltech.edu/data/download/wise-allwise/reject/ [page] https://irsa.ipac.caltech.edu/data/download/ . Also `catwise_2020_reject`. [live]
  - **NEOWISE has no Reject Table**: the release docs describe only the Single-exposure Source Database (all detections with combined W1+W2 SNR > 3, including spurious ones). [page] https://irsa.ipac.caltech.edu/data/WISE/docs/release/NEOWISE/expsup/sec2_1.html
- **Bulk / cloud (anonymous):** NEOWISE-R Parquet at `s3://nasa-irsa-wise/wise/neowiser/catalogs/p1bs_psd/healpix_k5/{year1..year11,addendum}` (us-west-2); HTTP mirror https://irsa.ipac.caltech.edu/data/download/parquet/neowiser/healpix_k5/ . AllWISE Parquet at `wise/allwise/catalogs/p3as_psd/healpix_k5`. [page] https://irsa.ipac.caltech.edu/cloud_access/ , https://irsa.ipac.caltech.edu/data/download/
- **unTimely** = "unWISE Time-Domain Catalog (neo7)", DOI 10.26131/IRSA580. Not in IRSA TAP (only `unwise_2019` is) [live]; access is Parquet only: `s3://nasa-irsa-wise/unwise/neo7/catalogs/time_domain/healpix_k5` [live listing] or https://irsa.ipac.caltech.edu/data/download/parquet/unwise/neo7/time_domain/healpix_k5/ . [page] https://irsa.ipac.caltech.edu/data/WISE/unWISE/overview.html
  - 23.5 billion W1 / 19.9 billion W2 detections, 2010–2020, typically 16 coadd epochs per band, ~4 TB. [search] arXiv:2209.14327 — figures from a search snippet, not read on the paper itself.
  - Limit: neo7 stops in 2020; the last four NEOWISE years exist only as single exposures.
- unWISE static catalogue: ~2 billion sources; files at http://faun.rc.fas.harvard.edu/unwise/release/band-merged (541 GB). [page] https://catalog.unwise.me/catalogs.html
- Next release: none announced; mission ended. Total volume: COULD NOT VERIFY.

---

## 6. eROSITA-DE

- DR1: 31 January 2024. Western Galactic hemisphere, eRASS1, 20,626.5 deg²; calibrated event lists (0.2–10 keV), images, exposure/background/sensitivity maps, upper limits, spectra and light curves for selected bright sources. Main DR1 catalogue v1.2 dated 12 Jan 2026. [page] https://erosita.mpe.mpg.de/dr1/
- **DR2: public since 31 July 2026.** Catalogue-only (no event files). Cumulative eRASS:3 (eRASS1–3), 12 Dec 2019 – 16 Jun 2021, 556 days. [page] https://erosita.mpe.mpg.de/dr2/ , https://erosita.mpe.mpg.de/erass/
  - >1.9 million point-like and ~64,000 extended sources; hard-band (2.3–5 keV) catalogue of nearly 15,000; six counterpart catalogues; updated upper-limit server. [page] https://www.mpg.de/26891434/20260729-erosita-dr2-nearly-doubles-known-x-ray-sources-to-two-million
- **DR3: "second-half of 2028".** [page] https://erosita.mpe.mpg.de/erass/
- Access: archive at https://erosita.mpe.mpg.de/erodat/ . A working anonymous TAP URL: COULD NOT VERIFY (my guessed paths returned 404/301). Whether DR2 gives per-eRASS fluxes or variability columns: not stated on the DR2 page. COULD NOT VERIFY.
- Limits: German half of the sky only. Acknowledgement required. Volume: COULD NOT VERIFY.

---

## 7. ZTF

- **Latest: DR24, 22 January 2026**, data March 2018 – October 2025. 69.7 million single-exposure images, 188 thousand coadds, ~1.04 trillion detections, 5.32 billion light curves. [page] https://www.ztf.caltech.edu/ztf-public-releases.html , https://irsa.ipac.caltech.edu/Missions/ztf.html
- **Next: DR25, 20 January 2027.** "There will be two major public data release during ZTF 3." Images on a 60-day sliding window; light curves recomputed every 12 months. [page] https://www.ztf.caltech.edu/ztf-public-releases.html
- **End of survey:** "ZTF 3 runs between Jan 1, 2025 and Dec 31, 2026." Nothing on the page about operations after that. Whether ZTF continues in 2027: COULD NOT VERIFY. [page] same URL
- **Account-free access:**
  - Light-curve API `https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE ra dec r&BANDNAME=r&FORMAT=csv` returns per-epoch rows (mjd, mag, magerr, catflags, limitmag, programid). [live]
  - TAP: `ztf_objects_dr24` (and dr20–23), `ztf.ztf_current_meta_sci`. Light curves themselves are not a TAP table. [live]
  - Bulk Parquet https://irsa.ipac.caltech.edu/data/ZTF/lc/lc_dr24/ ; HATS on S3 `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats` and `.../objects/hats`. [page] https://irsa.ipac.caltech.edu/data/download/ ; bucket listing [live]
- Limits: public DRs contain the public-survey data plus partnership data past its proprietary period (details in release notes, not read). Total bytes: COULD NOT VERIFY.

---

## 8. TESS (and Kepler)

- **Current sector: 111, 26 Nov – 22 Dec 2026, southern hemisphere, Cycle 9** (Cycle 9 began with S108 on 7 Sep 2026). S112: 22 Dec 2026 – 17 Jan 2027. [page] https://heasarc.gsfc.nasa.gov/docs/tess/sector.html
  - tess.mit.edu still says "Orbit 229, Sector 109" and "Sector 110 begins on October 31, 2026": that page is stale. [page] https://tess.mit.edu/observations/
- Extended mission: MAST groups current sectors under "Extended Mission 2 through 3". Which numbered extension Cycle 9 belongs to: COULD NOT VERIFY. [page] https://outerspace.stsci.edu/display/TESS/TESS+Holdings+Available+by+MAST+Service
- **Latest fully released sector: Data Release Note 145 = Sector 107.** [page] https://archive.stsci.edu/tess/tess_drn.html (modified 12 Nov 2026). Sector 108 non-FFI ingest and Sector 110 TICA/early FFIs are in progress. [page] MAST holdings page above (updated 27 Nov 2026).
- **QLP:** Sectors 1–107, last update 12 Aug 2026, Tmag < 13.5. S99–104 timestamps not yet corrected; S74–79 re-released as v02. [page] https://archive.stsci.edu/hlsp/qlp
- **TGLC (TESS-Gaia Light Curves):** Sectors 1–55, last update 7 Dec 2025, to Tmag 16; only S1–11 searchable via Portal/astroquery, S12–55 by per-sector curl scripts; 1.3–19 million light curves per sector. [page] https://archive.stsci.edu/hlsp/tglc
- TESS-SPOC HLSP exists; sector coverage not checked. COULD NOT VERIFY.
- Account-free access: `astroquery.mast`; S3 `s3://stpubdata/tess/public/` (ffi, tid, mast, hats …) anonymous [live]; MAST VO-TAP for TIC `https://mast.stsci.edu/vo-tap/api/v0.1/tic` (availability 200) [live].
- Kepler/K2: final-era docs are DR25 (release notes 8 Aug 2016); access via MAST Portal, astroquery, bulk scripts, AWS open data. [page] https://archive.stsci.edu/missions-and-data/kepler
- Volume: COULD NOT VERIFY.

---

## 9. Spectroscopic surveys

### DESI
- EDR 13 June 2023; **DR1 19 March 2025** (latest public). 18,659,804 useful main-survey spectra (13.0 M galaxies, 1.55 M QSOs, 4.06 M stars), May 2021 – June 2022. CC BY 4.0. [page] https://data.desi.lbl.gov/doc/releases/ and [live text] https://data.desi.lbl.gov/doc/releases/dr1/
- **DR2 is not public.** The releases page lists only DR2 cosmology chains. "Early 2027" appears only in [search] snippets of papers. Official date: COULD NOT VERIFY.
- Account-free: https://data.desi.lbl.gov/public/dr1 ; S3 `s3://desidata/` (`dr1/`, `edr/`) anonymous [live]; NOIRLab Data Lab TAP `https://datalab.noirlab.edu/tap` schemas `desi_dr1`, `desi_edr` [live]. Globus needs a free Globus account. [page] https://data.desi.lbl.gov/doc/access/
- Total DR1 volume: COULD NOT VERIFY.

### SDSS
- **DR20 is live (news dated 30 July 2026). "Our next data release will be DR21, and is currently scheduled for 2027."** [page] https://www.sdss.org/
- DR20: first LCO BOSS spectra for MWM and BHM (incl. SPIDERS follow-up of eROSITA sources), more APO BOSS, more LVM tiles; **no new APOGEE** (DR19 copy; APOGEE incl. LCO expected in DR21). Spectra cutoff 2 Feb 2025. [page] https://www.sdss.org/dr20/ , https://www.sdss.org/dr20/data_access/
- Access: SAS https://data.sdss.org/sas/ ; SkyServer/CAS https://skyserver.sdss.org/ (SQL). TAP for DR20, volume and licence: COULD NOT VERIFY. Data Lab TAP has only sdss_dr8/12/16/17 [live].

### LAMOST
- **Latest public: DR12 v2.0, 11 Sep 2026.** DR13 v1.0 (20 Mar 2026) and DR14 v0 (23 Jul 2026) are internal. [page] https://www.lamost.org/lmusers/
- DR12 v2.0: 12,602,862 low-resolution spectra; 15,471,446 medium-resolution, of which 12,110,228 are time-domain; survey through 3 June 2024. [page] https://www.lamost.org/dr12/
- Whether "Public" means international access: not stated. COULD NOT VERIFY. TAP endpoint not found on the page ("SQL Query" and "VO Services" are listed).

### Gaia-ESO
- Final catalogue on the ESO archive: DR5.0 published 20 May 2022, 114,324 stars. [page] https://www.eso.org/sci/publications/announcements/sciann17497.html
- ESO TAP `https://archive.eso.org/tap_cat` lists `safcat.GES_DR5` and `safcat.GES_DR5_1_V1`, plus `safcat.GES_2021_VRAD`. [live] DR5.1 release date: COULD NOT VERIFY (gaia-eso.eu returned 403).

### GALAH
- DR4: 917,588 stars, 1,085,520 spectra, observed Dec 2013 – Aug 2023; catalogue files dated 240705. Release date and licence: not stated. [page] https://www.galah-survey.org/dr4/overview/
- Account-free: files at https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/catalogs/ ; TAP `https://datacentral.org.au/vo/tap` tables `galah_dr4.mainstartable`, `galah_dr4.mainspectable` (one row per observation), `galah_dr4.vacxmatchtable`, `galah_dr4.vacdynamicstable`. [live]
- DR5: not mentioned.

### 4MOST / WEAVE
- 4MOST first release (DR0) "early 2027": [search] only. WEAVE public release: COULD NOT VERIFY.

---

## 10. Century-baseline archives

### DASCH (Harvard plates)
- **DR7, released 29 December 2024**; earlier releases withdrawn. 429,274 plates scanned; primary light-curve catalogue referenced to APASS DR8 with 23,574,404,199 measurements of 252,458,490 sources; ~1880–1990, all-sky; second database referenced to ATLAS-refcat2. Archive inventory ~678 TiB. [page] https://dasch.cfa.harvard.edu/dr7/
- 15 Oct 2026: DR7 Bulk Data Formats documentation added. [page] https://dasch.cfa.harvard.edu/
- Access: `daschlab` Python toolkit (recommended), low-level web APIs, Starglass portal; bulk on request via the DASCH mailing list; no S3 bucket mentioned. GAVO TAP has plate metadata only (`dasch.plates`, `dasch.narrow_plates`, `dasch.wide_plates`) [live]. Whether daschlab needs any key: COULD NOT VERIFY.
- Limits: known issues incl. "source splitting"; refcat2-referenced curves "must be used carefully". Licence not stated.

### APPLAUSE (Potsdam, Hamburg, Bamberg, Tartu … plates)
- **DR4, 30 June 2022** (latest). 97,703 plates, 4.486 billion detections (2.132 billion matched to Gaia EDR3), 1893–1998. [page] https://www.plate-archive.org/cms/home/
- TAP `https://www.plate-archive.org/tap/`; **anonymous sync query on `applause_dr4.source` returned a result** [live]. Tables `applause_dr4.source`, `applause_dr4.source_calib`; a dedicated `lightcurve` table exists only for DR2/DR3. [page] https://www.plate-archive.org/cms/documentation/scripted-access-tap/
- Anonymous quotas: COULD NOT VERIFY.

### Other long baselines
- AllWISE MEP + NEOWISE gives 2010–2024 in the mid-IR (section 5).
- OGLE (1992–), section 12.
- Not checked: SuperCOSMOS, DSS/USNO-B, NSVS, Catalina/CRTS, ASAS-3, Hipparcos epoch photometry, Sonneberg, Kodaikanal. COULD NOT VERIFY any of them.

---

## 11. New in 2026 that an archival-discovery project should know

| Date | What | Source |
|---|---|---|
| 22 Jan 2026 | ZTF DR24 (5.32 billion light curves, through Oct 2025) | https://www.ztf.caltech.edu/ztf-public-releases.html |
| 24 Feb 2026 | Rubin alert stream begins; world public | https://rubinobservatory.org/for-scientists/data-products/recent-data-releases |
| 8 Jun 2026 | XSA v18.0 with the 5XMM-DR15 catalogue | https://www.cosmos.esa.int/web/xmm-newton/xsa |
| 26–29 Jun 2026 | Gaia DR4 draft data model + 12-source epoch-astrometry pre-release | https://www.cosmos.esa.int/web/gaia/dr4-prerelease |
| 30 Jun 2026 | Hubble Source Catalog v4 (adds 8 years of data; includes non-detections) | https://outerspace.stsci.edu/spaces/hsc/overview |
| 27 Jul 2026 | Rubin Early DP2 (data-rights holders only) | https://rubinobservatory.org/for-scientists/resources/early-science |
| 30 Jul 2026 | SDSS DR20 | https://www.sdss.org/ |
| 31 Jul 2026 | eROSITA-DE DR2 (eRASS:3 catalogues, ~2 million sources) | https://erosita.mpe.mpg.de/dr2/ |
| 30 Aug 2026 | Roman launched [search]; "entered the science commissioning phase" 22 Oct 2026; science operations "by early 2027"; no public data yet | https://science.nasa.gov/blogs/roman/ |
| 11 Sep 2026 | LAMOST DR12 v2.0 public (12.1 M time-domain MRS spectra) | https://www.lamost.org/lmusers/ |
| Sep 2026 | SPHEREx QR3 weekly releases start | https://irsa.ipac.caltech.edu/Missions/spherex.html |
| 29 Sep 2026 | "PS1 DR2 available with VO Table Access Protocol on Postgres" | https://outerspace.stsci.edu/display/PANSTARRS/ |
| Oct 2026 | Chandra Source Catalog 2.2 | https://cxc.cfa.harvard.edu/csc/ |
| Nov 2026 | SPHEREx DR1 (all-sky spectral images + all-sky cube) | https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_dr1.html |
| 12 Nov 2026 | Euclid DR1-Foundation (1.8 PB, 1,900 deg²) | https://irsa.ipac.caltech.edu/data/Euclid/docs/overview_dr1.html |
| 2 Dec 2026 | Gaia DR4 | https://www.cosmos.esa.int/web/gaia/release |
| 15 Dec 2026 (target) | Rubin DP2 complete | https://rubinobservatory.org/for-scientists/resources/early-science |
| 20 Jan 2027 | ZTF DR25 | https://www.ztf.caltech.edu/ztf-public-releases.html |

Also 2026, date not on the page: Legacy Surveys DR11, LoTSS DR3 (Shimwell et al. 2026). Einstein Probe: FXT Level 2/3 data public after 6-month (ToO) / 1-year proprietary periods via ESA EPSA https://ama.esac.esa.int and NADC (registration); WXT public release: COULD NOT VERIFY. [page] https://www.cosmos.esa.int/web/einstein-probe/data/

---

## 12. Remaining archives

### Pan-STARRS1 (MAST)
- DR2, 28 January 2019, is current. Detection-level photometry included. [page] https://outerspace.stsci.edu/display/PANSTARRS/
- **VO-TAP `https://mast.stsci.edu/vo-tap/api/v0.1/ps1dr2`**, anonymous; tables include `dbo.detection`, `dbo.diffdetection`, `dbo.forcedwarpmeasurement`, `dbo.forcedmeanobject`. [live] So epoch detections are ADQL-queryable. Speed of detection queries not tested.
- Limits: ~4.9 deg² with missing sources; poor astrometry above Dec ~85°; headers lack TIMESYS (matters at 30 s precision). [page] same

### Hubble Source Catalog
- **v4, 30 June 2026.** HAP-based, Gaia DR3 astrometry for 88% of images, includes non-detections. **Only CasJobs serves v4**; VO-TAP `https://mast.stsci.edu/vo-tap/api/v0.1/hsc` still points to v3 ("v4 coming soon"). Total source count not stated. [page] https://outerspace.stsci.edu/spaces/hsc/overview ; endpoint availability [live]
- Hubble Catalog of Variables (24 Sep 2019): 84,428 candidates, derived from HSC v3. [page] same

### JWST
- Access via MAST Search/Portal/API. Exclusive-access policy, S3 path and any source catalogue: not on the page read. COULD NOT VERIFY. https://archive.stsci.edu/missions-and-data/jwst

### GALEX
- Observed 7 Jul 2003 – 7 Feb 2012. MCAT, GUVcat_AIS (2017), gPhoton photon database (https://archive.stsci.edu/prepds/gphoton/), GALEX CasJobs. [page] https://archive.stsci.edu/missions-and-data/galex . Whether the gPhoton server is live: COULD NOT VERIFY.

### Legacy Surveys (DECaLS/MzLS/BASS)
- **DR11 is current** (site version 11.0.2). 3,920,661,806 sources; DECam data 31 Aug 2013 – 11 Sep 2024 incl. six years of DES, DELVE, DeROSITAS; griz + WISE W1–W4 forced photometry using NEOWISE year 11. Release date not stated. [page] https://www.legacysurvey.org/ , https://www.legacysurvey.org/dr11/description/
- Account-free: https://portal.nersc.gov/cfs/cosmo/data/legacysurvey/dr11/ ; Data Lab TAP schema `ls_dr11` [live]. Volume ~130 TB [inference from per-directory sizes on the page].
- Time domain: coadd catalogue; WISE forced light curves were in earlier DRs, not confirmed for DR11. COULD NOT VERIFY.

### SkyMapper
- DR4, 5 Feb 2024, "World-wide accessible". >15 billion detections of ~700 million objects, March 2014 – Sept 2021, 26,000 deg². `dr4.photometry` is the per-image detection table. [page] https://skymapper.anu.edu.au/data-release/
- TAP: page gives `http://skymapper.anu.edu.au/tap`; `https://api.skymapper.nci.org.au/public/tap/availability` returned 200 [live]. Data Lab mirror schema `skymapper_dr4` [live]. Survey has ended (data stop 2021).

### VVV / VVVX
- ESO TAP `https://archive.eso.org/tap_cat` lists **`safcat.VVVX_VIRAC_V2_SOURCES`, `safcat.VVVX_VIRAC_V2_LC`, `safcat.VVVX_VIRAC_V2_OBS`, `..._REJECTED_SOURCES`, `..._REJECTED_LC`**, plus `safcat.VVV_MPHOT_Ks_V2`, `safcat.VVV_VAR_V2`, `safcat.VVV_VIRAC_PM_V1`. [live] So VIRAC2 light curves are ADQL-queryable anonymously. Row counts not tested.
- The survey site lists only older releases (VVVX DR1 13 Feb 2019, VIRAC v1 1 Jul 2019). [page] https://vvvsurvey.org/data-releases/ . VIRAC2 release date: COULD NOT VERIFY. VSA TAP did not respond.

### ATLAS
- Forced-photometry server **requires registration** ("After registration, a user can request forced photometry"); API also needs sign-in. Covers "the full history of ATLAS survey". [page] https://fallingstar-data.com/forcedphot/
- No account-free bulk light-curve release found. [search]

### ASAS-SN
- Sky Patrol V2 at http://asas-sn.ifa.hawaii.edu/skypatrol/ ; V-band (cameras ba–bh) and g-band (bi–bt); for >100 objects "please contact us". [page] https://asas-sn.osu.edu/
- The V2 site is a JavaScript app (HTTP 200 over http, connection refused over https) [live]. Catalogue size, update cadence, and whether `pyasassn` works without credentials: COULD NOT VERIFY.

### OGLE
- OGLE-IV resumed regular observations 12 Aug 2022 after a 2.4-year break. [live text] https://ogle.astrouw.edu.pl/main/main.html
- OCVS file tree is reachable: https://www.astrouw.edu.pl/ogle/ogle4/OCVS/ (subdirs `blg/ gal/ gd/ lmc/ smc/ BLAP/ CBO/ CV/`). [live] No TAP. `ogle.astrouw.edu.pl/ogle4/` returned 403. Latest additions and EWS status: COULD NOT VERIFY.

### Chandra Source Catalog
- **CSC 2.2, October 2026.** 432,713 unique sources, >1.4 million detections, observations public through end of 2023, ~786 deg²; variability indices per source. [page] https://cxc.cfa.harvard.edu/csc/
- TAP `https://cda.cfa.harvard.edu/csc22tap` answers anonymously (also `csc21tap`). [live]

### XMM-Newton
- XSA v18.0 (8 June 2026) gives access to the new EPIC catalogue **5XMM-DR15**; slew catalogue XMMSL3.1 with an incremental version. [page] https://www.cosmos.esa.int/web/xmm-newton/xsa
- TAP `https://nxsa.esac.esa.int/tap-server/tap`, tables `xsa.v_epic_source_cat`, `xsa.v_slew_source_cat`, `xsa.v_om_source_cat`. [live] Source counts: COULD NOT VERIFY (xmmssc.irap.omp.eu did not resolve).

### Radio
- **LoTSS DR3**: 19,035 deg², 13,664,379 sources, 120–168 MHz; catalogue `LoTSS_DR3_v1.0.srl.fits`; repository https://repository.surf.nl/records/7v8p9-q3958 . [page] https://lofar-surveys.org/releases.html , https://lofar-surveys.org/dr3_release.html . Release date and TAP: COULD NOT VERIFY (vo.astron.nl query returned nothing). Mosaics are not for variability; raw fields exist at `dr3_fields.html`.
- **VLASS**: products are Quick Look and Single Epoch images; data-products paper Kimball et al. 2026 (arXiv:2606.27414). [page] https://science.nrao.edu/vlass/vlass-data . Epoch status page returned 503. Current epoch and catalogue status: COULD NOT VERIFY.
- **RACS**: CASDA TAP `https://casda.csiro.au/casda_vo_tools/tap` (anonymous) has `AS110.racs_dr1_sources_galacticcut_v2021_08_v02`, `AS110.racs_mid_sources_v01`, `AS110.racs_mid_components_v01`, `AS110.racs_high_sources_v01`, `AS110.racs_low2_v02`, `AS110.spice_racs_dr1_corrected_cut_v02`. [live] RACS-low3 and mid2 are raw-data only. [page] https://research.csiro.au/racs/home/data/

---

## 13. Account-free endpoints that answered today

| Service | URL | Result |
|---|---|---|
| IRSA TAP | https://irsa.ipac.caltech.edu/TAP | queries OK; NEOWISE cone 91 s |
| ZTF light curves | https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves | CSV rows returned |
| Gaia ESA | https://gea.esac.esa.int/tap-server/tap | **down until 2 Dec 12:00 CET** |
| Gaia at ARI | https://gaia.ari.uni-heidelberg.de/tap | DR3 query OK |
| GAVO | https://dc.g-vo.org/tap | OK |
| Gaia at AIP | https://gaia.aip.de/tap | availability 200 |
| MAST PS1 DR2 / HSC / TIC | https://mast.stsci.edu/vo-tap/api/v0.1/{ps1dr2,hsc,tic} | 200; PS1 table list OK |
| Chandra CSC 2.2 | https://cda.cfa.harvard.edu/csc22tap | query OK |
| XMM XSA | https://nxsa.esac.esa.int/tap-server/tap | query OK |
| ESO catalogues | https://archive.eso.org/tap_cat | query OK |
| NOIRLab Data Lab | https://datalab.noirlab.edu/tap | query OK |
| Data Central (GALAH) | https://datacentral.org.au/vo/tap | query OK |
| CASDA (RACS) | https://casda.csiro.au/casda_vo_tools/tap | query OK |
| APPLAUSE | https://www.plate-archive.org/tap | anonymous query OK |
| Euclid ESA | https://easidr.esac.esa.int/tap-server/tap | availability 200 |
| HEASARC | https://heasarc.gsfc.nasa.gov/xamin/vo/tap | availability 200 |
| Rubin RSP | https://data.lsst.cloud/api/tap | **401 without token** |
| VizieR TAP, VSA, vo.astron.nl | — | no usable response; COULD NOT VERIFY |
| S3: nasa-irsa-spherex, nasa-irsa-euclid-dr1, nasa-irsa-wise, ipac-irsa-ztf, desidata, stpubdata | — | anonymous listing OK |

---

## 14. OPINION: archive combinations rarely studied together, tractable on a 16 GB laptop

Everything in this section is my judgement, not a verified fact. "Rarely studied" is an impression; a literature check is still owed for each.

1. **Gaia DR4 epoch photometry + NEOWISE single exposures (2014–2020 overlap).** Select a few thousand source_ids by ADQL, pull epochs by DataLink, pull W1/W2 from the NEOWISE Parquet by HEALPix. Optical–mid-IR lag and colour change for dippers, YSOs, dust-forming events. Fresh on 2 Dec, so by definition unexplored.
2. **Gaia DR4 `vari_compact_companion` / `nss_*` / `bh_two_body_orbit` × eROSITA DR2 × CSC 2.2 × 5XMM-DR15.** Small tables on both sides; asks which astrometric or ellipsoidal compact-companion candidates are X-ray quiet versus detected. German half-sky only for eROSITA.
3. **DASCH DR7 or APPLAUSE DR4 × Gaia DR4 `vari_long_period_variable` / `vari_summary`.** A century baseline against a 5.5-year precise one, for period or amplitude drift and for objects that were variable then and quiet now. Per-object via daschlab; APPLAUSE via anonymous TAP.
4. **SPHEREx DR1 + QR3 spectral images at positions of NEOWISE-selected mid-IR variables.** No SPHEREx catalogue exists, so cutouts plus forced photometry on a few hundred targets is the only route, and few people will have done it yet. 0.75–5 µm spectra bracket W1/W2.
5. **PS1 DR2 `dbo.detection` (2009–2014) × ZTF DR24 (2018–2025) × Gaia DR4 epochs (2014–2020).** Three surveys that tile 16 years with little overlap; now all anonymous and scriptable (PS1 via the new VO-TAP). Good for slow faders and "vanished" sources, with the usual photometric-system caveats.
6. **VVVX VIRAC2 light curves (ESO TAP) × NEOWISE × Gaia DR4 `crowded_field_*`.** Galactic-plane near-IR time series joined to mid-IR and the new Gaia crowded-field products.
7. **LAMOST DR12 time-domain medium-resolution spectra (12.1 M) × Gaia DR4 `rvs_epoch_parameters_single` / `nss_non_linear_spectro`.** Two independent radial-velocity time series for the same bright northern stars. Depends on LAMOST access being open internationally (unverified).
8. **HSC v4 non-detections × Gaia DR4 / Euclid DR1 MER catalogue.** HSC v4 newly records non-detections, which allows disappearance tests at HST depth in small fields.
9. **RACS-low/mid/high (CASDA TAP) × LoTSS DR3 × eROSITA DR2 for stellar radio sources with Gaia DR4 proper motions.** All catalogue-scale; radio stars remain a small, under-cross-matched population.
10. **Gaia DR4 `science_alerts` (10,856) and `sso_alerts` with their epoch data × ZTF light-curve API.** Tiny tables, immediate, and a clean test of what the Gaia alert stream missed or mis-timed.

Laptop notes (opinion): keep to cone or ID-list pulls; never bulk-download NEOWISE, ZTF or Gaia epoch tables. IRSA TAP on NEOWISE at ~90 s per cone means the S3 Parquet with HEALPix pruning is the better path beyond a few hundred targets. Expect the Gaia archive to be saturated on 2–4 December with the 5-job / 50-queue cap.

---

## 15. Consolidated COULD NOT VERIFY list

- Gaia DR4: bulk-download path, DataLink per-request limits, per-product magnitude limits, which partner centres serve epoch data on day one.
- Rubin: LSST survey start date; DP1/DP2 volume; per-broker status and account requirements. lsst.org project-status page refused connection.
- SPHEREx: total volume; any dated plan for a source catalogue.
- Euclid: DR2 date; ESA-archive DR1 table names; what the IRSA "Q2" release is and its date.
- NEOWISE/unTimely: total volume; unTimely counts (search snippet only).
- eROSITA: anonymous TAP URL; per-eRASS flux / variability columns in DR2.
- ZTF: operations after 31 Dec 2026; DR24 byte volume.
- TESS: numbered extended-mission phase for Cycle 9; TESS-SPOC HLSP sector range.
- DESI DR2 date (search only); DESI DR1 volume. SDSS DR20 TAP/volume/licence. LAMOST international access. Gaia-ESO DR5.1 date. GALAH DR4 release date and licence. 4MOST/WEAVE.
- DASCH daschlab auth; APPLAUSE anonymous quotas; all other plate archives.
- JWST policy/S3; gPhoton server status; Legacy Surveys DR11 date; VIRAC2 date; ASAS-SN Sky Patrol V2 details; OGLE latest; 5XMM-DR15 counts; LoTSS DR3 date and TAP; VLASS epoch status; Einstein Probe WXT release; Roman launch date (search snippet only, though NASA's blog confirms post-launch commissioning).
- VizieR TAP, VSA TAP, vo.astron.nl TAP gave no usable response today.
