> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Digest: hunts H-0016 to H-0020 (2026-11-02 to 2026-11-11)

Written 2026-11-28 from the repository at `.` (branch
`AlanShortz/pasted-text-go`, HEAD `b382106`). Read-only pass; nothing was re-run except a sha256 of the sealed forecast.

**How far to trust this digest.** Read in full: every hunt README, PLAN, PREREGISTRATION, ASSUMPTIONS, the sealed forecast
and its grader, the H-0016 and H-0017 referee reports, the H-0018 final-referee, prior-art and reproduction reports, the
H-0019 literature read, the RNAAS note, its referee record and submission record, the OS-0014 draft and briefs,
`twopoint.py`, `twiceseen.py`, the shelves README. Read in part (verdicts, blocking findings, probabilities, tool fixes;
not every finding): `hunts/H-0018/reviews/claude-referee-2026-11-06.md`, `literature_read_2026-11-06.md`, the three H-0019
referee reports, `hunts/H-0020/reviews/claude-referee-2026-11-10.md`, `tonight-page-review-2026-11-11.md`. Module
docstrings and key functions only for `allwise.py`, `hsc.py`, `librarian.py`, `paper.py`; `claims.py` not read line by
line. Scripts and `work/` were listed, not audited. Numbers are quoted from the documents, not recomputed.

Labels: **DEMONSTRATED** (reproduced by an independent referee or control), **PROVISIONAL** (measured once, or with a
stated unresolved caveat), **DISPROVED/withdrawn**, **UNTESTED**.

Git history (`git log --oneline -- hunts/H-00NN`; hashes are post-publication, see `docs/commit-map.tsv`):

- H-0016: `287ab1c` pilot, `b945b3e` note draft, `608001a` catalogue-wide list, `7a41882` Be sweep, `16d731f` receipts and
  Reject Table mechanism, `24e8f50` note v6.
- H-0017: `16d731f`, `580c1a2`, `edff8b8` (after referee: Wang et al. 2018), `167379b`, `b6324eb`, `de60708`, `b00b2ef`
  (Librarian fixes), `478ed88` (rerun).
- H-0018: `cd6f917` dossier, `e29f33b` audit and cascade, `6ae92a4` final referee's changes. Seal: `4697510`.
- H-0019: `27e3169` preregistration, `23de29d`, `0df862f` (sinusoid reference replaced), `1aacc00`, `dddddba`, `b532815`
  (M31), `c48914f` (M31 tip misplaced), `4944f24`, `42a209c` (re-run on complete data), `557c9ce`.
- H-0020: `4944f24` tool and paging fix, `42a209c`, `557c9ce` (after referee), `b9f0258` (Tonight page review filed here).

---

## H-0016: the WISE gap

Files: `hunts/H-0016/README.md`, `PLAN.md`, `reviews/claude-referee-2026-11-03.md`, 17 scripts, 104 work files; raw pulls
in `~/oddsky-runs/h0016/` (not in the repo, about 20 MB).

### 1. Question
No instrument observed the mid-infrared sky between February 2011 (end of WISE post-cryo) and December 2013 (NEOWISE
reactivation). Which stars and galaxies changed permanently across the gap and were quiet afterwards? Asked because the
H-0002 sky table already held both epochs for 164.7 M sources, so it cost one query (`PLAN.md` ranks it first of five
opportunities; novelty search of 2026-11-02 found no AllWISE-versus-NEOWISE step census). Companion track: the 821
one-visit fades H-0008 recorded and never examined.

### 2. Data and method
- Parent: BigQuery `oddsky-sky-br3c3.sky.sky2_features`, 176.9 M AllWISE sources at |b| ≥ 10° with NEOWISE 2014-2024 visit
  medians. `w1_base`/`w2_base` = median of the first three NEOWISE visits; AllWISE side = `w1mpro`/`w2mpro`.
- Quiet cut: n_visits ≥ 12, W1 and W2 peak-to-peak < 0.3 mag, baseline W2 scatter < 0.1. Window 8 ≤ W1 ≤ 14.5, W2 ≤ 13.5.
- Step: |W1_base − W1_AllWISE| > 0.4 and the same in W2, same sign. Wide pull: 0.3 ≤ W1 ptp < 1.0, fainter-now only
  (> 0.5 W1, > 0.4 W2), 722 stars.
- Controls: median offset within ±0.02 mag for 8 ≤ W1 ≤ 14.5 over 18-49 M quiet stars (`work/q1_offsets.csv`); NEOWISE W2
  runs bright by 0.14 at 15.0 and 0.34 at 15.5 (hence the W2 cut); positive control KT Eri (d1 +3.47, d2 +3.11) which
  fails the quiet cut; 2MASS K as a third epoch; AllWISE flags; Gaia DR3 via IRSA; AllWISE multi-epoch table.
- **Image test** (`scripts/unwise_check.py`): aperture flux in the unWISE `allwise` coadd (2010-11 only) over the `neo7`
  coadd (2010-2020). With a = catalogue flux ratio 2010/NEOWISE and frame weight 1:6, a real step predicts
  **R = 7a/(a + 6)**; a catalogue error predicts R = 1. Coadd semantics were established empirically, not from
  documentation (BD+28 4177: `allwise` 8.97 against catalogue 8.91; `neo7` 10.03). Nominal weight is 1:7 (measured 1:5
  to 1:9); the difference is under 4% for these steps.

### 3. Results
| result | label |
|---|---|
| Funnel: ~49 M quiet stars → 19,818 steps (19,546 brighter now, 272 fainter) → 110 unflagged (99.4% flagged) → 48 with Gaia parallax > 3σ, 62 non-stellar | DEMONSTRATED (referee reproduced counts from `work/steps_master.csv`; the 49 M, 19,818 and 42,759,991 totals were never re-queried by any referee) |
| 46 of the 48 clean stellar steps are AllWISE profile-fit errors of 0.4-1.7 mag in both bands; aperture magnitude right to a median 0.02 mag; R = 1.00-1.04 in every aperture | DEMONSTRATED (referee re-measured R with independent code, P(correct) = 0.97) |
| Signature: w1snr 5.4-13.7 (normal 40-47), AllWISE − Gaia offset 0.35-2.6″ (median 0.86″), spurious \|pm\| up to 2,380 mas/yr (median 847), per-frame errors 0.09-0.27 mag, null and negative-flux frames | DEMONSTRATED |
| Mechanism for 19 of 46: the Reject Table (`allwise_p3as_psr`) holds a full-SNR (44.5-49.0) correct extraction of the same star from the same Tile, 0.46-2.25″ away, `use_src = 0`; in 16 of 16 the kept entry is the one farther from the Tile edge by 0.01-1.2 px | DEMONSTRATED (referee re-pulled both tables for all 48 and Gaia for the 19) |
| Why 17 pairs within 3.9″ carry no same-Tile mark; cause for the other 27 of 46 | UNTESTED |
| Catalogue-wide: 631 "tier A" sources of 42,759,991 clean sources, **at least 1.5 × 10⁻⁵**; 36 of 40 random ones match the aperture magnitude in the images, none the profile fit; 204 of the 631 lie in 10 Tiles (Tile 2719m561 has 51) | PROVISIONAL (lower limit: the list recovers only 31 of the 46; 31,549 sources fail two tests, 2MASS favours the profile for 16,749 and the aperture for 631, 14,169 undecided) |
| Wider "displaced-fit" population ~8,000 (4 × 10⁻⁴); 292 of a random 300 low-SNR-discrepant sources have R = 1.00 ± 0.10 | PROVISIONAL (one sample, not refereed at full scale) |
| Tier B (5,653 sources) are faint entries on the wings of bright sources, not bad fits | PROVISIONAL |
| Two B stars lost a real 2010-11 excess: BD+28 4177 (R = 2.68, 2.78; excess 2.3× at 3.4 µm to 14× at 22 µm) and JL 62 (R = 1.44, 1.57) | DEMONSTRATED as events (referee P ≈ 0.97 real and transient) |
| BD+28 4177 was a Be decretion disk | PROVISIONAL (referee P = 0.45; no emission-line record; SED fits free-free and a 1,300-1,500 K blackbody equally) |
| Be sweep: twelve O/B stars had a 2010-11 excess that shrank or vanished after 2014; three have no emission-line record (BD+28 4177, TYC 3206-797-1, J084706.89-621729.2) | PROVISIONAL (image-confirmed; not refereed; complete only for Gaia Teff stars, excess > 0.4 mag) |
| 58 of 62 non-stellar steps real; eight "red faders" incl. LEDA 1815030 (W1 12.08 → 13.08, W2 10.94 → 12.49) | DEMONSTRATED as changes; "nuclear flare / dust echo" PROVISIONAL at best (referee P = 0.25; turn-off AGN is the null) |
| One-visit fades: 701 clean of 821; 177 catalogued eclipsing binaries, 425 unclassified; of 14 frame-tested, 5 are frame artifacts and 9 real | PROVISIONAL (small sample; no rate quoted) |
| "84 of 94 fades unchanged in ZTF", "infrared-only dips" | DISPROVED/withdrawn |
| "No variability record anywhere" for BD+28 4177 and JL 62 | DISPROVED/withdrawn |

### 4. Where it fooled itself
1. **A whole class of "discoveries" was a catalogue error.** The hunt's primary yield, 46 of 48 clean stellar steps, did
   not exist. Caught by the author's own image test before any claim. Root cause: trusting profile-fit magnitudes of
   unflagged sources. Afterwards: the Skeptic's `allwise_fit` check (`src/oddsky/data/allwise.py: diagnose`,
   `tests/test_allwise_check.py`) with four tests: |w1mag − w1mpro| > 0.3; w1snr below half the expected value (47.5 to
   W1 = 12.5, 38.9 at 14.5); frame fraction w1nm/w1m < 0.6; AllWISE − Gaia offset > 0.35″ after proper-motion
   propagation. One failure warns, two fail.
2. **ZTF window statistic.** The median of all ZTF points within ±10 d erased ~1-day events; of three "unchanged" fades
   with a point inside the dip, two show the same dip optically (r +0.42 against W1 +0.43; r +0.36 against +0.41).
   Caught by the referee. Replaced by the frame-level test (`scripts/fade_frames.py`).
3. **Novelty overclaim.** BD+28 4177 is HIP 107387, Hipparcos "unsolved variable" (HvarType U); JL 62 is NSV 25308.
   Caught by the referee with VizieR.
4. **Interpretation in a title.** "Two Be stars that lost their disks" retitled; rule: a case title must not say "disk".
5. **Wrong host magnitude.** LEDA 1815030 described via Gaia G = 19.87 (the compact core); SDSS r = 16.52.
6. **"MEP inherits the error"** was wrong: the frames are individually bad.
7. **Rate with the wrong denominator.** 631 divided by the northern count alone gave 3 × 10⁻⁵; corrected to 1.5 × 10⁻⁵.
   Also "isolated" where 13 of 46 have a neighbour within 8.5″, and an untraceable count. Root cause: numbers typed from
   a working summary. Afterwards: `oddsky paper-check` (`src/oddsky/paper.py`, `docs/EPISTEMICS.md` "Texts that leave the
   repo").
8. **First population estimate ten times too high.** "0.05% of the catalogue" (10,995) is mostly aperture contamination;
   the isolated class is 300-900.
9. **Receipt bug that passed its own check.** `build_receipts.py` merged on designation, so one row inherited `rel = 's'`
   from an adjacent-Tile entry; `claims.py` read the same table and passed (note referee, finding 1). Also Gaia ids
   written as floats and corrupted. A receipt only proves agreement with the table, not that the table is right.
10. **A claims check that passed a false sentence**: "36 … and with w1mpro in none" was 37 and 1 under the stated
    criterion; `claims.py` tested "w1mag only".

### 5. Unfinished
- Hα spectrum of BD+28 4177 now; any 2010-11 spectrum; TESS for JL 62 (not fetched). No BeSS or amateur-spectra query is
  recorded in the files read.
- In-dip ZTF statistic for all 214 fades; fade statistic with a ≥ 70% deep-frame requirement; no rate until then.
- CRTS 2005-2013 and a spectrum for LEDA 1815030 (CRTS endpoints were 404).
- All-sky artifact count through the image test; the cause for 27 of 46; the unmarked same-Tile pairs.
- Identities of the wide-pull stars; an isolated M dwarf with a 2010 excess (J204954.59-283731.6) is "odd and unexplained".
- The 3,069-source control cone behind the Skeptic's SNR curve was not saved; the 697-source one is. The referee's code
  was in `/tmp/h0016ref/` (not durable).
- Awaiting outside: the RNAAS referee/editor (section 8).

### 6. Sealed predictions
None in the hunt folder. Case OS-0037 P1 (registered 2026-11-03): Gaia DR4 G medians over 2014.6-2017.5 and 2017.5-2020.1
differ by less than 0.03 mag, p = 0.8, resolve by 2027-03-01. Case OS-0036 (HM Sge, opened in the same session) has four:
P1 AAVSO V median fainter than 13.35 over 2027 Jun-Dec (p 0.7); P2 Gaia DR4 G brighter by > 0.1 mag in 2019 against
2014.6-2017.5 (p 0.6); P3 superseded by P4, AAVSO I brighter by > 0.3 mag over 2027 Jun 1-Oct 1 than 2026 Oct-Dec (p 0.65).

### 7. Reusable tools
- `src/oddsky/data/allwise.py`: `catalog()`, `reject_entries()`, `best_duplicate()` (within 3″, w1snr ≥ 25, SNR ratio
  ≥ 3, frame fraction ≥ 0.9), `diagnose()`. Validated for 8 ≤ W1 ≤ 14.5, |b| > 10°, nb = 1; extrapolated to W1 = 16;
  returns "saturated" below W1 = 8. Limit: two failures say the entry is bad, not which magnitude is wrong.
- The unWISE two-coadd image test (`hunts/H-0016/scripts/unwise_check.py`, `hunts/H-0017/scripts/nuclei_state.py`).
  Limit: assumes the later state is steady; an 8″ aperture shares the catalogue aperture's contamination.
- `src/oddsky/paper.py` (`oddsky paper-check`, `--final` binds a referee review to the document sha256).
- Product: `hunts/H-0016/work/allwise_profile_fit_failures.csv` (631 tier A + 5,653 tier B).

### 8. External status
The note "Unflagged AllWISE Sources with Profile-fit Magnitudes Wrong by 0.4-1.7 mag, and Their Correct Duplicates in
the Reject Table" was **submitted to RNAAS on 2026-11-05, manuscript AAS83275** (`docs/papers/rnaas_allwise/SUBMISSION.md`;
text sha256 `200d3f38…0855`; 95 statements, 0 failures; internal referee verdict SUBMIT after v4 → v8). **No journal
decision, referee report or correspondence is in the repo.** Open condition: the AI statement says "open tooling" and the
repository was private on submission day; `docs/SEALS.md` says it was published on 2026-11-12, which appears to meet the
condition. Prior-art check for the note was thin by the referee's own account: one ADS full-text query, one web search;
the CatWISE and unWISE papers and IPAC known-anomalies pages were not read.

---

## H-0017: nuclei that changed state across the WISE gap

Files: `hunts/H-0017/README.md`, `reviews/claude-referee-2026-11-05.md`, `reviews/claude-referee-librarian-2026-11-05.md`,
7 scripts, 23 work files.

### 1. Question
H-0016 section 5.5 found galaxy nuclei that were AGN-coloured in 2010-11 and fainter, bluer and quiet in 2014-2024. Is
that a one-way street? If nuclei wander between states, as many should have heated as cooled.

### 2. Data and method
- Mirror selections on `sky2_features` (`work/sql/`): bright red state 9 ≤ W1 ≤ 15, W2 ≤ 14, W1 − W2 ≥ 0.4; other epoch
  fainter by > 0.3 (W1) and > 0.5 (W2) and bluer by ≥ 0.25; ≥ 12 visits and ptp < 0.4 after 2014. 116 cooled, 186 heated.
- Validation: the R = 7a/(a + 6) image test; real when measured log R exceeds 60% of predicted in both bands, artifact
  below 30%. Identification: Gaia DR3 (star if parallax or proper motion > 5σ), SIMBAD.
- 2010-11 trend (`scripts/epochs_2010.py`): AllWISE multi-epoch frames grouped into visits (gaps > 60 d, ≥ 5 frames),
  last minus first. Control: 131 AGN-coloured quiet sources with AllWISE = NEOWISE to 0.1 mag, which show an
  **undocumented inter-visit offset of +0.049 mag (W2) and +0.045 (W1)**, scatter 0.053; the referee measured +0.044 and
  +0.027 on 1,906 field sources. All values are after subtracting it.

### 3. Results
| result | label |
|---|---|
| 96 non-stellar real coolers, 13 real heaters (105 and 16 real in images; 9 and 168 artifacts) | DEMONSTRATED as counts |
| 96 : 13 says anything about rates | DISPROVED: set by the quiet cut (410 coolers and 772 heaters before it; 28% and 24% quiet) |
| 37 of 96 faded by > 0.15 mag in W2 within 2010-11 against 2 that brightened (control 1 and 2); median +0.100 mag; Mann-Whitney p = 1.6 × 10⁻¹² | DEMONSTRATED with caveat (selection has an arrow of time: stationary red noise gives +0.02 to +0.06, straight interpolation +0.10) |
| The population is new | DISPROVED: Wang et al. 2018 (MNRAS 477, 2943); 4 of their 19 are in the sample |
| J142401.66+295028.4 is a star-forming galaxy with no AGN lines and "the first object deserving a case" | DISPROVED: Wang et al. object 12; BPT composite (MPA-JHU bptclass 3) |
| None of the 13 with pre-2010 SDSS spectra is a clean non-AGN (8 AGN or broad-line, 4 composites, 1 unclassifiable) | DEMONSTRATED (referee) |
| After vetting: 13 already studied or catalogued variable; **28 declining in 2010-11 with no transient literature found**; 55 unchanged within 2010-11 | PROVISIONAL ("no literature found" is not "new"; 24 of 28 are Secrest AGN candidates, 19 Assef; none has an SDSS spectrum) |
| Ten sources "probably off-centre" (AllWISE − CatWISE shift) | DISPROVED/withdrawn: 22 of 131 controls also shift > 1″ (CatWISE component splitting); p = 0.95 |
| The 28 are nuclear | UNTESTED |
| Positive control PTF 10fgz recovered (0.6″ from the supernova, 4.5″ from the nucleus; faded 0.47 mag between visits) | DEMONSTRATED |

### 4. Where it fooled itself
1. **186 versus 116.** Reported on 2026-11-05 as "no excess of coolers": a validated list compared with an unvalidated
   one. 167 of the 168 heated artifacts have AllWISE nb = 2 (the source split in two, each profile fit about 0.5 mag
   fainter than the aperture). Rule added to `docs/EPISTEMICS.md`: a comparison is reported only after both sides have
   had the same checks; until then it is called provisional in those words.
2. **Wang et al. 2018 prior art.** The "best candidate" was already published. Caught by the referee via SIMBAD
   `has_ref`; SIMBAD did link the table, "the earlier miss was not looking". This produced the **Librarian**
   (`src/oddsky/librarian.py`), which is code, not an agent, so that the lookup cannot be skipped.
3. **The Librarian's own blind spots**, found by its referee the same day: proper motion ignored (Barnard's Star at
   its AllWISE-epoch position read "no paper attached"); large catalogues invisible (three of the 31 are VarWISE
   variables); the ADS leg asked only "WISEA J…" names and reported "empty"; "studied" was noise (11 of 11 ordinary
   objects); silent truncation above 1,000 ADS papers; a pole geometry error; three phantom positions in the
   `graham2020_csq` shelf from VizieR sign/typo errors. All fixed in `b00b2ef`; counts moved 8/31/57 → 13/28/55.
4. **"No arrow of time"** was wrong (the later visit is nearer the 2014 baseline).
5. **Quiet-cut argument used the wrong populations** (all red sources, 81% and 93% quiet).
6. **Errors 1.4 times too small** (MAD/√n against the control's own scatter); "45 of 96 significantly" became 37 at a
   fixed 0.15 mag.
7. **A position test adopted without its control**, then withdrawn when the control arrived.
8. A fetch outage once labelled thirteen sources "partial"; rule: a failed fetch is `untested`.

### 5. Unfinished
Optical images and nuclear offsets for the 28; redshifts (2 of 28 have one); pre-2010 state for the 80 without SDSS
spectra; post-2014 light-curve shape; a rate against published TDE and changing-look rates; the same-frame neighbour
control for the other 46 nuclei (IRSA timed out); a time-resolved tool on yearly unWISE coadds so the quiet cut can be
dropped; four sources at |b| < 19° that could be dust-forming novae (J070453.55-425303.0, J153714.70-413353.8,
J175925.99+005955.1, J000646.30+434554.8). The Librarian still cannot see the Transient Name Server, and the shelves
lack Dou 2016, Yang 2018, Stern 2018, Masterson 2024, Sheng 2017 (`src/oddsky/shelves/` holds four: Wang 2018 (14 rows),
Graham 2020 (111), Jiang 2021 MIRONG (137), MacLeod 2019, the last "not yet rebuilt from named tables").

### 6. Sealed predictions
None.

### 7. Reusable tools
- `src/oddsky/librarian.py` (`oddsky librarian RA DEC --epoch`): SIMBAD, NED, ADS, cone catalogues (VSX, VarWISE,
  Milliquas, Secrest 2015, Assef 2018) and shelves; four verdicts (studied, mentioned, catalogued, unlisted). Validated
  as a positive screen: 20 of 20 famous transients and 63 of 63 sample-table positions "studied". Limit: only "studied"
  is a finding; the other three say what was not found.
- `src/oddsky/shelves/` and `scripts/build_shelf.py`.

### 8. External status
Nothing sent. "Nothing here is a claim."

---

## H-0018: which way do binary stars turn?

Files: `hunts/H-0018/README.md`, `PREREGISTRATION.md` (with Addenda A, B), `ASSUMPTIONS.md` (43 assumptions),
`predictions/dr4_handedness.md` and `dr4_handedness_grade.py`, five review documents, 26 scripts, 21 work files;
data and simulations in `~/oddsky-runs/h0018` (not in the repo).

### 1. Question
A clean-slate brief: does a binary star know which way the Galaxy turns, i.e. is the mean direction of binary orbital
angular momentum zero? Prior tests had 252 (Glebocki 2000) and 51 (Agati+ 2015) systems; LISA forecasts carry the
Galactic dipole as an unknown.

### 2. Data and method
- El-Badry+ 2021 wide binaries (Zenodo 4435257; 1,817,594 pairs); `gaiadr3.nss_two_body_orbit` (169,227 astrometric
  orbits, 168,065 `Orbital` or `AstroSpectroSB1`); the Gaia commanded scan law.
- **Statistic.** For a Kepler orbit (r × v)·n = L·n at every phase, so the sign of sky rotation is the sign of L along
  the line of sight. Pairs: y = sign(Δα* Δμ_δ − Δδ Δμ_α*). Orbits: y = sign(BF − AG). Fit **E[y | n] = m + D·n**;
  for a dipole ⟨L̂⟩ = (2/3)D; D_Z < 0 is prograde; m must be zero. Orbit sense against the ecliptic: **A = ⟨y sign β⟩**,
  A < 0 meaning orbits turning the way Earth does are missing.
- Cuts: R_chance < 0.1, RUWE < 1.4, separation > 3″, |z|/σ_z > 3. Split 30% dev, 70% held-out by a hash of the Gaia id;
  held-out opened once by frozen `scripts/final.py` after the second hash at 2026-11-06T06:40:41Z.
- Forward models: `scripts/chiral_sim.py` (Fisher matrix, mirror pairs, real scan law) and a blind `gaiamock` cascade
  (1.44 M orbits in mirror pairs; recovers the true sense 98.9% of the time).

### 3. Results
| result | label |
|---|---|
| Galactic handedness, wide pairs, held-out N = 85,663: D_Z = −1.56 ± 0.69% (−2.3σ), below the 4σ rule; 95% limit \|⟨L̂_Z⟩\| < 1.9%; D = 0 not rejected (p = 0.115) | DEMONSTRATED as an upper limit (referee P(materially wrong) 10%); not a detection |
| Method detects known rotation: Oort B = −11.2 ± 1.6 km/s/kpc from unrelated field pairs (literature −11.9, −13.4) | DEMONSTRATED (referee's derivation) |
| Gaia DR3 astrometric orbits are handed: 77,470 Earth-sense against 90,595; A = −0.0781; −0.0730 ± 0.0044 dev, −0.0803 ± 0.0029 held-out; −0.25 at 340-390 d; raw dipole reads as 24σ, 20° from the south ecliptic pole | DEMONSTRATED (P(wrong) 3%; independent reproduction got −0.0781 ± 0.0024) |
| Sense-dependent parallax errors: ratio 1.30 ± 0.01 at 700-800 d, 1.00 at 200-250 d | DEMONSTRATED |
| Registered tests T2, T3, T5 pass; T1 passes at r = 0.809 | T1 PROVISIONAL (a plain step scores 0.822; dev failed at 0.792; "a coin flip") |
| Explanation (free P, T, e in the fit plus selection cuts) | PROVISIONAL (P(wrong) 20%): the blind cascade gets sign and shape at about 40% of the amplitude; the parallax cut `ϖ/σ_ϖ > 20000/P` dominates near one year (−0.19 with, −0.07 without) |
| "The parallax cut is the main channel" everywhere | DISPROVED as stated (assumption 31): one channel of several; referee's observed-margin estimate gives it 80-90% at 600-900 d, the cascade about 20%. Unresolved |
| Pseudo-circular control: e < 5×10⁻⁴ (e, T fixed) ratio 1.008 ± 0.041 at 700-800 d against 1.652 ± 0.100 for free e | PROVISIONAL (post hoc; tests Gaia's covariance, not fresh data; different selection) |
| Excess orbits are real, not fake: RV-variable 69.0 ± 1.0% against 69.2 ± 0.9% | PROVISIONAL (reaches 8.8% of the excess, G ≲ 13); **UNTESTED above G 13** |
| Tidal prediction near the Jacobi radius | UNTESTED (23 pairs above 10⁵ au) |
| Amplitude; P > 1100 d (A ≈ −0.08, cascade gives half); 450-600 d (half); 50-100 d (A = +0.164 ± 0.037 against +0.02 ± 0.06); half-year reversal | Unexplained, stated as such |
| Novelty: no earlier measurement of the sense asymmetry found in ~75 ADS queries | PROVISIONAL ("a search result, not proof"); mechanism credit to Butkevich 2018 given |

### 4. Where it fooled itself
1. **Thiele-Innes C and H taken as mas; they are au.** Frozen `final.py` has it wrong; the 3D ⟨L̂⟩ in
   `work/final_heldout.txt` is wrong; corrected in `scripts/post_referee.py`. No registered decision used it. Caught by
   the referee's P·Q orthogonality test.
2. **The "Kepler mock" was not a Kepler mock** (no orbits, no catalogue errors): a breach of preregistered control 2.
   The referee ran a real one (gain 1.87-1.90), so "(2/3)D is conservative" became "about right".
3. **Registered 0.5% injection was below dev noise**; a 5% label-flip was substituted and first described as registered.
4. **Shift-catalogue negative control had no power** (435 pairs, +1 ± 15%); reported, not counted as a pass, and a new
   control added (unrelated stars 1-10′ apart: −0.15 ± 0.36%).
5. **Mechanism overclaimed twice**: "the parallax cut is the cause" (fails above ~1100 d, where the observed minimum
   ϖ/σ exceeds the cut), and the two-year peak first read as a sidelobe of the observing window (replaced by a second
   harmonic carried by free e and T).
6. **T1 compared either-sense selection in the model with per-sense selection in the data**; the figure's "1.47" is
   mostly that artefact.
7. **Preregistration hygiene.** "No row had been read" was not strictly true; the hash was local and the first commit
   came after the held-out run; `chiral_sim.py` was edited after freezing (reproduces frozen tables exactly).
8. **Frame spin under-tested**: the README's test had no power; the referee detected the spin at ~13σ. It does not
   change D_Z (−1.56 → −1.55).
9. **Grader bug**: one null `parallax_error` made six forecasts silently FALSE; a Thiele-Innes sign flip would invert
   eight verdicts with no permitted fix. Caught by the final referee before sealing; fixed.
10. **Forecast F1 rested on the wrong model number** before revision (first referee).

What changed: the practice of an assumption register with status per row, a blind independent reproduction by an
agent forbidden to read the hunt, and a final referee read of the sealed text. The dossier itself notes both agents
"are the same kind of model as me", so that is a check on arithmetic, not independent confirmation.

### 5. Unfinished
Faint RV test (LAMOST, APOGEE, GALAH epochs for G > 13, P 600-900 d, margin < 1.5, folded on the Gaia orbit): "the one
direct test left of the spurious reading". A cascade with a realistic population (data have 10% of 600-900 d orbits at
ϖ < 0.7 mas where A = −0.37; the simulation 0.7%). DR4 wide pairs with a spin term. `oddsky paper-check` **has not been
run** on the dossier and "is owed before anything here leaves the repo". Not read: Holl 2011, the Exoplanet Handbook,
the DR4 NSS paper, most Hipparcos work. Small untested omissions in the cascade driver (no 10% transit rejection, no
extra noise at G < 13, a 58 d gap, `skip_acceleration=True` untried).

### 6. Sealed forecast: `hunts/H-0018/predictions/dr4_handedness.md`
Sealed 2026-11-06 19:53 UTC, commit `4697510` (original `4bc4074`), sha256 `1466472d…cd95` (`docs/SEALS.md`; the file in
this checkout hashes to the same value). Third-party date: the repository was public from 2026-11-12. **Graded by Gaia
DR4, release 2026-12-02**, once, by `dr4_handedness_grade.py` on the first DR4 table of astrometric orbit solutions;
resolve by 2027-03-31 or four months after release.

Definitions: sense = sign(BF − AG) × sign(ecliptic latitude); *ratio* = N-weighted mean over unit G bins in 12 ≤ G < 16
of median `parallax_error`, sense +1 over −1, type `Orbital`, ≥ 10 orbits of each sense per bin; A = mean sense for
`Orbital` + `AstroSpectroSB1` (not `OrbitalPoorlyConstrained`).

| | statement on DR4 | DR3 value | P(TRUE) |
|---|---|---|---|
| F1 | ratio at 340-390 d > 1.05 | 1.163 | 0.80 |
| F2 | ratio at 700-800 d exceeds the mean of 600-700 and 800-900 d by > 0.05 | 0.101 | 0.75 |
| F3 | ratio at 600-700 d and at 800-900 d both < 1.10 | 1.212, 1.187 | 0.75 |
| F4 | ratio at 1100-1600 d < 1.08 | 1.181 | 0.75 |
| F5 | A(340-390 d) < 0 by more than 3σ | −0.282 ± 0.027 | 0.70 |
| F6 | ratio at 700-800 d, e < 0.2 minus e ≥ 0.4, > 0.10 | 0.38 | 0.75 |
| F7 | for e < 5×10⁻⁴ at 600-900 d, \|ratio − 1\| < 0.10 | 1.001 | 0.90 |
| F8 | A(600-900 d) > −0.05 | −0.122 | 0.55 |
| F9 | A(1100-3000 d) > −0.03 | −0.064 | 0.55 |

F3, F4, F8, F9 are the ones DR3 fails and carry the risk. F1 and F5 are persistence checks; F7 is "close to an
identity". Ungradeable if DR4 publishes no orbit `parallax_error` (F1-F4, F6, F7) or no signed orientation (all nine).
Known weak points: DR4's cuts are unpublished (5,901,111 rows against DR3's 443,205); the 66-month scan law is a
stand-in; the cascade's DR4 run has 0.6% of 600-900 d orbits near the cut against 21% in DR3 data, so its −0.01 for F8
is unreliable. The wide-pair Galactic test is **not** part of the sealed forecast; the next step is a DR4 rerun with a
spin term (expected limit "well under 1%", from the author's own T^1.5 scaling).

### 7. Reusable tools
All in `hunts/H-0018/scripts/`, none promoted to `src/oddsky/`: `handedness.py` (sense statistic, dipole fit, split),
`chiral_sim.py` (mirror-pair forward model on the real scan law; `--dr4`, `--fix`), `gm_run.py` (gaiamock driver; needs
gaiamock compiled against GSL outside the repo). Methods: A as a systematics meter for any astrometric-orbit catalogue;
the pseudo-circular comparison as a built-in control; the Oort recovery as proof a pair statistic detects a 1-5%
rotation. Validated on DR3 only; catalogue P is 26-46% wrong for true P > 1100 d in the cascade.

### 8. External status
Not sent anywhere; "this dossier is not ready to leave". No expert has seen it. The README says "a specialist may
recognise much of it at once."

---

## H-0019: two points per star

Files: `hunts/H-0019/README.md`, `PREREGISTRATION.md` (commit `3cc2f73` original hash, sha256 `c962ca46…670ac3`), four
review documents, 18 scripts, 26 work files; raw downloads in `~/oddsky-runs/h0019` (394 MB).

### 1. Question
Opened 2026-11-09, the day an advising astronomer said on a call that Hubble's automatic multi-visit catalogues are
"tragically underused" and that most extragalactic AGB stars have "two data points for each of them, and that's not
enough to say much about them". The hunt reads the second sentence as a population question: among stars brighter
than the red-giant tip, is the fraction that changes by more than 0.3 mag between two visits the same in every galaxy?

### 2. Data and method
- 262 galaxies within 4.5 Mpc (Karachentsev+ 2013) probed; 46 had ≥ 300 stars with repeat ACS/WFC F814W; 10 large ones
  fetched as 0.05° tiles to 0.2° (added after registration). Hubble Source Catalog v3 `MagAper2` (AB, 0.15″) via
  `oddsky.data.hsc`; the catalogue stops around 2017-08.
- Detections: `Flags = 0`, 0.85 < CI < 1.30, one detection per image. Tip: Sobel edge if significance ≥ 4 and within
  0.5 mag of the distance prediction, else the prediction.
- Pairs: one long pair per star (first and last, lag ≥ 100 d), one short pair (closest two, < 10 d); the median
  difference of each image pair (≥ 30 stars) removed.
- Boxes: AGB = red, 0-1 mag above the tip; RGB control = red, 0-0.5 mag below; blue control = blue, 0-2 mag above.
  A galaxy enters with ≥ 50 long pairs in both the AGB and control boxes.
- **Estimator**: **E_x = f_AGB(|d| > x) − f_RGB(|d| > x)** on long pairs, x = 0.3 (primary), binomial error
  **se = sqrt(f₁(1 − f₁)/n₁ + f₂(1 − f₂)/n₂)** (`src/oddsky/analysis/twopoint.py: excess`). The control removes shared
  photometric noise and is itself slightly variable, so any reference must subtract the same box.
- Registered reference: OGLE-III LPVs in central LMC and SMC boxes with Gaia DR3 members as denominator, sampled at two
  random times as sums of up to three sinusoids. Replaced after the referee by pairs of **real OGLE-III I-band
  observations** 150-2,500 d apart for 22,564 LMC and 9,092 SMC variables, with 0.043 mag noise.

### 3. Results (numbers after the 2026-11-10 re-fetch unless marked "first fetch"; the README body is **not rewritten**)
| result | label |
|---|---|
| T1: pooled E₀.₃ = 0.0341 ± 0.0017 (20.7σ), 21,494 stars, 14 galaxies (first fetch 0.0343 ± 0.0020, 17.5σ, 15,145 stars, 13 galaxies) | DEMONSTRATED (first-fetch value reproduced exactly by the referee; survived mismatch, neighbour and box-selection attacks) |
| Rediscovery of Yuan+ 2017 Miras in M33: 76 of 107 change by > 0.3 mag (first fetch 65 of 91, against 2.9% of other stars of that brightness) | DEMONSTRATED (after the offset fix) |
| T2 noise: pass (blue control 1.41%, limit 1.5%; first fetch passed "by one star") | PROVISIONAL (knife-edge; the sample grew while the tests were watched) |
| T3 lag control: failed on first fetch (0.0017 ± 0.0007), passes on complete data (0.0012 ± 0.0007) | PROVISIONAL (same reason) |
| T4 universality window 0.007-0.042: pass | PROVISIONAL (window was built from the sinusoid reference) |
| **T5 luminous galaxies score higher: FAIL** (0.0338 ± 0.0019 against 0.0338 ± 0.0035; Spearman ρ = −0.34, p = 0.24) | DISPROVED as a preregistered prediction; its premise (SMC below LMC) is mostly a colour-cut effect |
| LMC 0.0366 ± 0.0013, SMC 0.0244 ± 0.0015 from real light curves | DEMONSTRATED (second referee: 0.0368, 0.0242) |
| "The pooled Hubble value matches the LMC" | DISPROVED: noise-matched, clean fields are 2.3σ above and the pool 2.0σ below; "two offsets of about 2σ in opposite directions cancelling" |
| M33 and NGC 300 exceed the LMC | DISPROVED: an artefact of the low sinusoid reference; M33 1.4σ, NGC 300 2.8σ and concentrated in its centre (7.4 ± 0.9% inside 1.37′) |
| Galaxies differ (χ² = 55.9 for 12 dof; 28.2 for 5 under PSF photometry) | DEMONSTRATED as a difference; cause UNTESTED (colour mix, age, crowding, tip placement) |
| PSF photometry (ANGST DOLPHOT) confirms 77 of 90 large changes (86%) and changes the excess by 0.000 ± 0.004 | DEMONSTRATED on five fields; "PSF raises the excess" DISPROVED |
| M31 registered value 0.068 ± 0.002 from 55,598 stars | DISPROVED as comparable (tip misplaced; incomplete fetch, never re-fetched) |
| M31 inner galaxy varies 3-5 times more than the LMC by this measure (23% inside 0.25° against 9% at 1-2°) | PROVISIONAL (referee: ~65% astrophysical; ≤ 20-25% a metallicity effect on pulsation) |
| Any metallicity dependence | UNTESTED (no metallicity is in the analysis). The ρ = 0.82 ordering of seven values is post hoc; ρ = 0.16 with the three set aside |
| 399 single-star large changes (first fetch 282) | PROVISIONAL candidates; Librarian saw only the first 282: 173 unlisted, 75 catalogued, 30 mentioned, 4 studied; 112 of 249 never checked against a variable-star index |
| HCV misses this sampling: flags 4 of 33 stars that changed across IC 10's 2002/2005 gap | PROVISIONAL (one galaxy) |

### 4. Where it fooled itself
1. **The sinusoid-model excess.** The preregistered reference (sinusoids of catalogued amplitudes) gave LMC 0.0272, SMC
   0.0138; real light curves give 0.0366 and 0.0244, a third higher. The apparent excess of M33 and NGC 300 "came from
   it". Signalled by the M33 Miras exceeding the single-sinusoid prediction (65 against 55 ± 3, 2.4-2.9σ) once matched
   correctly; the first referee called for the experiment. Rule stated: "Any forecast for a few-visit survey should
   draw from real light curves." **Not carried into the module**: `twopoint.simulate_two_visits` is still the sinusoid
   simulator, with no warning in its docstring, and there is no real-light-curve reference builder in `src/oddsky/`.
2. **M33 rediscovery match invalid.** Hubble positions are offset from Yuan+ 2017 by (−0.45″, −0.14″); matching at 0.5″
   without removing it gave about 30% chance matches (25.6 of 83 per shifted trial) and the opposite conclusion.
   Caught by the referee. Tool response: `twiceseen.tie()` finds a coarse shift first and reports a shifted-position
   chance rate.
3. **M31 tip misplacement.** `tip_edge` returned 21.65, at the limit of its ±0.5 window; the published tip is about 21.2
   in this system (the prediction, 21.18, was right). 83% of the "above tip" box was below the tip; E runs from −0.07
   to +0.094 as the tip moves 20.6 to 22.0. Same failure for M81 and probably IC 10 (edge 0.48 mag from prediction).
   Caught by the third referee. Fix: `tip_edge` now returns significance 0 for an edge in the first or last bin
   (`twopoint.py` lines 33-38). Still owed: normalising the Sobel response so a smooth rising function has no maximum.
4. **Lost rows in the Hubble catalogue client.** The MAST HSC service's `page` parameter has no stable order
   (`sort_by` is ignored), so any query longer than 50,000 rows lost rows at random: about a fifth to a quarter of the
   larger catalogues (IC 2574: 73,982 stored against 91,270). Not caught by any referee of H-0019; found by H-0020's
   tool because a quarter of bright isolated stars were missing "at every brightness and stellar density", which
   crowding does not do. Fix: `hsc._pages` halves the right-ascension slice instead of paging and raises `Truncated`.
   H-0019 was re-run; conclusions unchanged, the largest move is NGC 300 by 1.2σ.
5. **"Matches the LMC"** in the note for the advisor (item 3 of section 3 above); the phrase passed `paper-check`
   (11 statements, 0 failures) because the numbers were right and the words were wrong.
6. **Post hoc and moving targets.** T2 and T3 changed sides as galaxies were added (no file records the ten-galaxy
   run); the headline galaxies entered after registration; the "clean field" cut (< 0.05 mag; M33 at 0.048 in, KKH 37
   at 0.052 out) was chosen after seeing the data; "refereed" was written before any referee report existed.
7. **The control is partly signal**: in M33 the reddest third of the control box scores 5.0%; in M31 the control holds
   7.7% large changes.
8. **Literature values from memory**: M31's tip (McConnachie+ 2005) and the metallicities in the third referee report
   are "from memory, to be checked". No record that they were.

### 5. Unfinished
- README body not rewritten for the complete data; **M31 never re-fetched** (disk nearly full; three tiles truncated at
  exactly 50,000 rows).
- Colour-matched Cloud reference split into O-rich and carbon stars (flag already in `work/lmc_population.csv`); M31
  with the tip fixed per colour, reporting raw fraction by radius; M32 and the M31 bulge against OGLE Galactic-bulge
  variables.
- DOLPHOT on NGC 2403, NGC 1313, NGC 4244, NGC 7793 (ANGST has one of two visits).
- Tool fixes owed: report the share of stars dropped for lack of colour (29% in NGC 300, 39% in NGC 1313; 11.6% in M31
  and those vary more); bootstrap error and colour-matched option in the reference builder; the Gaia box query is not
  in the repo; errors from image pairs when χ² per dof exceeds 1.
- 117 new candidates (399 − 282) unseen by the Librarian; VSX unreachable for 115 rows.
- Advisor suggestions not done: moving nebulae and light echoes between visits; asteroids in mixed data.
- OGLE-III spans 2,780 d, short of M33's median lag of 4,592 d.

### 6. Preregistration
T1-T5 as above, fixed before any long-lag pair above the tip was computed; departures listed in the addendum. No
forward-looking sealed prediction.

### 7. Reusable tools
- `src/oddsky/data/hsc.py`: `summary()`, `visits()`, `pairs()`; HSC v3, AB aperture magnitudes, no aperture correction.
- `src/oddsky/analysis/twopoint.py` (`tests/test_twopoint.py`): `tip_edge`, `star_pairs`, `remove_zero_points`,
  `excess`, `simulate_two_visits`. Validated regime: ACS/WFC F814W, uncrowded fields with control scatter < 0.05 mag,
  lags 100-6,000 d, stars within 1 mag of the tip. Known limits: aperture blending shrinks changes in crowded discs;
  E depends on tip placement, colour cut, and a control that contains real variables; binomial errors understate
  field-to-field scatter (NGC 300 χ² = 16.7 for 8; M31 164.9 for 112 image pairs); the bundled simulator is the
  sinusoid model known to be a third low.
- Cloud reference populations (`work/lmc_population.csv`, `smc_population.csv`, `reference_real.csv`).

### 8. External status
"Nothing here has been sent anywhere." A note for the advisor was drafted and refereed
(`hunts/H-0019/drafts/note_for_review.md` and `_claims.py`; all of B1-B9 applied) and then **deleted from the tree** in
`4944f24` ("advisor no longer named"); it survives only in git history. The only feedback from the advisor in the repo
is the call quoted in this README.

---

## H-0020: twice-seen

Files: `hunts/H-0020/README.md`, `reviews/claude-referee-2026-11-10.md`, `reviews/tonight-page-review-2026-11-11.md`,
2 scripts, `atlas/` (parquet, 200-row sample, `galaxies.csv`), 21 work files. No figures.

### 1. Question
The advisor named two costs: artificial-star tests ("you have to do that yourself every time manually") and that nobody
has put all AGB data in one place with its quality. Can a deeper, sharper catalogue of the same sky stand in for part of
an artificial-star test, and can the result be attached to every star in an AGB table?

### 2. Data and method (`src/oddsky/analysis/twiceseen.py`, command `oddsky twice-seen TRUTH TEST`)
- Truth: ANGST DOLPHOT good-star catalogues, F814W (Dalcanton+ 2009). Test: short ANGST visits (part A) and HSC v3
  summary (part B), fetched to 1.3 mag below each tip.
- `tie()`: coarse shift from a 2-D histogram of offsets (brightest 6,000 stars, search 3″), iterated affine fit, then
  a cubic in position; matches within 0.07″ (0.10″ in part B); `n_chance` from a 3″ shift. Raises if matches
  < 3 × chance ("not the same sky, or mirrored").
- Common sky: convex hulls shrunk by 0.97, or occupied 8″ cells; detector gaps removed where a truth star is farther
  than max(1″, 6 × median nearest-neighbour distance) from any test star (this "can only raise completeness").
- **Completeness per magnitude bin (0.25 mag) and crowding class: c = (k/n − p)/(1 − p)**, k of n truth stars found, p
  the chance rate in that bin from the 3″ shift; error sqrt(max(c(1 − c), 1/n)/n); bins with n < 20 dropped.
- Also per bin: `displaced` (nothing within the match radius, something within 0.25″), median offset test − truth,
  scatter 1.4826 × MAD, gross-error rate (|dmag| > 0.3), `valid` (bin not fainter than the truth's horizon).
- Crowding: number of other stars within 0.5″ no more than 1 mag fainter; "isolated" = 0. `mag_max` grades only bright
  truth stars while still counting fainter ones as neighbours.
- `horizon()`: faintest 0.25-mag bin with median truth S/N ≥ 10, else 1 mag brighter than the luminosity-function
  peak ("a guess"). `limit()`: magnitude where completeness first falls through 0.5.
- Zero point: median dmag of found, isolated stars in the brightest quartile.

### 3. Results
| result | label |
|---|---|
| Simulation returns a planted half-recovery magnitude to 0.01 mag, planted scatter and zero point; refuses different or mirrored fields (`tests/test_twiceseen.py`) | DEMONSTRATED in simulation only |
| Short against long visit: half-recovery at F814W 26.91-27.28 (Vega) in five fields | Garland and M81 (truth S/N 17 and 28 there) PROVISIONAL measurements; the other three "uncertain in both directions" |
| HSC against PSF photometry, 39,074 truth stars in five fields: above tip isolated 99.3% recovered, scatter 0.042, gross 1.2%; up to 1 mag below, crowded 91.8% recovered, 6.2% displaced, offset −0.060, scatter 0.110, gross 10.0% (range 1.4-13.3%) | PROVISIONAL (post-referee numbers, **not refereed again**; five fields; pooled card mostly one field) |
| Point-like cut (CI 0.85-1.30) cuts gross errors to 0.4-1.1% and keeps 60-87% of stars | PROVISIONAL (same) |
| HSC aperture magnitudes are 0.69-0.71 mag fainter than DOLPHOT Vega in every field | PROVISIONAL |
| HSC is too bright next to neighbours (gross errors 12% too bright against 0.2% too faint) | DEMONSTRATED by the referee (three tests favour HSC as the source of the offset) |
| The tool found the HSC paging data loss | DEMONSTRATED (referee confirmed the fix) |
| Agreement with a real artificial-star test | **UNTESTED** (every VizieR mirror tried on 2026-11-10 was down or lacked the table) |
| Equal-resolution bias: completeness overstated by 2.5 points for bright stars, 6-8 points a magnitude above the limit | PROVISIONAL (referee's simulation only) |
| AGB atlas v0: 76,986 red stars in 42 galaxies, 55,183 with a pair > 100 d apart; 5.3 ± 0.2% of isolated stars up to 1 mag above the tip change by > 0.3 mag against 4.5 ± 0.2% of crowded (2.4σ) | PROVISIONAL (quality columns pooled from five galaxies onto 37; a placeholder) |

### 4. Where it fooled itself
The referee "found four of my readings wrong and two bugs":
1. **Circular physical check** (C1, blocking): "half-recovery lands at S/N 4.5-5.2, just above the cut at 4" used the
   short visit's own S/N. Replaced with S/N predicted from the long visit scaled by exposure time; it then holds in
   three fields and fails in M81 (6.4) and IC 2574 (8.8).
2. **IC 2574 explanation pointed the wrong way** (C2): attributed to equal-depth bias; it is the second filter (recovery
   near the limit falls from 78% to 59% from the bluest to the reddest quarter).
3. **A chip gap inside the "common sky"** (B3): the convex hull kept the short visit's detector gap, holding 4-6% of truth
   stars in two fields. Fix: the `gaps` heuristic.
4. **"Lower bounds on depth" is not a bound** (B7); the horizon now uses truth S/N when available.
5. **Crowding computed after cutting the truth catalogue** (D1): the "isolated" class below the tip was 29% crowded
   stars. Fix: `mag_max`.
6. **"Recovered" mostly measured centroid displacement** (D2). Fix: the `displaced` column.
7. **The atlas attached the wrong card** (D6): the all-sources card on stars selected with the concentration-index cut
   (the right rows say 54-84% recovered, not 89-99%). Corrected, unrefereed.
8. **Equal-depth bias is really equal-resolution bias** (B8).
9. Prior art in the README is "named from memory and not searched"; no search for an existing HSC-versus-DOLPHOT
   comparison was made.

The Tonight page review filed in this folder (`tonight-page-review-2026-11-11.md`, a site feature, not this hunt)
found five blockers before shipping: observer shares wrong by up to 20×; "last measured N days ago" measuring the age
of the archive copy; two stars wrongly said to be absent from VSX; an eclipse ask the case itself calls unobservable
(OS-0015); and an ASASSN-21qj note that would spoil its own grading. A re-check after the rewrite left R1-R6.

### 5. Unfinished
Comparison with ANGST's published artificial-star completeness; a magnitude tolerance in matching (a blend's fainter
member counts as "found"; crowded completeness overstated by 4-7 points at 0.10″); a colour axis; `tie()`/`quality()`
do not refuse overlapping but untied catalogues (B2); remaining silent row-loss paths in the client (E2); the two
densest NGC 300 fields were refused by the tool; the atlas crowding class agrees with the card's only 61-68% of the
time; three `tip_soft` galaxies; M31 left out; no infrared, no periods except M33's 138 Miras; the newer per-visit
Hubble catalogues "if they are what the advisor meant"; Spitzer and JWST joins; figures.

### 6. Sealed predictions
None.

### 7. Reusable tools
`src/oddsky/analysis/twiceseen.py` (`tie`, `inside`, `covered`, `crowding`, `horizon`, `quality`, `limit`),
`tests/test_twiceseen.py`, `oddsky twice-seen`. Validated: simulation; five ANGST fields at F814W; HST-on-HST at
0.07-0.10″. Known limits (module docstring): relative to the truth catalogue and valid only above its horizon; blind
to stars both miss; overstates completeness at equal resolution; position-only matching; no colour axis; weights by
the real luminosity function and spatial distribution, so it cannot answer for a population that is not there.
Product: `hunts/H-0020/atlas/agb_atlas_v0.parquet`.

### 8. External status
"Nothing here has been sent anywhere." The referee's judgement: "Not ready to show an astronomer as written. Fixable in a
day"; the fixes were made and not re-reviewed.

---

## Related cases and documents

- **OS-0036** HM Sge (`cases/OS-0036`, status observation): opened in the H-0016 session; the 2022-2025 fade is already
  published (Ikonnikova+ 2026; Goldman+ 2022), stated in claim C8. Four sealed predictions (above).
- **OS-0037** BD+28 4177 (`cases/OS-0037`, status observation): hypotheses Be disk 0.50, transient dust 0.30, not on the
  star 0.03; one sealed DR4 prediction; claim C6 notes one 2021 May NEOWISE visit 0.08 mag bright in both bands.
- **OS-0033, OS-0034, OS-0035** (status reproduced) belong to H-0012/H-0013, not these hunts: a 5.4-yr infrared
  repeater in NGC 4945 (next peak ~2027.5), a ~10-yr WR 140-like source in NGC 3344 (next ~2033), two eruptions 14 years
  apart in M81. None carries a registered prediction in its `predictions` list despite stated expected dates.
- **`docs/papers/RNAAS_OS-0014_draft.md`**: "DRAFT, not submitted"; three references still marked `[verify]`; repository
  URL is a placeholder.
- **Briefs** (`docs/briefs/`): the 2026-10-28 brief on OS-0014, OS-0015, OS-0013 is recorded by commit messages as sent to
  the advisor ("the 27 October draft was never sent"). `followup_2026-10-30.md` was fact-checked
  (`followup_2026-10-30_review.md`: "Send after the fixes below", 17 fixes); the repo does not record whether it was
  sent. `spectra_request_2026-10-28.md` asks for spectra of three H-0005 stars; no recipient or reply recorded.
  **No written reply from the advisor exists in the repo**; the only feedback is the 2026-11-09 call quoted in H-0019.

---

## Cross-cutting observations

### Recurring failure classes
1. **An asymmetric comparison read as a result.** 186 unvalidated against 116 validated (H-0017); pooled Hubble at one
   noise level against an LMC reference at another (H-0019); M31 in a misplaced box against everything else; PSF and
   aperture values at different epochs. The rule exists in `docs/EPISTEMICS.md` since 2026-11-05 and the class recurred
   on 2026-11-09 and 11-10.
2. **A reference model simpler than the thing it stands for.** Sinusoids for Miras (a third low); a "Kepler mock" with
   no orbits; a Fisher matrix for a pipeline (40% of the amplitude); Gaussian noise for blending.
3. **Silent data loss or corruption in plumbing.** HSC paging; a merge on designation; 19-digit ids as floats; NaN
   read as FALSE in the grader; ADS truncation at 1,000; M31 tiles at exactly 50,000 rows; a fetch outage labelled
   "partial". Each was caught by an outside check, never by the code that had the bug. The HSC loss survived three
   referee passes on H-0019 because referees recomputed from the same downloaded files.
4. **Novelty asserted before the lookup.** BD+28 4177's variability record; Wang et al. 2018; the Butkevich 2018
   mechanism; twice-seen's prior art still "named from memory". The Librarian fixes the positional case only; it does
   nothing for method novelty (H-0018, H-0020).
5. **Estimators that return an answer at the edge of their window.** `tip_edge` (M31, M81, IC 10); `horizon()` from a
   luminosity-function peak; the ±10 d ZTF median.
6. **Selection read as physics.** 96 : 13 (the quiet cut); "no arrow of time"; SMC below LMC (a colour cut); T5.
7. **Positional matching without a bulk-offset fit or a chance rate.** Yuan+ 2017 (0.48″); the CatWISE position test.
8. **Passing receipts over wrong words.** `paper-check` passed "matches the LMC" and "w1mpro in none". It verifies
   numbers against tables, not the sentence's criterion or the table's correctness.
9. **Stale text after a correction.** The H-0019 README body still carries first-fetch numbers under a correction
   banner; referee numbers likewise; the H-0016 README still says the catalogue-wide list is in section 4c "when it
   lands" after it landed.
10. **Post hoc choices and watched tests.** Clean-field cut, the tiled galaxies, T2/T3 flipping, ρ = 0.82 from seven
    chosen values, pseudo-circular control selected on a fit outcome.
11. **Same-model review.** Every referee, reproducer and literature reader is a Claude session. H-0018 says so
    explicitly. No human expert has reviewed any of the five hunts; the single external artefact is AAS83275.

### Things never measured
- Whether the AllWISE failure contaminates published work: no cross-match of the 631 (or the ~8,000) against VarWISE,
  CatWISE motion candidates, AllWISE high-proper-motion lists or "vanishing star" samples, although the bad entries
  carry spurious motions of median 847 mas/yr.
- The AllWISE failure outside 8 ≤ W1 ≤ 14.5, at |b| < 10°, in W3/W4, or in the earlier All-Sky release that uses the
  same duplicate-resolution rule.
- The efficiency and rate of one-visit mid-infrared fades (the PLAN's "constraint even if null" was never delivered).
- Nuclear offsets, redshifts and luminosities for the 28 H-0017 decliners; any rate.
- Faint (G > 13) orbit reality in H-0018; the tidal regime; the amplitude gap.
- Any metallicity in H-0019; the fraction of variable AGB stars in a colour-matched, O-rich/C-rich-split reference.
- twice-seen against a real artificial-star test; its behaviour with truth from a different telescope.
- Whether the AllWISE inter-visit offset (+0.045/+0.049 mag, undocumented in the Supplement per the referee) is
  position-, time- or magnitude-dependent.

### The five highest-value unexploited leads

**1. Gaia DR4 on 2026-12-02: grade, then rerun on the real scan law.** This is the only prospective test among the five
hunts and it is four days away. Nine sealed forecasts with a tested grader; F3, F4, F8, F9 are genuinely at risk.
DR4's `epoch_astrometry` gives the real 66-month scan law, removing the forecast's largest stated weakness, and the
wide-pair test with a spin term should take the Galactic limit from 1.9% to "well under 1%". The sense statistic A is
a one-line systematics meter any DR4 user can apply, and the dossier has had no expert reader and no `paper-check`.
Also due the same day: OS-0037 P1, OS-0036 P2. Worth preparing before release: the DR4 column mapping, the join to
`gaia_source`, and the faint-RV cross-match (LAMOST/APOGEE/GALAH), which is the one test that could still overturn the
"real orbits" reading.

**2. Rescue AllWISE photometry from the Reject Table at catalogue scale.** The note proves the mechanism for 19 of 46 and
gives a rate that is explicitly a lower limit resting on 2MASS as arbiter. `allwise.best_duplicate()` already encodes
the criterion (within 3″, `use_src = 0`, SNR ratio ≥ 3, frame fraction ≥ 0.9). Running it over the 31,549 two-test
failures (or all 506,437 pulled rows) would (a) replace the 2MASS arbiter with a direct one, (b) turn the 631-row list
into a correction table with the right magnitudes and positions, (c) show whether the 14,169 undecided entries are the
same failure, and (d) test the Tile clustering (204 of 631 in 10 Tiles), which points at a per-Tile cause nobody has
looked at. The natural companion is a cross-match against published AllWISE-based motion and variability samples.
This is the strongest candidate for a follow-up paper because the first one is already with a journal.

**3. Validate twice-seen against a real artificial-star test, then use it where no quality model exists.** The
tool's central claim is untested for lack of one table. PHAT (Williams+ 2014) publishes artificial-star results and
DOLPHOT photometry for M31, and HSC covers the same fields: one field settles whether the curves agree and by how
much the equal-resolution bias matters. After that the method transfers wherever a sharper catalogue overlaps a
coarser one, and the direction of the bias is favourable when truth is sharper, not merely deeper:
- HST or JWST DOLPHOT as truth for ground catalogues (Legacy Survey DR10, Pan-STARRS, DECam, SkyMapper) in Local Group
  dwarfs and in globular-cluster outskirts.
- HST as truth for Gaia in crowded fields (a completeness-by-crowding card for Gaia DR4).
- Spitzer GLIMPSE/SEIP (2″) as truth for AllWISE and unWISE/CatWISE (6″) at low latitude: a crowding card for the very
  catalogue H-0016 found faulty, and a route to extending H-0016 below |b| = 10°.
- VVV/UKIDSS as truth for 2MASS; Euclid or Roman as truth for Rubin.
- The newer Hubble per-visit (HAP) catalogues, which may be what the advisor meant, graded against HSC and DOLPHOT.
Needed first: a magnitude tolerance in the match (cheap, and the referee measured the cost of its absence at 4-7
points), a colour axis, and a truth catalogue from a different instrument in the test suite.

**4. Make the two-epoch population estimator a general instrument, with a real-light-curve reference in the package.**
E_x with an in-image control is not specific to AGB stars or Hubble. Concrete extensions:
- Put a real-light-curve sampler in `twopoint.py` (OGLE pairs at arbitrary lag and noise, with bootstrap error and
  colour and O-rich/C-rich options). The module currently ships only the model shown to be a third low.
- The decisive M31 test the referee named: tip fixed per colour, raw fraction by radius, compared with OGLE
  Galactic-bulge LPVs. The inner-M31 factor of 3-5 over the LMC is the largest unexplained signal in H-0019 and its
  catalogue was never re-fetched after the paging fix.
- Other HSC instruments and filters already served by `hsc.py` (WFC3/IR F110W/F160W, where blending and TiO effects
  differ), and other boxes: red supergiants, the instability strip (a Cepheid fraction), luminous blue stars.
- Other two-epoch archives: Spitzer DUSTiNGS and SAGE epochs; SDSS against Pan-STARRS or Legacy Survey; 2MASS against
  VVV/UKIDSS; and the WISE gap itself, where H-0016's AllWISE and NEOWISE magnitudes for 176.9 M sources are a
  two-epoch sample waiting for a control-subtracted statistic by class (Be stars losing disks, AGN fading, YSOs),
  provided the `allwise_fit` check is applied first.
- A few-visit forecast for Roman, which the README names and nobody has run on the real-light-curve reference.

**5. Cheap spectra that settle named objects.** Three O/B stars with a vanished 2010-11 excess and no emission-line
record (BD+28 4177 at G = 9.85; TYC 3206-797-1; J084706.89-621729.2) are within reach of amateur spectrographs, and
one Hα spectrum each discriminates disk from dust better than anything in hand; the Be-sweep table also gives nine
catalogued Be stars as a ready comparison set. LEDA 1815030 (r = 16.5, already declining at 0.5 mag/yr inside 2010)
and the 28 H-0017 decliners need one classification spectrum each to separate fading AGN from Wang-type echoes;
the four at |b| < 19° may not be galaxies at all. These are the items an outside observer can act on without
trusting any of Oddsky's statistics.

Runners-up: the undocumented AllWISE inter-visit offset as a calibration note; the 425 unclassified one-visit fades as
a long-period eclipsing-binary list once the in-dip ZTF test is run on all 214; the 399 Hubble single-star candidates
against galaxy-specific variable lists; registering the stated next-peak dates of OS-0033/34/35 as predictions.
