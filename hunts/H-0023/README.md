# H-0023: what the H-0012 null says about the failed-supernova fraction

Opened 2026-11-28. A calculation on H-0012's products, not a new search of the sky.

**Status.** One investigator, one pass, not refereed. Everything below is recomputed by
`scripts/01_limit.py` from files in the repository (one optional table reads the run directory
outside it). No H-0012 pipeline was rerun and no image was fetched. The model was fixed in
`PREREGISTRATION.md` before the script existed. Nothing here has been sent anywhere.

## Question

H-0012 searched 14 years of WISE images of the star-forming galaxies within 10 Mpc for luminous
stars that vanished, to learn how often a massive star collapses without a supernova. It found no
new candidate. It never said what that silence is worth. If a fraction f of all core collapses
fail, how many should H-0012 have found, and what limit on f follows?

## Summary

- **The search is uninformative about f.** If *every* core collapse failed (f = 1), H-0012 would
  have been expected to find **0.27** failed supernovae (68% range 0.17 to 0.42). At f = 0.2 the
  expectation is **0.054** (0.034 to 0.085). Finding none is what one expects 76% of the time even
  at f = 1. The 90% upper limit is f < 9.7, which is no limit: f cannot exceed 1.
- A 90% limit of any kind needs 2.3 expected detections at f = 1. The search is short by a factor
  of **8.5**. To match the published limit (f < 0.35, Adams et al. 2017) it is short by a factor
  of **24**.
- **The sample itself is too small for the star-formation route.** The 316 searched galaxies
  produce 42 core collapses per century by their catalogued star formation rates. Over the 7.85
  years in which the efficiency was measured that is 3.3 events. A perfect search (every event
  found) would give f < 0.80. No improvement to the pipeline alone makes this competitive.
- Normalised instead to the 14 core-collapse supernovae actually recorded in these galaxies in 15
  years (twice what the star formation rates predict), the same search gives f < 0.79 at 90% for
  no detection and f < 0.87 if M31-2014-DS1 is counted. That is formally a limit and it is far
  weaker than every published one (0.23 to 0.40). It should not be quoted as a constraint.
- **Where the sensitivity goes:** 85% of it is in galaxies at 2-5 Mpc, and 28% in one galaxy
  (IC 342). The 66% of the sample's star formation that lies beyond 5 Mpc contributes 2%.
- No conclusion about f is drawn from the two recovered candidates. Neither is a blind detection
  (decided in advance; see below).

## What was fixed in advance

`PREREGISTRATION.md` (written before any exposure, rate or limit was computed; it lists what I
had already seen, and my guess that the result would be "uninformative or nearly so"):

- **Found** means ranked in the top 30 of the failed-SN list, because that is as deep as any
  referee report shows a list being read. A star that was detected and never looked at was not
  found.
- **Rate, M1 (primary):** core collapses per year = k × SFR, with k the number of 8-100 M☉ stars
  per solar mass formed for a Salpeter IMF over 0.1-100 M☉, and a 0.2 dex lognormal uncertainty.
  **M2 (alternative):** normalise to the core-collapse supernovae recorded in the sample.
- **Progenitors:** P1 (primary) red supergiants of log L/L☉ = 5.1 to 5.5; P2 all red supergiants,
  4.5 to 5.5; P3 a bare 5500 K yellow supergiant of log L = 5.0; P4 a twin of M31-2014-DS1.
- **Efficiency** = searched fraction × candidate creation × ranking, each from an H-0012 file, and
  **zero wherever it was not measured**: below the faintest injected luminosity, outside the
  injected onset dates, and in galaxies the injection could not use.
- **The two known candidates.** N6946-BH1 failed in 2009, before WISE's first image and before
  the measured onset window, so it is not a detection in this exposure. M31-2014-DS1 is inside the
  exposure but the score was shaped on it and its nature is disputed in 2026. Results are given
  for n = 0 and n = 1; no lower limit on f is claimed from a non-blind recovery.
- **Statistic:** Poisson 90% upper limit, with the efficiency and rate uncertainties marginalised
  over 20,000 Monte Carlo draws (seed 23); a Bayesian limit with a flat prior on f in [0, 1].
- **"Uninformative"** = the marginalised 90% limit for n = 0 exceeds f = 1.

## Ingredients, and where each comes from

All H-0012 paths are under `hunts/H-0012/work/`; all outputs under `hunts/H-0023/work/`.

| ingredient | value | from | written to |
|---|---|---|---|
| galaxies | 318 targets; 316 searched (LMC and SMC were set aside and not run); 9 have no SFR and count as zero | `targets_10mpc.csv` | `ingredients.json` |
| star formation rate | 56.6 M☉/yr summed over the searched galaxies. UNGC FUV/Hα values, corrected for Galactic extinction only, so lower limits | `targets_10mpc.csv` (`logSFR`) | `ingredients.json`, `per_galaxy.csv` |
| core collapses per M☉ | k = 0.0074 (computed, Salpeter) | `scripts/01_limit.py` | `ingredients.json` |
| core-collapse rate | 0.42 per year, 42 per century | product of the two rows above | `ingredients.json` |
| supernovae recorded (M2) | 14 core-collapse SNe, 2011 Jun to 2024 Apr, in a list said to cover 2009.5-2024.5 (15 yr). The star formation rates predict 6.3 in 15 yr | `triage_h0012b_benchmarks.csv` | `ingredients.json` |
| time searched | 22 to 25 epochs per tile in all but two galaxy-tile pairs, 2010 to 2024. Efficiency exists only for onsets in 2012.5-2020.0 (DS1 shape) and 2010.8-2019.0 (BH1 shape): 7.5 and 8.2 yr, mean 7.85 | epochs: run reports outside the repo; windows: `scripts/merge_triage.py` | `epochs_per_galaxy.csv`, `ingredients.json` |
| ranking efficiency | 8,000 synthetic fades, 4 luminosities × 2 shapes, ranked against the real list. Top-30 recovery at 2.5×10⁴ L☉ (W1): 89% within 2 Mpc, 44% at 2-5, 18% at 5-8, 1% at 8-11 Mpc | `injection_h0012a_v2.csv` | `efficiency_cells.csv` |
| candidate creation | raw-image injection in three regions of two galaxies; 50% recovery near 35-65 µJy. The lowest of the three curves is used for every galaxy | `completeness_M31.json`, `completeness_NGC6946.json` | `completeness_nodes.csv` |
| searched fraction | 1 − masked W1 light for 7 galaxies (M82: 92% masked); 0.94 for all others | `mask_census_v2.csv`; H-0012 README | `per_galaxy.csv` |
| galaxies with a measured efficiency | 118 of 316, holding 83% of the star formation. The other 198 have fewer than 3 candidates, so the injection had no host light curves there | `triage_h0012a_v2_summary.json` | `per_galaxy.csv` |
| W1 share of the luminosity | 0.143 for a 3500 K blackbody, 0.048 for 5500 K (computed) | `scripts/01_limit.py` | `ingredients.json` |

The 89 / 44 / 18 / 1% figures are the baseline cells (clean flags, both host pools, both shapes
together: 93 of 104, 201 of 462, 51 of 286, 2 of 148 in `efficiency_cells.csv`).

## Result

Expected number of failed supernovae **found**, against f (`work/expected_vs_f.csv`; median and
68% range over the Monte Carlo draws). M1 unless marked.

| assumption | f = 0.1 | f = 0.2 | f = 0.5 | f = 1 |
|---|---|---|---|---|
| **baseline (P1, top 30)** | 0.027 | **0.054** (0.034-0.085) | 0.135 | **0.27** (0.17-0.42) |
| P2, all red supergiants | 0.013 | 0.026 | 0.066 | 0.13 |
| P3, bare yellow supergiant | 0.001 | 0.002 | 0.005 | 0.010 |
| P4, DS1 twin | 0.008 | 0.015 | 0.038 | 0.075 |
| baseline, normalised to recorded SNe (M2) | 0.070 | 0.157 | 0.63 | unbounded |
| everything optimistic (upper bound, not what was done) | 0.22 | 0.45 | 1.12 | 2.24 |
| a perfect search of these galaxies (efficiency 1) | 0.33 | 0.66 | 1.64 | 3.28 |

Limits at 90% (`work/variants.csv`, `work/limits.json`). "None" means the limit lies above f = 1.

| | expected at f = 1 | n = 0 | n = 1 (DS1 counted) |
|---|---|---|---|
| **baseline, M1** | 0.27 | **none** (f < 9.7) | none (f < 17) |
| baseline, M2 | 0.63 per unit f/(1−f) | f < 0.79 | f < 0.87 |
| everything optimistic, M1 | 2.24 | none (f < 1.17) | none (f < 2.1) |
| perfect search, M1 | 3.28 | f < 0.80 | none (f < 1.4) |
| perfect search, M2 | 7.6 per unit f/(1−f) | f < 0.24 | f < 0.35 |

- The Bayesian limit for the baseline is f < 0.886. The flat prior alone gives 0.900. The data
  moved it by 0.014: that is the prior speaking, and it is not a result.
- n = 2 (both known candidates counted) was computed once and is not justified: BH1 lies outside
  the exposure. It gives no limit either (f < 24).
- The M2 row is a limit only in the sense that f near 1 would mean ten unseen collapses for every
  recorded supernova. It says nothing about f below 0.79.

**One alternative at a time** (expected detections at f = 1, baseline 0.27; `work/variants.csv`):

| change | expected at f = 1 |
|---|---|
| referee reads only the top 10 / the top 100 | 0.20 / 0.32 |
| injected star inherits its host's contaminant flags | 0.24 |
| hosts: quiet positions only / any candidate only | 0.33 / 0.21 |
| DS1 shape only / BH1 shape only | 0.24 / 0.30 |
| no candidate-creation loss (D = 1) | 0.65 |
| 20% masked in galaxies without a census | 0.23 |
| unmeasured galaxies given their distance bin's efficiency | 0.30 |
| all 14.5 years at the measured efficiency | 0.50 |
| perfect ranking (every candidate read and recognised) | 0.51 |

No single alternative, and not all the optimistic ones together, reaches the 2.3 a limit needs.

## Compared with published limits

Quotes are from the abstracts, fetched from arXiv on 2026-11-28.

| search | data | result |
|---|---|---|
| Gerke, Kochanek & Stanek 2015 (arXiv:1411.1761) | LBT, 27 galaxies within 10 Mpc, 4 yr, 3 SNe, 1 candidate | f ≃ 0.30, 90% limits 0.07 ≤ f ≤ 0.62; f < 0.40 if the candidate is rejected |
| Adams et al. 2017 (arXiv:1610.02402) | same survey, 7 yr, 6 SNe, 1 candidate | f = 0.14 (+0.33, −0.10) at 90%; f < 0.35 if rejected |
| Neustadt et al. 2021 (arXiv:2104.03318) | same survey, 11 yr | f = 0.16 (+0.23, −0.12) at 90%, "assuming only one clearly detected failed SN" |
| Byrne & Fraser 2022 (arXiv:2201.12187) | PTF/ZTF, 231 galaxies, 10 yr, none found | 95% limits: f < 0.61, 0.33, 0.26, 0.23 for events of absolute magnitude −11, −12, −13, −14 |
| **H-0012 (this note)** | WISE, 316 galaxies within 10 Mpc, 7.85 yr of measured efficiency | **no limit**; 0.27 expected at f = 1 |

- No 2023-2026 paper with a new value of f was found (two web searches; not exhaustive). The
  recent papers argue about the two candidates instead. Beasor et al. 2024 (arXiv:2309.16121):
  N6946-BH1 is "a blend of at least 3 sources" and the data "match expectations for a stellar
  merger". De et al. 2026 (arXiv:2601.05774): M31-2014-DS1 is "consistent with the failed
  explosion of a ≈ 12-13 M☉ yellow supergiant". Beasor et al. 2026 (arXiv:2601.05317): "a
  luminous mid-infrared source persists" and a merger "also seems to provide a plausible
  explanation".
- The LBT numbers are M2-style: failed candidates against successful supernovae in the same
  galaxies. They rest on 27 galaxies watched to a depth where a vanishing supergiant is seen
  almost everywhere. H-0012 has twelve times the galaxies and a mean efficiency of 8%
  (`eff_bar_median`, `work/variants.csv`).
- At the LBT value f = 0.16, H-0012 expects 0.043 detections under M1 (`expected_vs_f.csv`). It
  cannot confirm or contradict that number.

## What dominates the uncertainty

- **Not the statistics of the injections.** The 68% range on the baseline (0.17 to 0.42) is almost
  all the 0.2 dex put on the rate. The model choices move the answer more: the progenitor (0.27
  for P1, 0.01 for a bare yellow supergiant), the candidate-creation curve (0.27 or 0.65) and the
  rate normalisation (M2 is 2.3 times M1).
- **The rate normalisation is unsettled by a factor of two.** The catalogue's star formation
  rates predict 6.3 core-collapse supernovae in 15 years; the benchmark list holds 14. The rates
  are stated lower limits (no internal extinction), and the list is not clean (below). Both push
  the same way.
- **Distance.** SFR-weighted efficiency (P1, `per_galaxy.csv`): 83% within 2 Mpc, 21% at 2-5 Mpc,
  0.4% at 5-8 Mpc, 0.01% at 8-11 Mpc. Those four shells hold 1%, 33%, 37% and 29% of the star
  formation.

## What would tighten it most

In order of size, from `work/variants.csv` and `work/limits.json`:

1. **Depth beyond 5 Mpc.** Two thirds of the star formation is there, at under 1% efficiency.
   Reaching at 5-10 Mpc the 21% the search has at 2-5 Mpc would roughly triple the exposure
   (37 M☉/yr × 0.21 against the present 0.27/7.85/0.0074 = 4.6 effective M☉/yr). WISE's 6" beam and
   depth do not allow it; that is a job for Spitzer archives, JWST or Roman, not for this pipeline.
2. **Candidate creation in crowded disks** (0.27 → 0.65). The baseline applies M31's mid-disk
   curve everywhere because completeness was measured in only two galaxies. Running
   `completeness.py` on IC 342, NGC 2403, M83 and NGC 5128, which carry 43% of the exposure, would
   replace a bound with a measurement.
3. **Onsets outside the injected windows** (0.27 → 0.50 at most). The injection covers 7.85 of
   14.5 years. Extending it to 2020-2023 onsets costs nothing but a rerun of `inject`.
4. **Reading deeper than rank 30** gains little (0.27 → 0.32 for the top 100). Triage is not the
   bottleneck; perfect ranking would not reach 0.6.

Items 2 to 4 together (the "everything optimistic" row, 2.24) still leave the star-formation
route short of any limit, and a perfect search reaches only f < 0.80. The honest use of this
data set is the M2 route: with efficiency measured per galaxy and a checked supernova list, a
search this size reaches f < 0.24 only if it is perfect. H-0012 at 8% efficiency is a factor of
seven in exposure from f < 0.35 under M2 (0.63 against the 4.3 that f < 0.35 needs).

## Missing on disk

- **Per-galaxy time coverage.** Epoch dates per galaxy are not in the repository. Epoch counts
  come from `~/oddsky-runs/h0012a/*/report.json`; without that directory the script skips the table.
- **Efficiency in 198 of 316 galaxies** (17% of the star formation): no injection hosts there.
- **Candidate-creation completeness in 314 of 316 galaxies.**
- **Masked fraction for 309 galaxies.** The census covers the 7 worst nuclei only.
- **A record of what the referees read.** No file lists the ranks inspected. "Top 30" is my
  reading of the two reports.
- **Efficiency for onsets before 2010.8 and after 2020.0**, and for any light curve that is not
  DS1-shaped or BH1-shaped (for instance a collapse whose ejected envelope *brightens* in the
  mid-infrared for years).
- **A dust model for the progenitors.** W1 luminosities are bare photospheres. Circumstellar dust
  raises them (DS1's W1 output was 1.6×10⁴ L☉ on about 10⁵ L☉), so P1 and P2 lean pessimistic and
  P3 is a floor.

## Limitations

- The ranking injection adds a fade to the light curve of an existing candidate. It tests the
  classifier and the score on real noise, not the detection step; the candidate-creation factor
  is multiplied in to cover that, and the product counts some noise losses twice. The true
  efficiency lies between the baseline and the D = 1 row.
- Ranks are against the h0012a population. The h0012b rerun changed that population by 37
  survivors; the effect on ranks was not recomputed.
- Hosts were drawn uniformly over galaxies, not by star formation, and efficiencies are pooled in
  four distance bins. IC 342 carries 28% of the exposure on the strength of its bin's average and
  a catalogue SFR of 3.5 M☉/yr behind heavy Galactic extinction.
- Star formation rates are at UNGC distances while the efficiency uses the triage distances
  (NGC 6946: 5.89 against 7.72 Mpc). Rescaling would raise NGC 6946's rate by 1.7 and change the
  exposure by under 1%.
- M2 uses the benchmark list as it stands. At least one entry is not in the sample: SN 2022bqt,
  a Type Ic-BL listed under M31 at 0.77 Mpc, is a background supernova. The list's first event is
  2011 June although its window is said to open in 2009.5. Dropping one event lowers M2's
  exposure by 7%.
- k assumes the UNGC calibration is on a Salpeter 0.1-100 M☉ scale. I could not confirm that from
  the Karachentsev & Kaisina 2013 abstract.
- "Failed supernova" here means a star whose mid-infrared light drops by 90% and stays down. A
  collapse that leaves a bright, long-lived infrared remnant is not counted by this efficiency.
- One investigator wrote the model, the code and this text. The preregistration was not sealed
  with a hash, only written first.

## Reproduce

```bash
uv run pytest -q tests/test_ratelimit.py           # 14 tests, 2 s
uv run python hunts/H-0023/scripts/01_limit.py     # about 2.5 min, offline
```

## Files

- `PREREGISTRATION.md`: the model, the treatment of the known candidates and the meaning of
  "uninformative", fixed first.
- `scripts/01_limit.py`: everything above.
- `src/oddsky/analysis/ratelimit.py`, `tests/test_ratelimit.py`: the reusable part. Poisson
  limits (classical; classical with the exposure marginalised; Bayesian with a flat or Jeffreys
  prior and a ceiling), efficiency-weighted exposure, Beta draws for injection efficiencies.
- `work/ingredients.json`: rates, counts, windows, the supernova list.
- `work/efficiency_cells.csv`, `work/completeness_nodes.csv`: recovered and injected counts per cell.
- `work/per_galaxy.csv`: distance, SFR, efficiency and share of the exposure for each galaxy.
- `work/variants.csv`, `work/expected_vs_f.csv`, `work/limits.json`: every row of the tables above.
- `work/epochs_per_galaxy.csv`: epoch counts per galaxy and tile (from the run reports).
