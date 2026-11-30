# H-0027: completeness against real artificial stars

Opened and run 2026-11-29. An astronomer who works on resolved stellar populations told the project that the thing he
would do with unlimited resources is artificial-star tests for every dataset, because everyone runs them privately and
nobody shares them. H-0020 built a tool, twice-seen, that claimed to be "the part of an artificial-star test the sky has
already run" and had never been compared with one. This hunt makes that comparison, and then asks the larger question:
can the published artificial stars of some fields predict the completeness of a field that has none?

**Status.** Both preregistered tests failed. Twice-seen does not agree with artificial stars within the stated bars
(one field of six is off by 1.26 mag, for a reason that is a property of the method). A transparent crowding formula
fitted to PHAT's artificial stars misses held-out fields by 0.27 mag and M33 by 0.56 mag; gradient boosting passes the
M31-to-M33 test at 0.17 mag and nothing else. No test here crosses from one photometric reduction to another, and for
"any archival field reduced by anyone" the idea is blocked on data that do not exist in public. Not refereed. Nothing
has been sent anywhere. Preregistration: `PREREGISTRATION.md`, commits `65e43fe` (before any comparison) and `7fd54fc`
(amendment answering two critics, before any fit).

## Abstract

Artificial-star tables are public for more fields than the project believed: 299,998 stars in six M31 fields (PHAT)
and 187,116 in four M33 regions (PHATTER) at VizieR, and completeness cubes from 214 million artificial stars in 76
fields of 14 galaxies (GHOSTS) at MAST. Test A graded shallow catalogues against deeper ones where the shallow one has
artificial stars. In five ANGST fields the half-recovery magnitude from twice-seen differs from the artificial stars'
by −0.11, +0.04, −0.12, −0.03 and +1.26 mag; the last is a field whose overlap with the deep catalogue is its sparse
corner. One GHOSTS field allowed a whole-curve comparison and had too few stars to decide. M31-like crowding could not
be tested at all: PHAT's artificial stars grade PHAT, and nothing public is deeper. Test B fitted a six-number formula
(sky noise, starlight, confusion by fainter stars, blending by brighter ones) and scored it on fields it had not seen.
It failed every bar, including on the fields it was fitted to. Across GHOSTS galaxies and programmes a version of it
predicts the 50% magnitude to 0.13 mag in the median, no better than scaling by exposure time, though far better in
the crowded third and in the tail. What is packaged is a module that reads artificial-star tables and measures
crowding from a catalogue, and a card script that prints its own measured error first.

## 1. Prior art

Searched on 2026-11-29 (17 web queries, listed in the search agent's report and summarised here; abstracts or HTML
fetched where marked F, search-result snippet only where marked S).

**Where the artificial stars are.**

| survey | what is public | where | size |
|---|---|---|---|
| PHAT, M31 (Williams et al. 2014, ApJS 215, 9) | every artificial star: position, input and output magnitude in six bands, six fields | VizieR J/ApJS/215/9 table6 (F, downloaded) | 299,998 rows, 35 MB as text |
| PHATTER, M33 (Williams et al. 2021, ApJS 253, 53) | position, input magnitude, output minus input, S/N and good-star flag in six bands, four regions | VizieR J/ApJS/253/53 table3 (F, downloaded) | 187,116 rows, 32 MB |
| GHOSTS (Radburn-Smith et al. 2011, ApJS 195, 18) | completeness in bins of sky, F606W and colour, per field; not the stars | MAST `pub/hlsp/ghosts/data/<galaxy>/*_artificial.fits.gz` (F, downloaded) | 76 files of 50 to 80 kB |
| ANGST (Dalcanton et al. 2009, ApJS 183, 67) | one 50% magnitude per field and filter (Table 4) | the paper (F, parsed to `work/angst_table4.csv`) | 340 rows |
| PHAT 2023 reprocessing, PHAST, Scylla, JWST ERS 1334, LUVIT | papers describe the tests; no artificial-star file is in the MAST directories (`work/probe.txt`) | | |
| ACS Globular Cluster Treasury (Anderson et al. 2008) | said to be public at a university page | not tested | |
| SMIDGE, METAL | nothing retrieved | | |

None needs an account. Neither PHAT nor PHATTER lists its artificial stars on its MAST page, which is where this hunt
and two outside critics first looked and concluded they were not public. The main CDS site answered "page
unavailable" all day; the tables came from the CfA mirror, where the 117-million-row PHAT photometry table returns no
rows for any position (with no error), so the catalogues around the six fields were cut from the MAST brick files.

**Is an artificial-star surrogate already published?** Not one that is trained on some fields and validated on a field
or galaxy it has not seen; that was not found, which is not proof it does not exist. The nearest things:

- Harris & Speagle 2024 (arXiv:2405.19135, F): a network giving recovery probability from magnitude, colour, sky noise
  and crowding, above 94% accurate, trained and tested inside one galaxy at a time (random 80/20 split), recovery
  only. This is the feature set of Test B; what it lacks is the held-out field.
- PHAT itself assigns completeness across M31 from six fields by local stellar density (Williams et al. 2014 Table 9;
  2023 Table 4; PHATTER Table 3): binned tables, each with its own density definition, no fitted function.
- Olsen, Blum & Rigaut 2003 (AJ 126, 452, F): the analytic crowding limit from the luminosity function and the
  resolution. The rule-of-thumb baseline below.
- The BEAST noise model (Gordon et al. 2016, F abstract) interpolates artificial stars in flux and density within a
  survey. Cantat-Gaudin et al. 2023 (F): Gaia's completeness from one crowding number, calibrated on one survey and
  applied to the sky: the same idea, for a different instrument, and it works to a few per cent.
- Injection at survey scale: Balrog (DES), SynPipe (HSC), Obiwan (DESI), Rubin's `source_injection` (S or from
  memory), and emulators of Balrog (S). Not crowded-field stellar photometry.

## 2. Test A: is twice-seen right?

An artificial-star test grades the catalogue the stars were injected into. So the two methods can be compared only
where the catalogue with artificial stars is the shallow one and something deeper covers it. That rules out the test
as first proposed (the Hubble Source Catalog against PHAT would measure the Hubble Source Catalog, which has no
artificial stars) and it rules out M31 altogether. `scripts/05_test_a.py`.

**A1. Five ANGST short visits against long visits** (`work/test_a1.csv`). F814W, magnitude where recovery is one half.

| field | artificial stars (ANGST Table 4) | twice-seen, 0.75 mag tolerance (68% interval) | D | twice-seen as in H-0020 | share of the short visit's stars inside the common sky | bright stars per arcsec², whole field / common sky |
|---|---|---|---|---|---|---|
| Garland (NGC 3077 wide 1) | 26.04 | 27.30 (27.29 to 27.30) | **+1.26** | 27.28 | 16% | 0.47 / 0.12 |
| KKH 37 | 27.03 | 26.92 (26.91 to 26.94) | −0.11 | 26.91 | 98% | 0.02 / 0.03 |
| NGC 4163 | 26.94 | 26.98 (26.97 to 26.98) | +0.04 | 26.96 | 99% | 0.23 / 0.26 |
| M81 field 2 | 27.19 | 27.07 (27.06 to 27.08) | −0.12 | 27.07 | 10% | 0.18 / 0.09 |
| IC 2574 | 27.34 | 27.31 (27.30 to 27.33) | −0.03 | 27.27 | 12% | 0.49 / 0.82 |

- Bar: every |D| ≤ 0.20 and |mean D| ≤ 0.10. **Failed**: Garland is +1.26 and the mean is +0.21.
- Garland is not noise. The short visit covers the body of NGC 3077; the deep visit overlaps its edge, which holds 16%
  of the stars at a quarter of the density. ANGST's number is for the field; twice-seen's is for the overlap. Both are
  right, and they answer different questions. A user who reads 27.3 as "this catalogue's limit" is wrong by 1.3 mag.
- In the two fields where the common sky is the whole field (KKH 37, NGC 4163), D is −0.11 and +0.04. In both, the
  deep visit's signal-to-noise at that magnitude is only 8 and 7, so the "truth" is barely truth.
- The intervals are bootstrap over stars and are much smaller than the differences: the disagreement is systematic.
  The published limits are quoted to 0.01 mag with no error.

**A2. A whole curve, GHOSTS** (`work/test_a2.csv`, `work/test_a2_curves.csv`). NGC 891 field 3 (676 s) lies inside
field 2 (7,712 s). For each of 4,916 deep-field stars in the common sky the shallow field's artificial-star cube was
read at the star's magnitude, colour and sky, so both curves average over the same stars.

| | twice-seen | artificial stars | difference (68% interval) | bar |
|---|---|---|---|---|
| 50% magnitude, F606W | 26.83 | 26.88 | −0.05 (−0.38 to +0.05) | 0.20 |
| mean completeness more than 0.5 mag above the limit | | | +0.064 (−0.03 to +0.13) | 0.05 |
| rms over 8 valid bins | | | 0.029 | 0.10 |

- By the letter this **fails** on the plateau (+0.064 against 0.05). In fact it cannot decide: only one bin, of 21
  stars, lies more than 0.5 mag above the limit. The sign is the predicted one (twice-seen reads high).
- The second pair (M83 field 2 in field 1) is **untested**: the tool refused it (32 matches against 21 expected by
  chance; the fields barely touch).
- A systematic not in the intervals: the cube headers give each axis an origin and a step and do not say whether the
  origin is a bin edge or a bin centre. Edge was assumed. If it is centre, every artificial-star magnitude here moves
  0.125 mag brighter.

**The tool's two known gaps.** A magnitude tolerance and a class axis (`mag_tol`, `by`) were added to
`twiceseen.quality`. The tolerance rejected 90 to 716 positional matches per ANGST field and moved the half-recovery
magnitude by +0.005 to +0.04 mag: toward the artificial stars in three fields, away in two, and not at all in NGC 891.
It is therefore an option and not the default (the rule fixed in advance). The colour axis matters more: the bluest
third of stars is recovered 0.12 to 0.43 mag deeper than the reddest in every field with both (`m50_colour1`,
`m50_colour3`), which is the second filter's cut, as the H-0020 referee said.

**Verdict.** Fails as preregistered. What can be said: where the two catalogues cover the same sky, twice-seen's
half-recovery magnitude was within 0.12 mag of the artificial stars' in four low-crowding fields; where they do not,
it describes the overlap and can be wrong for the catalogue by more than a magnitude; its completeness curve has been
checked against one field with about 135 stars brighter than the limit. Only dwarf-galaxy and outer-disc fields were
tested. The sentence "the sky has already run part of your artificial-star test" was removed from the
module and the command, and `hunts/H-0020/README.md` is marked.

## 3. Test B: can completeness be predicted?

**Inputs** (`scripts/03_features.py`, `work/fields.csv`). For every artificial star, from the survey's own good-star
catalogue in 2 arcsec cells smoothed over 6 arcsec: n(<m), the density of stars brighter than it; V(>m), the summed
squared flux of fainter ones; F, the summed flux. The ten fields span 0.22 to 23 stars per arcsec² brighter than
F814W = 23 in M31 and 0.42 to 3.3 in M33.

**Methods.** M0: the formula in `oddsky.analysis.completeness`, six fitted numbers per band. M1: gradient boosting on
magnitude, colour and four fixed-magnitude densities. Nearest: the completeness curve of the training field closest in
density. Olsen: the 2003 rule with nothing fitted (crowding error of 0.1 mag in one resolution element), and, added
after a first look and labelled so, the same rule with its one threshold fitted.

**Result** (`work/test_b_summary.csv`, `work/test_b.json`; e is the error in the 50% magnitude of a cell, a cell being
field × band × third of local density; 54 cells in B1, 36 in B2).

| test | | M0 formula | M1 boosting | nearest field | Olsen, nothing fitted | Olsen, one number fitted | bar |
|---|---|---|---|---|---|---|---|
| B1 held-out field (M31) | median \|e\|, mag | 0.27 | 0.28 | 0.89 | 2.84 | 1.15 | 0.15 |
| | 90th percentile | 0.71 | 0.76 | 1.26 | | 2.89 | 0.40 |
| | calibration error | 0.058 | 0.028 | 0.113 | | | 0.03 |
| | cells with no limit predicted | 0 | 3 | 0 | | | |
| B2 sister survey (M31 to M33) | median \|e\|, mag | 0.56 | **0.17** | 0.34 | 3.15 | 0.79 | 0.25 |
| | 90th percentile | 0.95 | 0.46 | 0.75 | | 1.98 | |
| | calibration error | 0.096 | 0.017 | 0.032 | | | 0.05 |
| B5 held-out camera (F814W formula carried to F160W) | median \|e\|, M31 / M33 | 0.52 / 0.56 | | | 3.30 / 3.34 | 1.35 / 0.89 | 0.25 |
| | the formula fitted to F160W directly | 0.22 / 0.65 | | | | | |

- **B1 fails for both models.** They beat both baselines and miss the bar by a factor of two.
- **B2: the formula fails and is worse than borrowing the nearest field's curve.** Gradient boosting passes (0.17 mag,
  calibration 0.017, better than both baselines). Per the amendment this is called interpolation: PHATTER copies
  PHAT's cameras, filters, exposures, code and team, and M33's densities lie inside M31's range. I could not confirm
  the two DOLPHOT parameter files are identical.
- **B5 fails.** Scaling the crowding areas by the PSF width squared does not carry the formula from ACS to WFC3/IR.
- **Offset and scatter fail** (`work/test_b_kernel_summary.csv`, 918 and 324 bins). The formula's median offset is
  wrong by 0.012 mag in B1 (bar 0.02, met) and 0.021 in B2, in neither case better than the nearest field (0.010,
  0.014); its scatter is 3.3 times the observed in the median in B1 and 1.2 in B2, with a tenth of bins beyond a factor
  40. The recovered stars' errors are skewed bright (84th-to-50th over 50th-to-16th percentile range 0.71 in the
  median), and in 11% of bins the median star is more than 0.1 mag too bright; no model here describes that shape.
- **Old against young fields.** The split fixed in advance does not separate anything: only one M31 field is on the
  "young" side of the median (the sparsest, brick 21: 0.59 for M0 and 0.81 for M1 against 0.25 and 0.20 for the other
  five), so in B1 "young" means "sparse". All four M33 regions are bluer than every M31 field (5 to 9% of bright stars
  blue against about 1%), so in B2 the split is the whole test. Whether stellar population matters at fixed density is
  not answered here.
- **Colour** (`work/test_b_colour.csv`). Near the limit in M33, F814W, observed recovery falls from 0.64 in the bluest
  third to 0.33 in the reddest; M0 predicts 0.29 to 0.17, M1 0.60 to 0.33. One band at a time is not enough.
- **Does the error grow away from the training set?** (`work/test_b_distance.csv`, `work/diagnose.json`.) For M1, yes:
  correlation 0.64 between |e| and the distance in log density to the nearest training field; 0.07 to 0.08 mag in the
  two densest fields, 0.81 in the sparsest, which no training field resembles. For M0, no (0.09): it is wrong
  everywhere. The card's "extrapolated" flag separates better from worse cells (B1: 0.22 inside, 0.45 outside for M0;
  0.21 and 0.42 for M1) and does not separate good from bad: flagged-in cells are still off by 0.2 mag.
- **Did boosting earn its place?** By the rule fixed in advance, yes (calibration better by 0.03 in B1; error lower by
  0.39 mag in B2). By the critics' standard, also yes out of sample in M33, where it beats the 2003 physics with fitted
  constants; in B1 it does not.

**Why the formula fails** (`scripts/07_diagnose.py`, after the fact). Fitted to all six fields and scored on the same
six, it still misses by 0.23 mag in the median and 0.62 at worst. The fit sends the sky term and the confusion term to
zero and explains everything with photon noise of catalogued starlight and blending by brighter stars: in every field
100% of its noise at the limit is the starlight term, and it predicts a signal-to-noise at half recovery that runs from
3 to 38 where the formula says it is 4. One repair, chosen and committed before it was run (`scripts/08_posthoc.py`:
drop the starlight term), did no better: 0.34 mag on held-out fields, 0.43 on M33, 0.19 in sample, and the confusion
term again went to zero. No second repair was tried. The form is wrong, not the transfer.

**GHOSTS: held-out galaxy and held-out programme** (`scripts/06_ghosts.py`, `work/ghosts_summary.csv`; 456 cells:
field × third of sky × blue or red; 50% magnitude in F606W). The same kind of formula in detected electrons, nine
numbers for the whole survey, with the sky level as the crowding input.

| test | cells | formula | nearest field | exposure scaling only | bar |
|---|---|---|---|---|---|
| B3 leave one galaxy out (14), median \|e\| | all 456 | 0.129 (0.120 to 0.133) | 0.151 | **0.109** (0.101 to 0.120) | 0.25, and below both |
| 90th percentile | | 0.33 | 0.95 | 1.25 | |
| least crowded third | 152 | 0.126 | 0.109 | 0.083 | |
| most crowded third | 152 | 0.143 | 0.361 | 0.216 | |
| exposure more than twice outside the training range (M81's two deep fields) | 12 | 0.132 | 0.701 | 0.212 | |
| B4 leave one programme out (13), median \|e\| | all 456 | 0.127 | 0.256 | **0.111** | 0.25, and below both |
| most crowded third | 152 | 0.145 | 0.659 | 0.220 | |

- **Both fail the bar as written**: the formula is inside 0.25 mag and beats the nearest field, and it does not beat
  "scale the limit by 1.25 log of the exposure ratio" in the median (0.129 against 0.109). It carries a bias of −0.08
  mag (too bright), −0.10 in the least crowded third, where the simple rule has none.
- Where crowding matters the formula is the better of the three (0.14 against 0.22 and 0.36 to 0.66), and its worst
  tenth is 0.33 mag against 1.25: the simple rule is good for most halo fields and badly wrong for disc fields.
- Distance moduli were typed from memory. Replacing them with one number for every galaxy changes the median from
  0.129 to 0.133: at these densities the distance hardly enters.
- No cell lacked a limit. B4 had no field outside the exposure range once a programme was removed.

**Verdict.** No preregistered Test B bar was met by the transparent model. The one pass (boosting, M31 to M33) is an
interpolation inside one reduction family. Read against the three outcomes fixed in advance: the formula does not
describe M31, let alone crowding in general; nearest-field beats it in M33, so the honest advice there is "borrow the
artificial stars of a similar field, expect 0.3 mag"; and Test A failed, so the twice-seen sentence came out.

## 4. What is packaged

- `src/oddsky/analysis/completeness.py`: reading artificial-star tables (`curve`, `crossing`, `kernel_table`,
  `calibration_error`), measuring crowding from a catalogue (`DensityMap`), the formula, its fit, its domain, the Olsen
  rule, and `card`. Its docstring states the measured failure. Tests: `tests/test_completeness.py` (8, synthetic, no
  network), which show the code recovers a formula planted in simulated data. That the code is right and the model is
  wrong for real data is the point of keeping both.
- `scripts/completeness_card.py CATALOGUE --band F814W`: writes `card.md`, `card.csv`, `card_limits.csv`, `card.png`.
  The first line of every card says the constants failed their tests and by how much; rows outside the training
  domain are marked "extrapolated: do not trust". Example: `work/card_example/` (M33 region 3: the card says 26.09,
  the real artificial stars say 26.74).
- `src/oddsky/analysis/twiceseen.py`: `mag_tol` and `by` options, a `row` column, and a corrected description.
- Gradient boosting is **not** packaged, though it earned it by the rule: its inputs are PHAT's (two bands' densities
  and a colour), it cannot be evaluated outside PHAT-like data, and it fails outside the trained density range.
  `scripts/04_test_b.py` refits it in a minute.

## What Oddsky got wrong here

- **The task as posed could not test what it meant to test.** "Grade the Hubble Source Catalog against PHAT and compare
  with PHAT's artificial stars" compares two different catalogues. It took reading the data to see it; the
  preregistration says so before any number.
- **"The largest unvalidated claim in the repo" was validated against five numbers and one thin curve.** That is all
  the public record allows without running new artificial stars, and it is less than the claim needs.
- **Both critics and I first concluded the artificial stars were not public**, from the MAST pages. They are at
  VizieR. A listing that lacks a file is not evidence the file does not exist (failure class
  `service_failure_read_as_negative`, in a new form).
- **My formula.** I wrote down a model with a starlight term that is nearly one number per field, gave the optimiser
  six free numbers and six fields, and preregistered it without fitting it to simulated PHAT-like data first. The unit
  tests pass because the simulation was drawn from the formula (failure class `reference_model_too_simple`).
- **The rule-of-thumb baseline was a straw man as I registered it.** The 0.1 mag rule marks where photometry is good
  to 10%, not where half the stars are found; it sits 3 mag bright. A fitted-threshold version was added afterwards
  and is labelled so.
- **A debugging run on partial data showed me held-out numbers** for two fields before the full run. Nothing was
  changed in the models afterwards except the added Olsen variant; the one post-hoc model was declared first.
- **Waiting loops that matched their own command line** ran until killed; one brick download was restarted three
  times before I measured that MAST serves ranges fifty times faster than streams.
- Distance moduli and several citations are from memory and are marked where used.

## Limits

- No test crosses a reduction. PHAT and PHATTER share one; GHOSTS is another and cannot be joined to them (different
  bands, both bands required, cubes indexed by sky). Completeness is a property of a reduction, and whether any of
  this transfers to a catalogue made with other settings is unknown.
- Ten fields with per-star artificial stars, in two galaxies at the same distance. Six training fields cannot
  constrain six numbers per band.
- Local crowding was measured from the catalogue being graded, which is incomplete where crowding is worst.
- The 50% magnitude is the easy number. Whether predicted artificial stars give the same star formation history as
  real ones was not tested; the offset and scatter models failed their own bars.
- Test A covers dwarf galaxies and outer discs only; nothing as crowded as M31's or M33's disc.
- GHOSTS cube bin convention: ±0.125 mag unknown. ANGST limits: no errors published.
- One investigator, one model family, no outside reader.

## What a professional would need to see before using this

1. Predicted against real artificial stars for a field from a programme and a reduction that were not in the
   training set, by someone other than the author.
2. The full error kernel, by band pair, including the bright tail, and a star formation history fitted with predicted
   and with real artificial stars agreeing within its random errors.
3. The DOLPHOT parameter files of the training surveys beside the constants, and a statement of which settings were
   never varied.
4. For twice-seen: its number printed with the sky it applies to, and a refusal to call it the catalogue's limit when
   the common sky is a fraction of the field.

Today none of the four exists. What exists and is usable now: the artificial-star tables themselves, located and
parsed; a measured statement that borrowing a similar PHAT field's curve costs about 0.3 mag in M33 and 0.9 mag between
adjacent M31 fields; and, for GHOSTS-like halo fields, exposure scaling good to 0.11 mag in the median with a tail
beyond a magnitude in discs.

## Extending to JWST/NIRCam and to Roman

- **JWST.** The ERS programme 1334 (Weisz et al. 2024) ran at least 400,000 artificial stars per target and camera in
  M92, Draco II and WLM (2.87 million for M92 NIRCam) with DOLPHOT's NIRCam module. The photometry is on MAST
  (`hlsps/jwststars`); the artificial stars are not. With them, one could fit per-star models in F090W and F150W for a
  globular cluster, an ultra-faint dwarf and a star-forming dwarf, and WLM would also give Test A a real target: HST
  ACS catalogues of WLM graded against NIRCam, with artificial stars on both sides. The request to make is for those
  tables to be deposited. Three targets is still three.
- **Roman.** No data. What exists is simulation and formalism (Lancaster et al. 2022, arXiv:2207.02208, crowding
  limits for resolved stars; abstract fetched). Roman's pixels are 0.11 arcsec, like WFC3/IR's 0.13: PHAT and
  PHATTER's F110W and F160W artificial stars (298,359 and 187,116 stars, already downloaded) are the closest public
  analogue of Roman's crowding regime, and B5 says a formula does not carry from ACS to that camera by PSF scaling, so
  the infrared stars would have to be the training set, not an extrapolation target. A real test needs artificial
  stars injected into simulated Roman images of a PHAT field, which is image-level work this hunt did not do.
- For either, the lesson of B2 against B1 is that an interpolating model inside one reduction and density range can
  reach 0.2 mag, and that nothing here extrapolates.

## Files

`PREREGISTRATION.md`, `COST.md` ($0 spent); `scripts/00_probe.py` to `08_posthoc.py`; `work/` (every number above;
under 1 MB); `src/oddsky/analysis/completeness.py`, `tests/test_completeness.py`, `scripts/completeness_card.py`.

Data are not committed. To rebuild (about 9 GB passes through the disk, 0.7 GB stays in `~/oddsky-runs/h0027`):

```bash
uv run python hunts/H-0027/scripts/01_fetch.py ast && uv run python hunts/H-0027/scripts/01_fetch.py boxes
uv run python hunts/H-0027/scripts/01_fetch.py ghosts
uv run python -I hunts/H-0027/scripts/02_ghosts_inventory.py
uv run python -I hunts/H-0027/scripts/03_features.py
uv run python -I hunts/H-0027/scripts/04_test_b.py        # 20 minutes
uv run python -I hunts/H-0027/scripts/05_test_a.py        # needs hunts/H-0020's ANGST files, two GHOSTS sky images and the ANGST paper's HTML (see its docstring)
uv run python -I hunts/H-0027/scripts/06_ghosts.py        # 15 minutes
uv run python -I hunts/H-0027/scripts/07_diagnose.py && uv run python -I hunts/H-0027/scripts/08_posthoc.py
```

Agenda item A-032 ("compare twice-seen with a real artificial-star test") is answered by this page and has not been
edited.
