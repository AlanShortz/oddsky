# H-0023 preregistration: turning the H-0012 null into a limit on the failed-supernova fraction

Written 2026-11-28, before `scripts/01_limit.py` existed and before any of the following had been
computed: the summed star-formation rate of the sample, the number of supernovae in it, any
efficiency per galaxy, any expected count, any limit.

**What I had already seen when writing this** (it cannot be unseen, so it is listed):

- H-0012's README, both triage referee reports' verdict tables, and the file listing of `work/`.
- The summary numbers of the ranking-injection experiment (`hunts/H-0012/work/injection_h0012a_v2.json`
  and `..._sensitivity.json`): top-30 recovery about 72% within 2 Mpc, 35% at 2-5, 17% at 5-8 and
  2% at 8-11 Mpc; and by luminosity 6% to 58% from 4×10³ to 6×10⁴ L☉ (W1).
- The completeness curves' 50% points printed in H-0012's README (33-67 µJy).
- The abstracts of the comparison papers (fetched 2026-11-28; quotes in the README).

So the efficiency is roughly known to me; the exposure (SFR × time), the rate normalisation and
their product are not. My guess, written here so it can be checked: the expected count at f = 1 is
of order one, and the search will turn out uninformative or nearly so.

## 1. Question

If a fraction f of all core collapses fail (no bright supernova; the star fades), how many such
events should H-0012 have **found** (candidate created, ranked high enough to be looked at), and
what upper limit on f follows from what it found?

## 2. What "the search" is

The h0012a run (332 tiles, 2026-11-01), scored with the v2 failed-SN score, plus the 37 new
survivors of the h0012b rerun that its referee inspected. A source was "found" only if it was put
in front of a referee: ranked in the top N_review of the failed-SN list.

- **N_review = 30 (baseline).** The triage referee's table covers the top-20 M31 unknowns and the
  briefed leads, and characterises the proposed v2 top 30. No file records an inspection of every
  rank beyond 30. Shown as alternatives: N_review = 10 and 100. (100 is an upper bound on
  sensitivity, not something that happened.)

## 3. Rate model

Expected detections: N(f) = f × E, with the efficiency-weighted exposure
E = Σ_g R_cc,g × T × ε_g (in core collapses).

**M1 (primary), from star formation.** R_cc,g = k × SFR_g.

- SFR_g: `logSFR` in `hunts/H-0012/work/targets_10mpc.csv` (UNGC, Karachentsev & Kaisina 2013
  formulae, Galactic extinction only, so lower limits; used as they are, at UNGC's distances,
  not rescaled). The 9 galaxies with no SFR contribute zero.
- k = number of stars of 8-100 M☉ per solar mass formed, Salpeter IMF over 0.1-100 M☉ (the IMF of
  the Kennicutt 1998 calibrations that the UNGC formulae follow; I could not verify that from the
  Karachentsev & Kaisina abstract and say so). Analytically k = 0.0074 M☉⁻¹; the script computes it.
- Uncertainty: lognormal, σ = 0.2 dex, on the product k × ΣSFR (one draw per Monte Carlo sample,
  common to all galaxies). Reason: Botticella et al. 2012 find the core-collapse rate within
  11 Mpc matches FUV star formation rates for an 8 M☉ lower limit, while Hα rates fall short by a
  factor of nearly 2.

**M2 (alternative), from supernovae actually recorded.** N_SN = the core-collapse supernovae
(types II, IIP, IIL, IIb, IIn, Ib, Ic, Ibn, Ib/c; not Ia, novae, LRN, ILRT, LBV) of 2009.5-2024.5
in searched galaxies, from `hunts/H-0012/work/triage_h0012b_benchmarks.csv`. Then
N(f) = f/(1−f) × N_SN × (T / 15 yr) × ε̄, with ε̄ the SFR-weighted mean efficiency from M1 and
N_SN's Poisson uncertainty marginalised (Gamma(N_SN + 1) draws). Known weakness: the list is not
checked for background supernovae behind the target galaxies.

## 4. Progenitors (what vanishes, and how bright it was in W1)

The on-disk efficiency is a function of the pre-event W1 luminosity νLν(W1) on a grid
4×10³, 10⁴, 2.5×10⁴, 6×10⁴ L☉. A progenitor model is a distribution of νLν(W1).

- **P1 (primary): the "missing" red supergiants.** log(L_bol/L☉) uniform in 5.1-5.5 (no detected
  SN II progenitor above about 5.1, Smartt 2015; red supergiants exist up to 5.5, Davies & Beasor
  2020), a 3500 K blackbody photosphere: νLν(W1)/L_bol = 0.14 (the script computes it; it is
  H-0012's own `W1_TO_BOL`). No circumstellar dust (dust would add W1 light, so this is
  conservative).
- **P2: failed supernovae from the whole red-supergiant range.** log L_bol uniform in 4.5-5.5,
  3500 K.
- **P3: a bare yellow supergiant.** log L_bol = 5.0, 5500 K blackbody (νLν(W1)/L_bol ≈ 0.05).
  Motivated by De et al. 2026 calling M31-2014-DS1's progenitor a 12-13 M☉ yellow supergiant.
  A hotter star falls below the measured grid and gets zero efficiency (rule in section 5).
- **P4: a twin of M31-2014-DS1 as WISE saw it.** νLν(W1) = 1.6×10⁴ L☉ (H-0012 README; the star had
  a dust shell).

## 5. Efficiency model

ε_g(L) = A_g × D(F) × Tr(L, d_g), each factor from a file, each sampled in the Monte Carlo.

- **Tr, classification and ranking.** `hunts/H-0012/work/injection_h0012a_v2.csv`: the fraction of
  injected fades with `inj_rank_v2` ≤ N_review, per distance bin (0-2, 2-5, 5-8, 8-11 Mpc, the
  file's own summary bins) and luminosity node. Baseline: cross-match flags "clean", both host
  pools together, the mean of the DS1-shaped and BH1-shaped templates. Each cell is a
  Beta(k+1, n−k+1) draw. Between luminosity nodes: linear in log L. **Below 4×10³ L☉: zero. Above
  6×10⁴ L☉: the 6×10⁴ value** (no credit for extra brightness). Alternatives shown: "inherit"
  flags; quiet pool only; each template alone.
- **D, candidate creation.** The ranking injection puts fades into light curves of sources that
  already are candidates, so it does not test whether a vanishing star becomes a candidate at all.
  `hunts/H-0012/work/completeness_{M31,NGC6946}.json` does (raw-image injection, `vanish` shape
  for the BH1 template, `ds1` shape for the DS1 template, "union" channel), in three regions of
  two galaxies. Baseline: for every galaxy, at the star's W1 flux at that galaxy's distance, the
  **lowest** of the three measured curves (Beta draws per magnitude node, linear in magnitude;
  zero fainter than the faintest node, the brightest node's value brighter than the brightest
  node). Multiplying D and Tr counts some noise losses twice; that lowers ε, the conservative
  direction for a claim of sensitivity. Alternative shown: D = 1.
- **A_g, searched fraction.** 1 − `light_masked_v1` for the 7 galaxies in
  `hunts/H-0012/work/mask_census_v2.csv`; 0.94 for every other galaxy (H-0012 README: masks remove
  about 6% of NGC 6946's area). Per-galaxy masked fractions for the other galaxies are not on
  disk. Alternative shown: 0.80 for the others.
- **Galaxies with no measured efficiency get zero.** The injection drew hosts only from galaxies
  with at least 3 candidates. Baseline: a galaxy with fewer than 3 merged candidates in
  `triage_h0012a_v2_summary.json` (`per_galaxy.n`), or absent from it, or flagged
  `separate_project` (LMC, SMC: not run), has ε = 0. Alternative shown: such galaxies get their
  distance bin's efficiency.
- **Time.** The injection drew onsets uniformly in 2012.5-2020.0 (DS1 template, peak date) and
  2010.8-2019.0 (BH1 template, fade start). Baseline T = those windows (7.5 and 8.2 yr; the mean,
  7.85 yr, for the mean template); ε = 0 for a collapse outside them. Alternative shown: T = 14.5 yr
  (2010.0-2024.5) at the same efficiency, an upper bound.
- **Distances** for Tr and D: `dist_mpc` as the injection file has it for a galaxy (TRGB/Cepheid
  overrides), else UNGC `Dist`.

## 6. The two known candidates: decided now

- **N6946-BH1 is not a detection in this exposure.** The star failed in 2009, before the first
  WISE image (2010) and before the efficiency window (onsets from 2010.8). WISE saw the tail of its
  infrared remnant. It is also not blind: the halo-mask change was prompted by it.
- **M31-2014-DS1 is inside the exposure** (M31, onset in window, ranked #2), **but it is not a
  blind detection** (the score was shaped on it) **and its nature is disputed** (Beasor et al.
  2026: a merger is plausible; De et al. 2026: a failed supernova).
- Therefore: results are given for **n = 0** (DS1 is not a failed supernova, or is set aside as
  the object the search was built on) and for **n = 1** (DS1 counts). Upper limits only. **No lower
  limit on f and no "measured fraction" will be claimed from a non-blind recovery**, whatever the
  numbers say. n = 2 is shown once for completeness and labelled as not justified.

## 7. Statistic

- Monte Carlo: 20,000 draws, seed 23, of every Beta cell, the lognormal rate factor and (M2) the
  Gamma supernova count; each draw gives one exposure E_i.
- **Classical:** Poisson (Garwood) 90% upper limit μ₉₀(n) (2.303 for n = 0, 3.890 for n = 1);
  f₉₀ = μ₉₀ / E at the median E; and the same with the uncertainty of E marginalised (the f at
  which the mean over draws of P(N ≤ n | f E_i) equals 0.10).
- **Bayesian:** flat prior on f in [0, 1]; posterior ∝ mean_i Poisson(n | f E_i); 90% quantile.
  The prior alone gives 0.90, so a Bayesian limit near 0.9 is the prior speaking.
- For M2 the same with f/(1−f) in place of f.

## 8. What the words will mean

- **Uninformative:** the marginalised classical 90% limit for n = 0 exceeds f = 1 (equivalently
  E below about 2.3 core collapses). Then no limit is quoted; the number reported is E, "expected
  detections if every core collapse failed".
- **Informative but not competitive:** a limit f₉₀ < 1 that is weaker than 0.35 (Adams et al.
  2017's limit if their candidate is rejected).
- **Competitive:** f₉₀ ≤ 0.35 for n = 0 under P1, M1, baseline efficiency. The alternatives must
  be shown beside it whichever way they point.
- The headline is the baseline (M1, P1, N_review = 30, D = lowest curve, unmeasured galaxies zero,
  T = injection windows). Every alternative in sections 3-5 is reported one at a time against it,
  plus one "everything optimistic" row labelled as an upper bound on sensitivity.

## 9. Not done

No H-0012 pipeline is rerun, no image is fetched, no existing file is edited. Status when finished:
one investigator, not refereed.
