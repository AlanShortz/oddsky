> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Digest: hunts H-0010 to H-0015 (written 2026-11-28)

Scope read in full: every `.md` under `hunts/H-0010`, `H-0011-pilot`, `H-0012` (README, 4 reviews, TNS packet summary), `H-0013`,
`H-0014` (README, forecast, grader, dry-run summary), `H-0015` (README, forecast, grader); `infra/gcp/README.md`; `docs/SEALS.md`;
`case.yaml` of OS-0020 to OS-0035; `src/oddsky/dr4day/{config,catalogue,lightcurves}.py`, the reader half of `astrometry.py`,
`src/oddsky/data/gaia_epoch.py`; key JSON/CSV tables in each `work/`; commit bodies. Skimmed only: other source modules, scripts,
`hunts/H-0012/drafts/tns_OS-0030_validation.md` (headings), test names. **Not done:** no test, pipeline or grader was re-run today;
nothing here is independently recomputed except file hashes, row counts and git diffs.

Labels. **DEMONSTRATED** = re-derived by a separate pass with its own code/data fetch (a referee or check agent), or confirmed by a
second instrument; note that every "independent" pass is another Claude session in the same project, except K. De's email on
OS-0030 and A. Meisner's permission. **PROVISIONAL** = one analysis, not re-derived. **DISPROVED** = withdrawn in the repo.
**UNTESTED** = stated, no test on file.

Commit hashes quoted inside hunt documents (e.g. `47f90fa`, `037660b`) are pre-publication hashes; the history was rewritten once
on 2026-11-12 (`docs/SEALS.md`, `docs/commit-map.tsv`). Hashes below are the current ones.

---

## H-0010: Gaia's unpublished lenses

Files: `hunts/H-0010/README.md`, `reviews/claude-referee-2026-11-01.md`, `reviews/atlas-2026-11-01.md`, `work/gaia_ml_unpub.csv`,
`work/verdicts.csv`. Commits: `7384d32` (2026-11-01, hunt + referee), `4e64b8c` (ATLAS follow-up).

**1. Question.** Gaia DR3's classifier (`gaiadr3.vari_classifier_result`) labels 254 sources MICROLENSING; 187 are in
`gaiadr3.vari_microlensing` (363 rows), 67 are not. Oddsky's blind NEOWISE hunts (H-0008/9) had independently found three of the 67
(OS-0026, OS-0027, OS-0029). What are the other 64?

**2. Data and method.** Gaia DR3 epoch photometry (2014-07-25 to 2017-05-28) for all 67 plus 3 neighbours; NEOWISE single exposures
within 3"; ZTF 2018-25 for 26 northern sources (repeat test only); novelty lists (OGLE EWS, KMTNet 2016-22, Mróz 2019, Gaia alerts,
TNS at 60", SIMBAD, VSX). Joint G/BP/RP point-lens fits (`oddsky.analysis.lensing.Problem`, static and parallax) against Pearson VII /
FRED shapes by BIC; colour test k = (f_BP−1)/(f_RP−1); hand verdicts with P(lens). ATLAS reduced-image forced photometry for 8.
Laptop only; no cost recorded.

**3. Results.**
- Funnel of the 67 after the referee: 28 catalogued OGLE/KMTNet lenses (incl. Gaia16aye) + 3 Oddsky cases + 1 already-published
  candidate (J182124 = OGLE BLG783.17.33659, Mróz+2020 table B2) + 20 unpublished first-pass candidates (9 at P ≥ 0.4, 10
  inconclusive, 1 killed) + 8 inconclusive + 7 not lenses. **DEMONSTRATED** as a re-fetch: the referee's epoch photometry matched
  to max |Δmag| = 0 for all 21; the 67 are reproduced again by the H-0014 dry run.
- Three "strong" candidates: J174618.09-253631.3 (P 0.75; APOGEE metal-rich bulge giant, NEOWISE peak ×7.6-11.4 in W1),
  J173332.42-421445.1 (P 0.75; parallax lens t0 2014 Aug 4, tE ~140 d, k = 1.003 ± 0.037), J072830.43-204112.5 (P 0.60; Be star
  disfavoured). **PROVISIONAL** as lenses: only J173332 (ΔBIC +45) and J072830 (+34) prefer a lens over a generic bump with a
  working shape fit; for J174618 a Gaussian beats the lens by ΔBIC 14 on 4 Gaia points. Events being real and on the star:
  DEMONSTRATED (scan-angle/FoV-pair test for all 21; NEOWISE centroids for 4).
- J200958.93+321427.9: ATLAS o ×1.29 ± 0.04 on 2015 Dec 6-9 vs ×1.31 predicted. Event **DEMONSTRATED** (third instrument); lens
  nature PROVISIONAL (P 0.45; lens = asymmetric bump, ΔBIC +0.7).
- Expected real lenses among the 20: ΣP = 7.5 (7.45 after ATLAS). **PROVISIONAL**: a sum of judgements; the referee says for 16 of
  21 "P reflects the classifier label and the prior".
- "Where surveys were looking, 18 of 19 classifier single events are catalogued lenses": **UNTESTED by the referee** ("I did not
  re-verify the 18/19 number") and judged not transferable (impostor rate outside survey footprints ≥ 28%).
- Gaia-only fit calibration on 27 catalogued lenses (t0 within 6 d median / 17 d at 80%; static tE 0.59-1.43× survey): PROVISIONAL
  (not re-derived).
- ATLAS lessons: 6 of 8 baselines undetected; ATLAS/Gaia flux scale 0.45-0.7 for red stars; control J182124 seen only at 2.7σ.
  PROVISIONAL (single pass, own code).

**4. Where Oddsky fooled itself.**
| what | caught by | root cause | change made |
|---|---|---|---|
| "NEOWISE ×7.3 vs ×7.1 predicted" for J174618 (headline agreement) | referee | ×7.1 from a fit with blend fraction fs_G pinned at the 1.5 bound; ×7.3 used a 6" neighbour's blend as baseline | claim withdrawn in README; P 0.85 → 0.75 |
| fs at a bound in 20 of 21 fits ("the H-0008 pitfall" again); tE ranges 188-456 d were fs ≈ 0.04-0.07 solutions | referee | `lensing.Problem` allows 0.02 ≤ fs ≤ 1.5 | README corrected. **Code not changed**: `src/oddsky/analysis/lensing.py` lines 100-101 still bound 0.02-1.5; `dr4day/lightcurves.py` only records `lens_fs_at_bound` |
| "lens beats every shape by ΔBIC 78 / 330 / 12,633 / 1,303" | referee | `shape_fit` optimiser failed (shape χ² 1.7-28× lens χ²) | claims dropped. **Code not fixed**: the same `shape_fit` was copied into `src/oddsky/dr4day/lightcurves.py`; the H-0014 DR3 dry run reproduces ΔBIC 12,640.5 (J174656), 1,303.1 (J184837), 296.3 (J200958), 217.4 (J072830) in `hunts/H-0014/dryrun_dr3/summary.md` |
| colour labels: 2 "untested" were chromatic at 4-5σ (J172020, J180313); 2 "achromatic" unjustified | referee | BP/RP clip conditioned on G removed an informative point (J182811 at peak) | verdicts changed. **Clip kept** in `dr4day/lightcurves.clean(clip_bp_rp=True)` |
| novelty: the list of 67 presented as found; J182124 presented as new | referee | Rimoldini+2023 §4.13/App. D and Eyer+2023 give the 67; local GVS copy lacked table B2 | README now cites both; J182124 moved out of "new" |
| "21 of 28 known lenses pass Sample B's entry cuts" | referee read Wyrzykowski+2023 | assumed Sample B input = OGLE EWS; it was Mróz 2019/2020b (only 3 of 28 in it, 1 passes) | paragraph rewritten |
| ATLAS non-detection read as evidence | ATLAS pass's own control | target is 14-27% of ATLAS flux in crowded field | rule: quote predicted S/N; "not seen" counts only if predicted S/N > ~5 |

Residual: `work/verdicts.csv` and `work/gaia_ml_unpub.csv` still carry first-pass values (J174618 p_lens 0.85 with the withdrawn
×7.1 note; J182124 and J180313 "new lens candidate"). The README says so; any consumer of the CSV gets superseded numbers. H-0014's
sample re-keys P by hand.

**5. Unfinished.** Unchecked novelty lists: MOA 2014-17 alerts (index serves empty tables), ADS full text, whole-VizieR cone,
OGLE-IV photometry at J174618, VVV/VIRAC2 Ks, 2MASS/AllWISE colours for 16. Hα spectrum of J200958 and J072830. ATLAS
difference-image photometry (J182811, J184922, J200958); ATLAS for 5 inconclusive events and the 3 cases never queued. No cases
opened for the three strong candidates. No TNS report.

**6. Sealed predictions.** None in H-0010 itself; H-0014 F1-F3 and H-0015 F1 grade its sources (below).

**7. Reusable.** `src/oddsky/analysis/lensing.py` (parallax point lens), the colour-k test and episode finder later moved to
`src/oddsky/dr4day/lightcurves.py`; ATLAS PSF-shape kNN baseline method exists only as review scripts
(`hunts/H-0010/reviews/atlas-2026-11-01/a1-a9`), not a module.

**8. Completeness / false positives.** None. No injection-recovery of lenses into Gaia DR3 sampling, no measured false-positive
rate for the P(lens) scale. The only base rates: 7 definite non-lenses + 3 referee kills among 36 non-catalogued sources (≥ 28%).

---

## H-0011-pilot: vanishing red supergiants

Files: `hunts/H-0011-pilot/README.md`, `work/stats_*.csv`, `work/flags_*.csv`, `work/saturation_drift.csv`. Commit `7384d32`.
**No referee report exists for this pilot.**

**1. Question.** Can NEOWISE 2014-24 + AllWISE 2010 + Gaia DR3 find or rule out a failed supernova among luminous RSGs of the
Magellanic Clouds and the Galaxy?

**2. Data and method.** SIMBAD-derived samples (CDS/VizieR down): 601 MC RSGs with log L ≥ 4.5 (378 LMC + 223 SMC), 598 with NEOWISE
light curves (median 21 visits), 432 (72%) with Gaia DR3 epoch photometry; 934 Galactic RSGs (621 with light curves, 548 at W1 2-5);
21 calibrators. ~0.6 M single exposures from one IRSA TAP query. Flags A-D on drift-corrected W1/W2 and Gaia statistics. Laptop.

**3. Results.**
- No failed-SN candidate (no flag A or D among 598). **PROVISIONAL** (unrefereed), with measured sensitivity.
- NEOWISE saturation drift: late−early W1 of −0.21, −0.48, −0.38, −0.17, −0.09 mag in W1 bins 2-3 … 6-7 (file agrees:
  `work/saturation_drift.csv` medians −0.208, −0.478, −0.375, −0.172); AllWISE→NEOWISE offset 0.05/0.25/~0.9 mag. PROVISIONAL but
  internally consistent with WOH G64's published behaviour (calibrator).
- Expected failed SNe in the sample ~0.001-0.003 → **no-go** for a full hunt. Arithmetic PROVISIONAL (rate inputs from literature).
- SP77 54-41: 0.46 mag secular W1 fade (13σ). PROVISIONAL, unexplained; ATLAS queued.

**4. Fooled itself (self-caught, no referee).** (a) Naive search "finds" one-way brightenings in every saturated star; WOH G64's raw
−0.56 mag is the drift → population-relative statistics. (b) Flag A fired on 3 Gaia LPVs caught at different phases (HV 859,
HV 2572, HV 2576) → added Gaia tau ≥ 0.4. (c) stock `cc_flags` cut removed 99% of exposures of bright stars with neighbours →
lowercase flags tolerated. (d) 19-digit Gaia ids silently became float64 in two places → strings/Int64.

**5. Unfinished.** The 3 ATLAS tasks (queue 5277887-9, submitted 2026-11-01 04:32 UTC) were never fetched (no result file in the
repo). "Keep warm" re-runs not done and **not wired into DR4 day**: `hunts/H-0014/data/targets.csv` has no MC-RSG set. SPHEREx
comparison not done. Galactic sample: no injection test. SP77 54-41 Spitzer SAGE blend check not done.

**6. Sealed predictions.** None (the DR4 re-run is called "pre-registered" in prose but no sealed file exists).

**7. Reusable.** Only scripts (`hunts/H-0011-pilot/scripts/01-07`); the drift correction is not in `src/`.

**8. Completeness / FP.** The best-quantified search of the six. Injection into each star's own light curve: DS1 template
recovered ≥ 90% for onsets 2005.0-2018.5; BH1 ≥ 90% for 2005.5-2015.5; means over 2014-21 onsets: DS1 74%, BH1 35%, SHROUD 86%,
SLOW 97%. False positives 1/598 (0.17%). Caveats: full table `sensitivity_ir.csv` is git-ignored (regenerable only); Gaia optical
templates cover 72% of stars; not independently re-run.

---

## H-0012: stars that vanish or appear in the mid-infrared

Files: `hunts/H-0012/README.md`; reviews `claude-referee-2026-11-01.md` (tool), `claude-referee-triage-2026-11-01.md` (full run),
`ngc3239-check-2026-11-01.md`, `claude-referee-h0012b-2026-11-02.md`; `work/triage_h0012{a,a_v2,b}*.{csv,json}`,
`work/injection_h0012a_v2*.json`, `work/completeness_*.json`; `drafts/`. 13 commits, `f6fc5ec` … `5141edd` (2026-11-01/02).

**1. Question.** Build a De et al. 2024-style difference-imaging tool on unWISE epochal coadds, prove it blind on M31-2014-DS1
and N6946-BH1, then search every star-forming galaxy within 10 Mpc for failed supernovae and obscured transients (the "volume
pivot" H-0011 recommended: 0.05-0.3 failed SNe expected vs 0.002).

**2. Data and method.** unWISE "neo11" time-resolved coadds, 25 epochs 2010-2024, from A. Meisner's personal NERSC space (no
release/licence; ≥ 8 code builds concatenated). Permission by phone 2026-11-01, in writing 2026-11-02. Targets: UNGC, D ≤ 10 Mpc,
log SFR ≥ −2.5, a26 ≥ 1' → 318 galaxies (316 searched; LMC/SMC separate), 332 tiles (~330 GB). Pipeline: per-season
leave-one-out references, 5×5 delta-basis kernel, two detection channels (≥ 5σ in ≥ 2 epoch-band images from both seasons, or
stacked NEOWISE−2010), forced PSF photometry, per-band classes, triage against Gaia/AllWISE/SIMBAD/TNS. Compute: M31 5 tiles in
15.4 min, 2.5 GB on the laptop; full run on Google Cloud Batch, 166 tasks, `n2d-standard-4` spot, ≤ 24 NERSC connections,
**estimated** ~28 task-hours, $1-2 (`infra/gcp/README.md`; the actual bill is not recorded anywhere, and that README still says
"design; not run"). Runs: h0012a (332 tiles + 16 rerun), h0012a_v2 (re-triage), h0012b (334 tiles, v2 code).

**3. Results.**
- DS1 recovered: 0.16" from Gaia position, #1 of 16 rise-then-fade, #14 of 16,033 by score; light curve r = 0.995/0.998 vs De et
  al. **DEMONSTRATED** (referee re-classified all candidates under 9 perturbations: rank 14-36), with the caveat "not fully blind".
- Flux scale: our changes are 8.7% (W1) / 4.8% (W2) larger than De et al.; W1 slope 3.5σ from 1. **Unexplained, uncalibrated.**
- "DS1 kept fading after 2021, 15% left": **DISPROVED** (referee: −0.5σ W1, −1.2σ W2 vs 150 control stars; 22%/27% on De's scale).
- BH1 step: W1 −40 µJy, −5.9σ pre-defined (≈ −5.0σ vs 1,660 real-source controls). **DEMONSTRATED** as real and not instrumental
  (source, grid, reference/PSF/kernel variants). Novel only as a WISE light curve (2010 anchor; flat 2016-24): the fade itself is
  published from Spitzer.
- Full run: 25,696 merged variable sources in 178 galaxies (20,410 in M31); 23,003 demoted; 944 "unknown" survivors (h0012a),
  869 (v2), 833 (h0012b) (`work/triage_*_summary.json`). Benchmarks: DS1 fsn #2; BH1 #65 → #19/#20 after re-scoring; 13 of 33
  non-nova benchmarks recovered in h0012a; h0012b 19/105, recall photometry 21 of 109 found blind (22 pass forced photometry).
- **No credible failed supernova** among leads (triage referee). PROVISIONAL as a null: no rate limit computed.
- OS-0030 = AT 2020afkm (NGC 3239): WISE peak 2020-11-23 (W1 232 ± 8, W2 308 ± 20 µJy), HST point source 0.37" away
  (F606W 25.93, gone by 2022), JWST 580 K dust at 0.01" in 2024, no Spitzer 2008 progenitor. Reality **DEMONSTRATED** (three
  instruments; independent check with fresh code; and externally, K. De's group flagged it in 2022). Nature PROVISIONAL (case H4
  dusty nova 0.6, on De's unpublished NIR spectrum). Filed to TNS 2026-11-02 (ID 224693), AstroNote 2026-308.
- OS-0031 (NGC 2403 obs#50): outbursts at 2007.25, 2012.45, 2017.5-18.0, 2023.2, P = 5.3 ± 0.1 yr. Periodicity **DEMONSTRATED**
  (Spitzer + WISE; H-0013 joint fit 5.16 yr, 4 cycles). "Colliding-wind dust maker": PROVISIONAL, weakened by H-0013 (case C6).
- OS-0032 (NGC 55 fsn#7): mid-IR ×2.9/×3.5 fade 2010-24 with HST F814W constant 21.20 → 21.10. PROVISIONAL (single referee pass);
  AGN not excluded.
- NGC 4945 obs#3, M81 obs#9 (= OS-0035), NGC 55 obs#14, IC 342 #26, NGC 925 obs#37: real IR-only variables per one referee each;
  PROVISIONAL. NGC 925's W2 rise has an independent NEOWISE single-exposure check (~3σ).
- Blind reach for a DS1 twin: 3-4 Mpc at 50% (measured), replacing "6-7 Mpc by averaging" (**DISPROVED**/withdrawn).

**4. Fooled itself.**
| what | caught by | root cause | change |
|---|---|---|---|
| "Blind" DS1 rank | referee, from the session transcript | development run was on DS1's own tile; bitmask added after first full run (DS1 #26, #2 of 48 → #14, #1 of 33); score written right after reading the paper | README "How blind was it?" table; robustness table |
| BH1 missed, then "blind" | builder, disclosed | AllWISE-halo bits 23-24 blanked 11.4% of NGC 6946 incl. BH1; `delta_neo` statistic added after seeing BH1's light curve | halos unmasked; pre-defined `delta_late` leads; look-elsewhere ×4 stated |
| "empty-sky nulls exclude a calibration artefact" | referee | empty positions test noise only | replaced by 1,392-1,660 real-source controls |
| DS1 "kept fading"; 9% flux-scale offset called "agreement within errors" | referee | inflated scale; errors 5× De's | text replaced; calibration still open |
| "6-7 Mpc" reach | referee | relied on a stacked statistic the search did not use | stacked channel added; candidate-level completeness measured |
| self-inclusion in reference, tile-relative season labels (globally inverted in NGC 6946), band-mixing classifier, noise floor 0.5 | referee code review | design | leave-one-out, absolute seasons, per-band classes, floor 0.8 |
| M31 "leads" were a published LBV, Seyfert IV Zw 29, probable AGN | referee | triage (SIMBAD/Milliquas/Gaia DSC/W1−W2) not run before calling leads | triage made mandatory; `agn_colour` flag |
| `gaia_M31.csv` Gaia id stored as float | referee | float64 ids (third occurrence in the project) | string ids |
| SN 2014J missed | triage referee | unWISE bright-star bits fire on M82's nucleus: 92% of W1 light masked; 36 galaxy centres carry those bits; 6 of 33 benchmarks on masked pixels | v2 `masks.py`: cores without a Gaia star searched again (M82 92% → 50%) |
| NGC 55 / M51 / M33 / NGC 2403 cores blanked | triage referee | UNGC centres off by 193" (NGC 55), 141" (M51); runner ignored `galaxies.py` radii (150" vs 40") | 65 centres corrected vs NED/2MASS; both new real h0012b leads came from this fix, not the core release |
| BH1 #65; 28 of top 30 in M31/M33 | triage referee | no floor on lost luminosity; redness bonus; photospheric BC | W1 luminosity floor, roughness penalty, colour/PM penalties (designed after seeing BH1: stated) |
| Triage referee's own NGC 3239 numbers: peak "11-21", νLν 1.6e5, 0.87" offset, F814W 25.3, "A_V ≳ 6 buried CCSN" | independent check | date arithmetic; rounded coordinate; diluted stack; no energetics check | corrected: 11-23, L_BB 5.6e5 L☉, 0.37", 24.95, class open |
| Epoch dates were tile-header midpoints | TNS pre-filing validation | per-source exposure mean differs by days | case claim C9 (MJD 59176.688; rise < 209 d) |
| "Apparently unreported" OS-0030 | external: K. De's email | WTP names are internal, unpublished | TNS comment, case C12/H4; "first public report; De's group found it first" |
| h0012b: 37 "new survivors" | h0012b referee | ~27 noise/artefacts (empty-sky steps, Circinus core wings, streaks) | vetoes proposed; implemented only in `hunts/H-0013/scripts/h0013.py` (`empty-sky`), **not** in `merge_triage.py` |

**5. Unfinished.** Flux-scale calibration vs unWISE/unTimely. M31 10.8769 +41.7422 (PHAT/HST/Spitzer check). M31 RSG GAPO 209
(10.1448 +40.7498; lost ~25% mid-IR in steps 2015-23): the "30-minute optical check" was never done. DS1 synthetic W1/W2 from the
2024 NIRSpec spectrum. M33 as a third acceptance galaxy; per-build zero-point output. L1b `unwise-coadds --epoch` fallback not
prototyped. Manual ATel search for NGC 3239/4945/M81/NGC 55 "still owed". TNS packet (`drafts/tns_packet_2026-11/`): M81 = OS-0035
and NGC 4945 obs#3 "ready", **not filed**; 14 not ready. K. De's promised source list (overlap check before any further novelty
claim) not on file. NGC 925 obs#37 and M81 need post-2024 IR (SPHEREx/JWST). IC 342 fsn#1 Spitzer 2004-19 curve not built. LMC/SMC
(74 + 30 tiles) never run. README status line still says "Nothing is committed … scale-up designed but not run".

**6. Sealed predictions.** None. Cases OS-0030/31/32 have empty `predictions`; the 2028.5 peak of OS-0031 is a `would_falsify`
line (no brightening 2027.8-2029.3), not sealed.

**7. Reusable.** `src/oddsky/imaging/` (`tiles, fetch, stack, psf, diff, detect, photometry, metrics, crossmatch, masks, galaxies,
pipeline`); `hunts/H-0012/scripts/{merge_triage,completeness,sensitivity,acceptance,localize,targets}.py`;
`infra/gcp/{imaging_tile,make_imaging_job}.py`. Tests: `tests/test_imaging.py` (26), `test_h0012_v2.py` (20),
`test_h0012_merge_triage.py` (11).

**8. Completeness / FP.**
- Per-epoch 5σ depth: M31 W1 17.06 (16.05 inner … 17.36 outer), NGC 6946 17.55; epoch-to-epoch range up to 1.3/1.7 mag.
- Candidate-level raw-image injection (`work/completeness_{M31,NGC6946}.json`): 50% at 29-67 µJy, 90% at 45-112 µJy, plateau
  1.00, over unmasked/unconfused area only. **Two galaxies only**; never run for the other 316.
- Ranking injection (`work/injection_h0012a_v2.json`, 8,000 injected light curves; not described in the README): only 41.9% are
  even classed failed-SN-like; top-30 recovery 27.5% (v1 score 12.9%); by distance top-30 = 72% (< 2 Mpc), 35% (2-5), 17% (5-8),
  1.7% (8-11 Mpc); at lost luminosity 4×10³ L☉ 5-6%, at 6×10⁴ L☉ 56-58%. So beyond ~5 Mpc a real DS1/BH1 would usually not reach a
  human-reviewed list. The roughness floor (0.05) was chosen on seed 12 and validated on seed 13.
- Masked fraction: median 3.4% of area; 42 of 310 galaxies > 10%; 26-92% of W1 light in the big spirals (h0012a).
- False-positive rate of survivors: not measured; only the h0012b referee's hand count (37 new → 1 known + 2 real + 1 undecided).
- No failed-SN rate/fraction upper limit was derived from the null.

---

## H-0013: periodic dust-forming massive stars

Files: `hunts/H-0013/README.md` (referee verdicts are a section of the README; **no separate review file**),
`work/candidates_h0013.csv`, `work/injection_summary.json`, `work/acceptance_known.csv`, `work/spitzer_summary.csv`. Commit
`677b9b8` (2026-11-02).

**1. Question.** OS-0031 flares every ~5.3 yr with no optical counterpart. Can a detector of *repeated* outbursts recover it
blind from H-0012 light curves, characterise how known dust makers fare, and search all 318 galaxies?

**2. Data and method.** All 25,365 H-0012 v2 sources with light curves in 177 galaxies (no new NERSC pulls). ~65,000-template
matched filter (P 1.5-16 yr; linear rise + exponential decline), scale-free F, gates (F ≥ 25, ≥ 2 cycles at ≥ 3σ, both seasons,
Mira-alias guard P ≥ 2.3 yr), shuffle null (300/source, gate p ≤ 0.01), phase-randomised null (reported), shape test Z, context
vetoes. Spitzer IRAC extension 2004-2019 from IRSA SHA for 7 of the top 9 + OS-0031 + 2 controls. Compute: scan 16.5 min, one
process, < 0.5 GB; nulls ~35 min; injections ~30 min.

**3. Results.**
- OS-0031 recovered blind: P_WISE 5.45 yr, joint 5.16 yr, 4 cycles, Z_joint +25. **DEMONSTRATED** (second method, second
  instrument). But rank #55 of 310 by priority, #111 by F: WISE alone does not single it out.
- Funnel: 525 `recurrent` → 347 pass shuffle → 92 `candidate` + 218 `flagged` in 51 galaxies (M31 100, M33 45).
- NGC 3344 #6 (now OS-0034): outbursts 2004.3, ~2014.1, ~2023.3, P ≈ 9.6-10 yr, 0.4" from an SDSS fibre with WR features.
  **PROVISIONAL**: the 2004 cycle is one Spitzer epoch; the WR signature belongs to a 3" (100 pc) fibre.
- NGC 4945 #13 (OS-0033): cycles 2011.3, 2016.7, 2022.05; P 5.37 yr; rise ≤ 0.45 yr; Z_joint +83. Periodicity DEMONSTRATED by
  two instruments; dust-maker reading PROVISIONAL (case H1 0.5 vs pulsator 0.35).
- M81 #6 (OS-0035): eruptions ≤ 2009.9 and 2023.9-2024.4 (~3×10⁵ L☉), ≥ 14 yr apart. Two events DEMONSTRATED (Spitzer + WISE);
  recurrence/period UNTESTED (n = 2).
- M81 #21 = [KSK2013] M 81 10, P 3.56 yr over 4 cycles: PROVISIONAL; novelty of the period UNTESTED (Khan+2015 not read).
- Known WC dust makers (SPIRITS 16ln, 19q, 16df, 14apu, 18hb, 14bqe) are **not** recovered as periodic (one episode, too faint, or
  irregular). The tool has no positive control of the class it was built for other than OS-0031 itself.
- Four of five SPIRITS dusty LPVs are recovered with periods right to 1-3%; SPIRITS 15mr reaches #7 as a "candidate".

**4. Fooled itself.**
- Aliased M31 Miras at P ≈ 2.0 yr filled the top of the list (182.6-d cadence) → Mira-alias guard P ≥ 2.3 yr (self-caught).
- The H-0012 referee had argued OS-0031 cannot be a pulsator because Karambelkar+2019 "only fits periods below about 1,000 d";
  H-0013's compilation shows P = 1113-2538 d in that catalogue. The dust-maker case was weakened (case OS-0031 claim C6), but
  hypothesis H2's text in `cases/OS-0031/case.yaml` still says "periods above 1,900 d are extremely rare … exceeds an AGB star's
  total output", contradicting C6. H-0013 itself says this "should be checked against the paper's table" (not done).
- The shape test Z does not separate pulsators: 15mr (known LPV) has Z = 98, larger than OS-0031's +20. Stated, not solved.
- README says "no cases are opened"; OS-0033/34/35 exist with `hunt: H-0013` and status `reproduced` (stale status line).

**5. Unfinished.** Spitzer for M33 (mosaic size) and NGC 4605 #3 (SIA failed twice); warm coverage for NGC 2403 #51/#3. ADS
full-text novelty for NGC 3344 #6, NGC 4945 #13, M81 #6 "owed" (cases C5 later claim coordinate + host searches done). Khan+2015
read for M81 #21. Chandra position check of CXOU J073654.5+653547 (5.1" from OS-0031). Forced-photometry grid over disks (faint
dust makers never enter the scan). OS-0031 sits at r = 0.040 R, just above the 0.03 R `core` veto. JWST spectra to decide dust
type. Predicted peaks: OS-0033 ~2027.4, OS-0031 ~2028.5, OS-0034 ~2033.

**6. Sealed predictions.** None. The ephemerides are only `would_falsify` text in the cases (OS-0033: "no brightening in
2026.8-2028.3"; OS-0034: "no infrared outburst in 2031-2035").

**7. Reusable.** `src/oddsky/imaging/recurrence.py` (templates, nulls, joint multi-instrument fits, verdicts),
`src/oddsky/imaging/spitzer.py` (polite IRAC difference light curves), `tests/test_recurrence.py` (13),
`hunts/H-0013/scripts/{h0013,inject,known,spitzer_ext,archives}.py`, `work/known_dust_makers.json` (29 literature objects).

**8. Completeness / FP.** 1,433 injections into real light curves in 171 galaxies: overall recovery **30.2%** (27.8% with the
candidate stage; `work/injection_summary.json`, not quoted in the README); by W2 amplitude/error < 2: 0.2%, 8-16: 53%, > 32: 80%;
by distance at L ≥ 10^4.5 L☉: 90% (< 1 Mpc) → 17% (7-11 Mpc); 97% of recovered periods within 10%. False positives on 1,527 real
light curves, one surrogate each: shuffle 0.33% (5), red-noise 7.1% (109). My arithmetic, not in the repo: 0.33% × 25,365 ≈ 84
shuffle-null passes expected (5 events, so roughly 30-190), against 92 `candidate` + 218 `flagged`; under the red-noise null
~1,800. The WISE-only list is therefore not distinguishable from noise without Spitzer, as the README concedes in words.

---

## H-0014: Gaia DR4 day

Files: `hunts/H-0014/README.md`, `dryrun_dr3/summary.md`, `predictions/dr4_search_forecast.md`, `predictions/dr4_search_grade.py`,
`predictions/dr4_search_sample.csv` (593 rows: F1 67, F3 21, F4 61, F5 444), `predictions/work/forecast.json`,
`tests/test_dr4_search_grade.py` (23 test functions; the doc says 28 tests, parametrised), `src/oddsky/dr4day/`. Commits `b485ab7`
(pipeline), `15541ff` (sealed forecasts, 2026-11-02 21:49 UTC), `583e437` (H-0015 stage added). **No referee report on file**; the
forecast records only "seal after changes".

**1. Question.** DR4 (2 Dec 2026, ~11:00 UTC) publishes 66-month epoch photometry for all sources. Within hours: grade what was
sealed (15 case predictions, H-0009 ensemble of 47 events) and search ~2,647 Oddsky targets (67 H-0010 sources, 64 strong NEOWISE
events, 29 case stars, 1,695 H-0004 R CrB candidates, 902 unclassified NEOWISE brightenings).

**2. Data and method.** One command `scripts/dr4_day.py --release dr4|dr3`, stages probe, readiness, idmap, ensemble, catalogue,
epochs, search, (astrolens), report. Dry run vs DR3 on 2026-11-02: 56 DataLink requests, 2,647 ids, 896 light curves analysed,
~12 min total, 0 failed requests, anonymous access. No cloud cost.

**3. Results.**
- Pipeline runs end to end on DR3; reproduces H-0010's 67 exactly; recovers OS-0026/27/29 as "lens-like". **DEMONSTRATED on DR3
  only.** Against DR4 the probe fails as designed ("schema gaiadr4 has no tables").
- DR3 turned up nothing new (52 "unknown" = 29 own H-0010 sources + 23 H-0004 stars, 22 of which VSX already knows). One open
  object: Gaia DR3 198809985981609600, two 1.6-1.8 mag dips 471 d apart (PROVISIONAL, unclaimed).
- H-0004's float-corrupted Gaia ids recovered 1,695/1,695 (2 ambiguous). PROVISIONAL (matched on G to 0.02 mag; not refereed).
- "Lens-like" label vs H-0010's refereed verdicts: 3/3 cases, 22/28 catalogued lenses, 18/21 candidates, 1/7 non-lenses. The label
  therefore still calls the referee-killed J180313 and chromatic J172020 "lens-like" (see §4).

**4. Fooled itself.**
- `gaia_epoch.to_series` could not read the DR4 draft layout: every DR4 request would have raised KeyError, the grader would have
  fallen back to DR3 and all 15 predictions + the ensemble would have been closed "unresolvable". Found by reading the draft data
  model; fixed with `COLUMN_MAPS` (`src/oddsky/data/gaia_epoch.py`).
- The hosted grader falls back to DR3 silently, and would have graded on 3 Dec 09:17 UTC unread → `HOLD THE GRADER` check and a
  runbook pause from 1 Dec (`site/DEPLOY.md`).
- 45 R CrB "deep declines" were mostly Miras (33 with LS power ≥ 0.6); a first periodicity fix then wrongly called 18 lens
  candidates periodic → periodicity measured outside the strongest episode with ≥ 0.3 mag amplitude.
- Circular test: H-0010 event times are Gaia's own peaks → 61 trivial "passes" in the first run; now only NEOWISE times count.
- H-0004 had run VSX only on its shortlist, so the dry run "found" 7 known R CrB stars and others → VSX automatic on the top 60.
- Draft forecasts were over-confident: first draft F1 P 0.81 (median 24), F2 "AUC > 0.5" P 0.87, F3 "1-6" P 0.91, F4 "1-6" P 0.89
  (commit body of `15541ff`); after the referee F1 0.67, F2 "AUC > 0.60" 0.54, F3 "2-6" 0.82, F4 "2-6" 0.64. Referee-found grader
  defects (each now a test): an analysis error counted as "not reproduced"; no identity floor; incomplete epoch runs graded;
  pipeline-derived peak time used; unbounded 2 tE window; sign flips per event instead of per star.
- **Not caught:** the sealed triage code inherits H-0010's refereed-as-broken pieces (failed `shape_fit`, fs bounds 0.02-1.5,
  G-conditioned BP/RP clip). The forecasts do not depend on them (F3 uses G-only `episodes`), but the release-day "lens-like"
  ranking does, and by the forecast's own §6 `lightcurves.py` cannot be changed without voiding F3 and F5.

**5. Unfinished.** Everything waits for DR4 (archive closed since 2026-11-25). Not planned for the day: epoch astrometry (now
H-0015), long-period eclipsing giants, whole-catalogue searches. Left out of the forecasts: OS-0015 eclipses, first R CrB declines.
H-0011's MC RSG re-run is not in the target list.

**6. Sealed predictions** (`predictions/dr4_search_forecast.md`; sha256 `65e0c484…` matches `docs/SEALS.md` today).
| | graded statement | P | data | resolve by |
|---|---|---|---|---|
| F1 | 13 ≤ (number of H-0010's 67 in DR4's microlensing catalogue) ≤ 36 | 0.67 | `gaiadr4.vari_microlensing` | 2027-01-31 |
| F2 | AUC of Oddsky's sealed P(lens) for catalogue membership among the 39 survey-uncatalogued sources > 0.60 | 0.54 (0.20 if unrelated) | same | 2027-01-31 |
| F3 | 2 ≤ (number of H-0010's 21 first-pass candidates failing the single-event test) ≤ 6 | 0.82 | DR4 epoch photometry via the pipeline's `bright_eps` | 2027-03-31 |
| F4 | 2 ≤ (number of 61 strong NEOWISE events listed by the catalogue at the NEOWISE time) ≤ 6 | 0.64 | catalogue rows within 3" and max(60 d, min(2 tE, 365 d)) | 2027-01-31 |
| F5 | excess of ensemble-rule passes at the NEOWISE time over ±1, ±2 yr control times for 444 unclassified events (421 stars) > 0 with one-sided sign-flip p < 0.05 (20,000 flips, seed 20261202, one sign per star) | 0.80 | DR4 epoch photometry | 2027-03-31 |
Nine named sources carry per-item probabilities (Brier-scored, not separate bets), all 0.28-0.43.

How the grader works: reads only pipeline outputs under `~/oddsky-runs/h0014/dr4/` (`catalogue/lens_catalogue.csv`,
`catalogue/target_flags.csv`, `idmap.csv`, `epoch_status.csv`, `search/metrics.csv`, `epoch/<id>.csv`); bounds fixed in `GRADED`;
"first complete run is the grade"; writes to `<run>/forecast_grade/`. Self-test on DR3: PASS on 2026-11-02 (not re-run today).

Ambiguities and assumed-not-verified DR4 dependencies:
1. **Table/column names come from the 2026-06-26 draft data model**, none verified against a live archive: schema `gaiadr4`;
   `vari_microlensing`; `dr3_neighbourhood(dr3_source_id, source_id, angular_distance, magnitude_difference)`; `all_source_flags`
   with `has_epoch_photometry` **and `phot_variable_flag`** (`catalogue.target_flags` selects both; in DR3 the latter lives in
   `gaia_source`); catalogue columns `paczynski0_tmax`/`paczynski0_te`; epoch columns `g_obs_time, g_mag, g_flux_over_error` plus
   `transit_id` (required by `column_map`); DataLink `RETRIEVAL_TYPE=EPOCH_PHOTOMETRY`, `DATA_STRUCTURE=DATAMODEL_STANDARD`. The
   README itself lists the DataLink CSV column names as "uncertain until the day". All are adjustable under §6 (names only).
2. If `target_flags` fails, identities come only from catalogue matches → fewer than 60 of 67 → F1/F2 "not yet resolvable", then
   "unresolvable" 60 days after the resolve-by date: a naming problem can silently convert a forecast to no-result.
3. Catalogue positions come from a LEFT JOIN on `gaiadr4.gaia_source`, which holds only 2.00 of 2.79 billion sources; rows
   outside it are matched by id only unless positions are fetched from `all_source_astrometry` (allowed, manual).
4. `to_mjd` guesses the time zero point from magnitude (< 20,000 → +55197.0; > 2e6 → JD); only F4 has a sanity check (median in
   MJD 56,000-59,500). TCB vs UTC is ignored (immaterial at 60-d windows).
5. DR4 drops `rejected_by_photometry`; `valid_g` then keeps every finite transit. F3's "valid transit" definition quotes a flag
   that will not exist. `EPOCH_FLAGS_VARI` is not read.
6. F3 depends on the episode finder; the long wings of J072830 and J173332 could read as a "repeat" (named risk, untestable on
   DR3). F3's DR3 self-test used a different "new interval" (after MJD 57382).
7. F2: a hit means agreement with Gaia's selection, not correctness (model gives P(AUC > 0.5) ≈ 0.6 even if truth is unrelated);
   expected ~9 positives of 39.
8. F1/F4 measure Gaia's catalogue, whose selection is unpublished; 25% prior weight on "DR4 repeats DR3's cuts".
9. F5's sample cannot be exercised on DR3 at all; its machinery was tested on 3 non-blind events.
10. Seal hygiene: `docs/SEALS.md` hashes only the forecast `.md`, while "where this text and the grader differ, the grader
    governs" and the sample CSV carries the priors. Since the sealing commit `15541ff`, `src/oddsky/dr4day/{archive,config,
    pipeline}.py` changed and `astrometry.py` was added (H-0015, `583e437`): `git diff --stat 15541ff HEAD -- src/oddsky/dr4day`
    is non-empty (541 insertions). `lightcurves.py`, `catalogue.py`, the grader and sample are unchanged. `pipeline.py` edits are
    neither on the allowed list nor in the void map; they must be published with the grade.
11. The forecast text still reads "Not yet sealed"; sealing is by merge commit only. Nothing is on the hash-chained Sky Ledger.

**7. Reusable.** `src/oddsky/dr4day/` (`config` release switch, `archive` polite TAP/DataLink client, `probe`, `readiness`,
`catalogue`, `targets`, `lightcurves`, `idfix`, `pipeline`), `scripts/dr4_day.py`, `hunts/H-0014/scripts/recover_h0004_ids.py`,
`tests/test_dr4day.py` (17), `tests/test_gaia_epoch_release.py`.

**8. Completeness / FP.** None for the search. No injection of lenses into Gaia sampling through `lightcurves.analyse`; the only
calibration is the label agreement with H-0010 on 67 sources (which fails on the referee's kills). For the F5 statistic the
referee simulated null false-positive rates 0.014-0.038 at α = 0.05 (quoted; simulation not on file). Ensemble self-test: 0 of 6
shifted and 0 of 181 sliding controls pass.

---

## H-0015: weighing lenses with Gaia DR4 epoch astrometry

Files: `hunts/H-0015/README.md`, `predictions/dr4_astrometric_forecast.md`, `predictions/dr4_astrometric_grade.py`,
`predictions/dr4_astrometric_sample.csv` (434 rows: 109 F1 targets incl. the F2/F3/F4 objects, 325 F5 controls),
`predictions/work/forecast.json`, `acceptance/summary_{full,recheck}.json`, `data/ranked_targets.csv`, `data/controls.csv`,
`dryrun_dr3/`. Commit `583e437` (2026-11-03 02:29 UTC). **No referee report on file** (changes listed in forecast §7).

**1. Question.** Photometry gives tE and piE, not mass; DR4's 1-D along-scan epoch astrometry can give theta_E, so
M = theta_E/(κ piE). Can DR4 weigh any lens among Oddsky's 120 events, and is any an isolated black hole?

**2. Data and method.** 120 targets (6 lens cases, 36 H-0010 candidates, 28 catalogued OGLE/KMTNet lenses as positive controls,
47 strong NEOWISE events with median P(lens) 0.07, 3 post-DR4 cases); Gaia DR3 inputs and GOST transits (49-180 per target, median
75) fetched 2026-11-02 before the archive closed. Joint photometric + astrometric point-lens fitter with blend-offset and
window-class nuisance terms, likelihood-ratio detection (Δχ² ≥ 25), profile-likelihood mass. 2,900 simulated targets (acceptance),
1,520 (referee re-check), 2,120 per-target fits (`fit_seconds` 1559). Laptop.

**3. Results (all in simulation; DR3 has no epoch astrometry).**
- Detection probability table (e.g. 10 M☉: 0.77/0.80/0.57/0.23/0.10 at G 12/14/16/18/20; 0.65 for tE 100-300 d): **PROVISIONAL**,
  ±0.09 per cell (30 fits), same model generates and fits.
- Profile intervals cover 69%/93% (2,900 sims); the re-check subset gives **58%** for the 68% interval (n = 83). PROVISIONAL.
- OGLE-2011-BLG-0462 could not have been detected by Gaia (expected Δχ² 0.0); mid-DR4 and unblended at G 17.9 it would be
  (Δχ² 186, M_best 7.9). PROVISIONAL.
- Ranking: OS-0020 #1, OS-0016 #3, OS-0021 #5, J072830 #7. "About 10% (5-20%) that DR4 yields a black-hole mass claim": UNTESTED
  judgement on a halved Galactic-model BH share.
- Dry run of the stage on simulated DR4-format tables: injected 5 mas into OS-0020 → theta_E 5.4 mas, Δχ² 35, M_best 1.7 M☉
  (truth 1.5); 11 nulls + 4 controls Δχ² ≤ 6. Format reader **never exercised on real data**.

**4. Fooled itself (referee-caught unless noted).**
- Non-robust fitter: one 1000σ value cost 64 of 72 transits (now 1-2); a first robust version let 7/160 "100-mas" nulls through
  (deflection + blend terms bent to one point) → deleted-residual outlier pass.
- The neighbour null (0/300) is **circular**: it injects exactly the functional form the fitted blend term removes. Stated.
- Astrometric binaries under RUWE 1.4 fake deflections with theta_E 1.9-4.9 mas in 3/160 (1.9%) → folded into F1/F5; ~1.0
  spurious detection expected among 109 targets, i.e. ~30% of F1's expected count.
- F2 originally "M > 3 M☉ at 3σ" (P 0.02) → reframed as an upper limit; F3's guessed 0.8 non-lens factor replaced by simulations.
- No format sanity checks → time-span, parallax-factor-vs-scan-angle (deg/rad) and constant ra0/dec0 checks raise `FormatError`.
- Grader could run without an id map → exits 2.
- P(BH | lens) for OS-0020 moved 0.09 → 0.035 with a 3× larger draw (factor ~2 noise acknowledged); model's median tE 14 d vs
  ~20 d observed.

**5. Unfinished.** Everything real. OGLE light curves for the catalogued controls not joined. Window-class power loss for OS-0016
(crosses G ≈ 13 at peak) not simulated. Luminous-lens and real-neighbour dilution not in the null tests. Referee checks required
before any claim (NSS orbits, gates, blended/multipeak transits, per-CCD residuals) exist only as a list.

**6. Sealed predictions** (`predictions/dr4_astrometric_forecast.md`; sha256 `338f4a2d…` matches `docs/SEALS.md`; all resolve by
2027-03-31; data: DataLink `EPOCH_ASTROMETRY`, release "Gaia DR4").
| | statement | P |
|---|---|---|
| F1 | of 109 targets (RUWE ≤ 1.4), 2-6 inclusive show a significant deflection | 0.80 |
| F2 | OS-0020 (Gaia DR3 6020322385418675200): profile 95% mass upper limit finite and < 3 M☉ | 0.90 |
| F3 | OS-0021 (5952322268527918208): M_ul95 < 5 M☉, graded only if piE is bounded | 0.93 conditional |
| F4 | OS-0016 (170329679884731008) shows a significant deflection | 0.54 |
| F5 | fewer than 1.5% of 325 control stars (≤ 4) show a significant deflection | 0.75 |
"Significant" = Δχ² ≥ 25, error scale ≤ 3, 0 < theta_E ≤ 50 mas. Eligible = status "fitted", not simulated, ≥ 20 transits, release
id equals the idmap match. F1/F5 UNRESOLVABLE below 75% eligible.

How the grader works: reads `hunts/H-0015/dr4/{astrolens_results.csv, astrolens_status.csv, idmap.csv}` copied by the `astrolens`
stage; pure threshold logic; `--self-test` on synthetic outputs; refuses simulated rows.

Ambiguities and assumed-not-verified dependencies:
1. Column names are the draft's (`obs_time_tcb` ns since J2010.0, `obs_time_bary_corr`, `centroid_pos_al`,
   `centroid_pos_error_al`, `scan_pos_angle`, `parallax_factor_al`, `used_by_agis_al`, `transit_id`, `g_class`, `gates`,
   10-element per-CCD arrays with index 0 = sky mapper) with aliases in `astrometry.ALIASES`; retrieval type `EPOCH_ASTROMETRY`;
   `all_source_flags.has_epoch_astrometry`. The array serialisation in DataLink CSV is a guess (`_arr` accepts `[..]`, `(..)`,
   `{..}`). Any format failure makes a target ineligible, and < 75% eligible makes F1/F5 unresolvable, so a reader bug yields
   "no result", not a wrong grade; but "a code fix is not allowed" for fitter crashes.
2. **F2 is mostly a statement about a prior.** Mass = theta_E/(κ piE) with piE fixed at 0.40 ± 0.075 from Oddsky's own ATLAS fit;
   the forecast says the limit is < 3 M☉ "for every fit without deflection". TRUE is expected even if OS-0020 is not a lens
   (P 0.25) or DR4 sees nothing; "if the true piE were half as large, every mass would double".
3. F2 vs F3 asymmetry: an unbounded M_ul95 is FALSE for F2 but UNRESOLVABLE for F3.
4. F3 is conditional; its piE rests on an ATLAS light curve the case file calls "partly saturated" and "mildly chromatic".
5. F5's threshold is `k < 0.015 × n_eligible`: ≤ 4 at 325 eligible but ≤ 3 at 244-266.
6. A deflection later traced to binarity still counts for F1/F4/F5 (mechanical), so an F1 hit can be 30%+ false positives.
7. Coverage was calibrated where the same model generates and fits; real per-transit errors in crowded fields are unknown (the
   1.7× scenario halves every detection rate; weights 0.5/0.5 are a judgement).
8. README and forecast both still say "NOT sealed"; `docs/SEALS.md` treats the merge commit as the seal. Sealed code under
   `src/oddsky/dr4day`, `analysis/astrolens.py`, `lenspop.py` and `hunts/H-0015` is unchanged since `583e437` (checked by diff).

**7. Reusable.** `src/oddsky/analysis/astrolens.py`, `src/oddsky/analysis/lenspop.py`, `src/oddsky/dr4day/astrometry.py`,
`hunts/H-0015/scripts/s1-s8`, GOST transit table `data/gost_transits.csv.gz`, control list `data/controls.csv`;
`tests/test_astrolens.py` (20 functions), `tests/test_dr4day_astrometry.py` (10), `tests/test_h0015_grade.py` (5).

**8. Completeness / FP.** Simulation only: detection grid (2,900), false positives 1/610 clean-type nulls (0.16%), 3/160 binaries
(1.9%), 0/150 circular neighbour null, controls 0/150 clean and 1/150 binary; forecast model 0.92% per target, 1.03% per control.
The first real-data false-positive measurement will be F5 itself.

---

## Cross-cutting observations

**Recurring failure classes**
1. **Fit artefacts quoted as evidence, and not fixed at the source.** fs at a bound and a failed comparison fit were named as
   "the H-0008 pitfall", recurred in H-0010, and survive in `lensing.py` and in the sealed `dr4day/lightcurves.py`, where the
   forecast's own rules now forbid fixing them without voiding F3/F5.
2. **Novelty claimed before the literature was read.** The 67 (Rimoldini), J182124 (Mróz table B2), BH1's fade (Spitzer), three
   M31 "leads" (LBV, Seyfert, AGN), OS-0030 (K. De, 2022). ADS full text was unavailable to the H-0010 referee, the NGC 3239
   check and the first h0012b pass (no token on the machine); MOA, ATel and whole-VizieR checks stay "owed".
3. **Geometry and masks deciding the answer.** Halo bits over BH1, bright-star bits over M82 (92% of light), UNGC centres off by
   up to 193", a 6" neighbour used as a NEOWISE baseline, a rounded coordinate (0.87" vs 0.37"), tile-header vs exposure times.
4. **Blindness erosion.** Development on DS1's tile; statistics and scores added after seeing the benchmark (`delta_neo`, the
   L_fade floor after BH1 #65); the roughness floor tuned on one injection seed.
5. **Nulls that cannot fail.** Empty-sky controls for a calibration step; the circular neighbour null (H-0015); Gaia tested at
   its own peak (61 trivial passes, H-0014).
6. **Long-period variables contaminate every search** (H-0011 flag A; ~97% of H-0012 variables; H-0013 aliases and SPIRITS 15mr
   at #7; 33 of 45 H-0014 "deep declines").
7. **Float64 Gaia ids**, three separate times (H-0011, H-0012 `gaia_M31.csv`, H-0004 found in H-0014).
8. **Referees err too**, and only a second independent pass shows it (NGC 3239 numbers and class; the Karambelkar period claim).
   H-0011 has no referee; H-0013/14/15 are "refereed" with no report in the repo.
9. **Stale records.** `work/verdicts.csv` (first-pass P), H-0012 status line ("nothing committed, not run"), `infra/gcp/README.md`
   ("design; not run"), H-0013 ("no cases opened"), H-0015 ("NOT sealed"), OS-0031 H2 text vs C6. Case status `reproduced` is
   applied to OS-0033/34/35, which rest on one analysis each.
10. **Over-confident first drafts of probabilities** (H-0014 draft P 0.81-0.91 → 0.54-0.82; H-0010 ΣP 11 → 7.5).

**Never measured**
- Any completeness or false-positive rate for lens vetting on Gaia sampling (H-0010, H-0014 search).
- H-0012 candidate-level completeness outside M31 and NGC 6946; the forced-photometry flux scale; survivor false-positive rate
  per triage class; a failed-SN rate or fraction limit from the null; the actual cloud bill.
- H-0013: expected false-positive count for the full scan; any recovery of a real periodic WC dust maker.
- H-0015 and the H-0014 forecasts on real DR4 formats: every table and column name is from the June 2026 draft.
- The "18 of 19" classifier-purity anchor, the Gaia-only tE calibration, and the H-0011 injection grid were never re-derived.

**Five highest-value unexploited leads**
1. **SPHEREx (2025+) forced photometry at ~8 H-0012/13 positions.** OS-0035/M81 was still rising at the last WISE epoch
   (2024-03-28, W1 16.71 AB); NGC 55 obs#14 was accelerating (+800 µJy in 2024.5); NGC 925 obs#37 turned on in the final three
   epochs; Holmberg II #17 still rising; DS1's post-2021 plateau is a 1σ statement. Every README names SPHEREx as the decider and
   no tool exists. One small module settles several "undecided" objects and the two "ready" TNS drafts.
2. **Turn the H-0012 null into a number, and close its two cheap open objects.** Candidate-level completeness, the ranking
   injection (72% → 2% top-30 recovery with distance) and SFR per galaxy are all on disk; a failed-SN rate/fraction upper limit
   was never computed, although that was the stated reason for the pivot from H-0011. Alongside: GAPO 209 (the best object under
   the revised score; "30-minute optical check" never done) and M31 10.8769 +41.7422 (PHAT/HST).
3. **Run the existing Spitzer tool on the fade/eruption leads.** `oddsky.imaging.spitzer` was built in H-0013 but never pointed at
   IC 342 fsn#1 (≥ 15× fade of a 7×10⁵ L☉ source since 2004: cooling remnant of an unrecorded transient?), M101 #19, Holmberg II
   #17, NGC 4605 #3, M33 #180, or SP77 54-41 (H-0011). Archive-only, hours of work.
4. **H-0010's three strong candidates.** No cases, no sealed predictions, no TNS report, although J173332 (ΔBIC +45, k = 1.003)
   and J072830 are the cleanest unreported lens candidates Oddsky has; DR4 supplies J173332's missing rising side and epoch
   astrometry for J072830 (H-0015 rank 7, P_det 0.80 for 5 M☉). VVV/VIRAC2 Ks and OGLE-IV photometry at J174618 were named by the
   referee and never fetched.
5. **Seal the periodic-outburst ephemerides and watch the nearest one.** OS-0033 (NGC 4945, P 5.37 yr) is due ~2027.4 and its
   falsification window (2026.8-2028.3) has already opened; OS-0031 ~2028.5; OS-0034 ~2033. None is a sealed prediction. A
   sealed ephemeris plus near-IR monitoring is the only test on file that separates "dust maker" from "luminous pulsator" short of
   a JWST spectrum, and K. De's pending source list could remove the novelty first.
