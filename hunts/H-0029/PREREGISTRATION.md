# H-0029 prediction document: Gaia DR4 checks every period in the Variable Star Index

Written 2026-12-06 by claude-opus-5.5 for Alan Shortz, who is responsible for it. It is committed before the audit pass
(section 6) judges any star outside the pilot region. Anything decided later is a dated amendment at the end, saying
what was known when it was made. Nothing above the amendments is edited after the commit.

**The question.** AAVSO's International Variable Star Index (VSX) is the catalogue that amateur and professional
observers use to know what a variable star does. It lists 4.8 million stars with a period. Most of those periods were
measured by one survey, from the ground, over a few seasons, and were never checked against another instrument.
Gaia DR4 (2 December 2026) published 66 months of photometry from space for every star it saw, with sampling that
shares none of the ground surveys' daily, lunar or seasonal rhythms. **For every VSX period: does Gaia DR4 see it,
fail to see it where it should, or see a different one?** The product is a verdict per entry, a corrections table,
and the error rate of each source survey, with the error rate of the method itself measured three independent ways.

## 1. What had been looked at when this was written

- **VSX** as distributed by VizieR (`B/vsx/vsx`, "Version 2026-10-18", read 2026-12-06 from the CfA mirror because
  CDS and AAVSO's own site were not answering scripts): 4,834,346 entries with a period, of which 663 have a limit
  flag (`>` or `<`) and are excluded. Counts by name prefix and type were read (section 2). No period was compared
  with anything.
- **Gaia DR4 bulk tables**: the manifests of `GaiaSource` (2,813 files, 0.58 TB) and `EpochPhotometry` (33,470 files,
  7.07 TB), which use the same 1,788 sky regions; the schema of one `GaiaSource` file.
- **The pilot.** Region `2220` (one of H-0028's control regions), its `GaiaSource` file and the first 2 of its
  `EpochPhotometry` files: 400 matched VSX entries, of which 248 had light curves. The code was debugged on it and on
  synthetic light curves (`tests/test_vsx_audit.py`). Four rules were changed after the pilot, each because of a
  failure seen there; they are written below as they now stand, and the changes are listed in section 9.
- Earlier Oddsky work on periods: the DX And period correction and the two uncatalogued eclipsing binaries
  (OS-0011, OS-0012), each found by hand; the `periodogram` tool's spectral-window alias flags.

## 2. Entries and families

An **entry** is a VSX row with `Period` > 0 and no limit flag. Its **family** is the survey its name comes from
(`hunts/H-0029/scripts/02_match.py`, `FAMILIES`): `gaia_dr3`, `ogle`, `ztf`, `asassn`, `catalina`, `asas`, `kepler`,
`k2`, `atlas`, `ps1`, `wise`, `nsvs`, `tess`, `linear`, `macho`, `corot`, `hat`, `eros`, or `other` (GCVS names,
HD numbers and the rest of the literature). The family is the survey that named the star; the period may come from
elsewhere, so per-family rates describe "stars first catalogued by", not "periods measured by".

**Gaia DR3 entries are not an independent test.** DR3's 34 months are the first half of DR4's 66. For the 2.72 million
`gaia_dr3` entries the audit measures whether DR4 keeps DR3's period, and they are reported apart from everything else.

Its **type class** is from VSX's first listed type (`type_class` in `02_match.py`): **coherent** (eclipsing, ellipsoidal,
reflection and heartbeat binaries, radial pulsators: RR Lyrae, Cepheids, delta Scuti, SX Phe, beta Cep, ZZ Ceti,
roAp, and the oblique rotators ACV), **semi** (Miras, RV Tau), or **incoherent** (spotted rotators ROT, BY, RS;
semi-regulars and irregulars; VAR, MISC, and everything else). A coherent star's period is a clock and must hold over
66 months. An incoherent star's need not: spots evolve. **Only coherent entries are counted in the headline
error rates; only coherent entries are ever reported as contradicted to anyone.** The others are judged and published
as a table, with that caveat.

## 3. Matching

DR4 positions are carried back to J2000 with their proper motions (`infra/gcp/vsx_extract_job.py`). The candidates
for an entry are the DR4 sources within 2.0 arcsec. If VSX gives a magnitude in an optical band, the candidate with the
smallest |G − m_mid| + 0.5 × separation (arcsec) is the match, where m_mid is the middle of the VSX range, and the
entry is **unmatched** if that |G − m_mid| > 3 mag. Otherwise the nearest candidate is the match. **Neighbours** are the
other DR4 sources within 5 arcsec of the VSX position and less than 4 mag fainter than the match.

## 4. The statistic (`src/oddsky/sky/vsx_audit.py`)

**Light curve.** Gaia DR4 G-band transits with finite `g_flux` > 0 and finite `g_flux_error` > 0, and a relative error
at most ten times the star's median. Magnitudes; the error is Gaia's, plus 0.003 mag in quadrature. No flag is used.
A **visit** is a run of transits with no gap over 1.0 day. At least 20 transits, or the entry is UNTESTABLE.

**Fit.** At frequency f, a weighted fit of a constant and K = 3 harmonics; R²(f) is the fraction of the weighted
variance it explains, and p₁(R², N) the F-test p-value with 2K and N − 2K − 1 degrees of freedom.

**The catalogued period** P, quoted to precision δ (one unit in the last non-zero decimal VSX prints), is tested in
three **windows**: periods (P ± δ)·k for k = ½, 1, 2 (the factor-of-two ambiguity of eclipsing binaries is not an
error), each widened by ±0.5/T in frequency, on a grid of 0.1/T, where T is the star's baseline. p_cat is p₁ at the
best R² in the windows, times the number of independent frequencies they span (at least 1 each). An entry whose
window at k = 1 is wider than 50/T is UNTESTABLE (the period is too imprecise to be tested). So is a period outside
0.02 d to T/2.

**The star's own period.** Lomb-Scargle from 2/T to f_max = max(20, 2.5/P) cycles per day (at most 50), on a grid of
1/(5T); its 12 highest separated peaks, their halves and doubles, each refined with the harmonic fit within ±1/T on a
grid of 0.05/T. The best of these (or of the catalogue's windows, if higher) is f_best, with R²_best. Because a
3-harmonic fit at f/2 contains the fit at f, f_best is replaced by 2f_best or 3f_best when that explains at least 97% as
much. p_best is p₁ with **N = the number of visits** (transits in one visit share calibration errors), times the
number of independent frequencies searched, times 3. The amplitude is the peak-to-peak of the fit at f_best.

**Family membership.** f_best is **in the family** if it lies in one of the three windows widened by 1/T. It is a
**window alias** if, out of the family, the spectral window of the star's own times at |f_best − f_cat·k| is ≥ 0.25 for
some k; it is **instrumental** if the spectral window at f_best itself is ≥ 0.25 (a frequency of Gaia's sampling: the
6-hour spin, the 106.5-minute gap between the fields of view).

**Secondary test.** When f_best is not in the family, the catalogued period is tested again on the residuals of the
fit at f_best: p_cat_resid.

## 5. Verdicts

| verdict | rule |
|---|---|
| **CONFIRMED** | p_cat < 10⁻³, and f_best in the family or R²_cat ≥ 0.7 R²_best |
| **CONFIRMED_SECONDARY** | not the above; f_best out of the family; p_cat_resid < 10⁻³ |
| **CONTRADICTED** | f_best out of the family, not a window alias and not instrumental; p_cat_resid > 0.1; p_best < 10⁻⁶ and R²_best ≥ 0.25 (the star has a strong period of its own and nothing at the catalogued one) |
| **MISIDENTIFIED** | would be CONTRADICTED or NOT_SEEN, but a neighbour within 5 arcsec shows the catalogued period (p_cat < 10⁻³ on the neighbour's light curve): VSX's position points at the wrong star |
| **ALIAS** / **INSTRUMENTAL** | would be CONTRADICTED, but f_best is a window alias of the catalogued period / a frequency of Gaia's sampling. Not counted as errors |
| **NOT_SEEN** | p_cat > 0.1, no strong period, and half the VSX amplitude (optical band) is ≥ 0.1 mag and would give p < 10⁻⁶ with N = visits if it were a sinusoid over the noise (the larger of Gaia's median error and the light curve's robust scatter) |
| **UNTESTABLE** | too few transits, period out of range or too imprecise, or no period and no amplitude that requires one |
| **INCONCLUSIVE** | everything between the thresholds |

For a CONTRADICTED entry, **daily_alias** = j when the catalogued frequency equals DR4's plus j cycles per (solar or
sidereal) day, |j| ≤ 3, within 2/T: the ground-based alias Gaia cannot have.

A CONTRADICTED entry's **proposed period** is 1/f_best. A CONFIRMED entry's **DR4 period** is the best frequency in the
windows, with the sinusoid-fit frequency error of Montgomery & O'Donoghue (1999) from the fit's residual scatter.

The thresholds are asymmetric on purpose: it is easier to be confirmed than to be contradicted. A wrong contradiction
is a false claim about someone else's work; a missed one is only a missed correction.

## 6. What measures the method's own error rate (three ways, fixed now)

1. **Planted wrong periods.** One entry in 50, chosen by sha256("H-0029 plant|OID"), is judged a second time with its
   period multiplied by a factor drawn log-uniformly from [0.6, 0.87] ∪ [1.15, 1.67] (by sha256 of the OID: never
   within 15% of the true period, never near ½ or 2), with the same relative precision. The fraction of these that
   come out CONFIRMED is the **false-confirmation rate on real variables**; the fraction CONTRADICTED is the
   **sensitivity**. Plants are written to `trials/`, never mixed with real verdicts.
2. **Noise.** One source in 10,000 with G < 19 that DR4 flags `NON_VARIABLE` and that has no VSX entry within 5 arcsec
   (by a fixed hash of `source_id`), judged against two periods drawn from the region's VSX periods. The fraction
   CONFIRMED is the **false-confirmation rate on noise**; CONTRADICTED there is the **false-contradiction rate on noise**.
3. **A second survey decides.** A random sample of 200 coherent, non-Gaia CONTRADICTED entries (by sha256 of OID, in
   ZTF's sky, dec > −28°) is checked in ZTF's public light curves (IRSA): the harmonic fit at the catalogued period and
   at DR4's, in g and r separately. ZTF **sides with DR4** if R² at DR4's period exceeds R² at the catalogued one by
   0.1 in the band with more points, **with VSX** if the reverse, and is undecided otherwise. The fraction that sides
   with DR4, among decided entries, is the **precision of a contradiction**. ZTF-family entries are excluded from
   this sample (ZTF cannot referee its own period).

Also reported: verdicts of the **gold families** `kepler` (four years of continuous space photometry) and `ogle` (a
decade of I-band photometry): their contradiction rate is an upper limit on the method's.

**Failure conditions, fixed now.** The method is **not fit to publish contradictions** if any of these holds:
(a) false-confirmation rate on planted wrong periods above 2%; (b) false-contradiction rate on noise above 0.5%;
(c) ZTF sides with DR4 in fewer than 80% of decided sample entries; (d) the coherent `kepler` family's contradiction
rate exceeds 2%. If (c) or (d) fails, the contradictions are published only as "DR4 disagrees", with the measured
precision, and no correction is proposed.

## 7. Outputs

`work/` (generated by `scripts/`): the verdict counts by family, type class and magnitude; the corrections table
(coherent CONTRADICTED and MISIDENTIFIED entries with the proposed period or source); the refined-period table
(coherent CONFIRMED entries whose DR4 period is at least 10 times more precise than VSX's); the three method checks;
the daily-alias census. Per-star results for every entry are kept in the bucket and served by the hosted observatory.

Nothing is submitted to VSX, and no author is written to, without Alan Shortz's approval of the exact text. VSX
corrections go through its moderators in batches they agree to; this hunt produces the evidence, not the submission.

## 8. Cost

Pass 1 (extract) streams 7.65 TB from ESA's CDN on Cloud Batch, 40 regions at a time (H-0028 measured 32 with no
HTTP 429): about 120 task-hours, $4 to $8. Pass 2 (audit) is about 0.4 core-seconds per judged series, 5.5 million
series: about 600 core-hours, $8 to $12 on spot VMs. Cap: $60 for the hunt. Stop if ESA answers HTTP 429 to more than
1% of requests.

## 9. Rules changed after the pilot (before this document was committed)

1. The star's own period is judged with one degree of freedom per visit, not per transit: in the pilot, Gaia DR3
   rotation entries of G = 15 to 18 had "best periods" of 0.06 to 0.1 d with R² ≈ 0.3, which per-transit p-values called
   significant.
2. INSTRUMENTAL was added (spectral window at f_best ≥ 0.25): those periods sat near Gaia's sampling frequencies.
3. NOT_SEEN requires half the VSX amplitude to be ≥ 0.1 mag and uses the larger of the error and the robust scatter:
   23 Gaia DR3 rotation and VAR entries of 0.01 to 0.05 mag were NOT_SEEN on Gaia's stated errors alone.
4. When f_best is out of the family, "seen" and "absent" are judged on the residuals of the fit at f_best: a strong
   signal at the true period leaks R² ≈ 0.2 into any wrong one (found with a synthetic star).

The daily-alias label was added after the pilot's first contradiction (LINEAR 7526955, catalogued 0.070076 d, DR4
0.061452 d: 2.00 cycles per day apart). It labels; it does not change any verdict.

## Amendments

**A1 (2026-12-06, before the audit pass; no star outside the pilot judged).** The Lomb-Scargle step uses `nifty-ls`
(Garrison et al. 2024) instead of astropy's fast method when it is installed: the same periodogram on the same grid,
about 20 times faster. On the 59 pilot stars with at least 20 transits the two agree to 5 × 10⁻⁹ in power, with the same
12 peaks for every star. No rule changes.

**A2 (2026-12-06, before the audit pass; no star outside the pilot judged).** A separate agent, given this document and
the code and asked to break them, reported 6 mismatches and 9 statistical concerns, each tested on synthetic stars
sampled at real Gaia DR4 times from the pilot region. Every one was fixed as follows and re-tested with the same
scripts; the rules above are amended accordingly. Where this amendment and sections 2 to 6 disagree, this amendment holds.

1. **Degrees of freedom everywhere.** The catalogued period was tested with one degree of freedom per transit: on real
   pilot stars, random periods of 20 to 900 d came out CONFIRMED 19 to 36% of the time. Now every F-test counts groups,
   not transits: for the star's own period, visits (gaps over 1 d); for the catalogued period (p_cat, p_cat_resid, the
   expected-amplitude test, the neighbour test), groups separated by more than max(1 d, P/10), because transits closer
   than a tenth of the period sample one phase and share Gaia's slow calibration errors. Re-test: 0 confirmations on
   noise with visit-correlated errors; on the pilot's quiet stars, the only confirmations of random periods were on
   catalogued BY, RS and VAR stars with real long-timescale variation.
2. **A disagreement must be one the catalogued signal could show.** CONTRADICTED now also requires, for types whose
   eclipses can fall between visits (E, EA, ED, ESD and their EA/.. subtypes: "narrow"), that DR4's own signal is at
   least as large as half the VSX amplitude; for every other type, that half the VSX amplitude, as a sinusoid over the
   scatter left after DR4's best fit is removed, would give p < 10⁻⁶. An entry without a usable amplitude can be at
   most INCONCLUSIVE. Narrow types are never NOT_SEEN (a correct EA period came out NOT_SEEN in half of the synthetic
   tests).
3. **IMPRECISE.** A catalogued frequency 1.5/T to 5/T from the true one was CONTRADICTED in about half of the tests: a
   period right to 5 × 10⁻⁴ is not a wrong period. A would-be contradiction whose DR4 frequency is within 10/T of the
   catalogued family is now **IMPRECISE** (DR4's period is the refinement); it is not counted as an error.
4. **Whole multiples.** A 3-harmonic fit at a catalogued period that is 1.5, 3, 4 or 6 times the true one contains the
   true frequency, so such periods were CONFIRMED (30 of 30). Now, when DR4's best frequency is a whole multiple m ≥ 3
   (up to 12) of a family frequency (P/2, P or 2P), within 2/T, the entry cannot be CONFIRMED or CONFIRMED_SECONDARY,
   and the multiple itself is the disagreement (the residual test would only re-find DR4's own harmonics); `multiple`
   records P_cat/P_DR4. The prefer-shorter-period step is applied after the catalogue's windows are merged in, as
   section 4 says, and repeated (it reaches 4f and 6f).
5. **MISIDENTIFIED** requires the neighbour's own verdict, by the same rules, to be CONFIRMED (the catalogued period is
   the neighbour's strongest), with its p_cat times the number of neighbours tested below 10⁻³.
6. **Types.** A type is coherent only if every part of it is (E+ROT, EA/RS, EA+BY and the like are not: spots can
   dominate what Gaia sees). EP (planetary transits) is not coherent.
7. **Bugs.** A period printed as its own precision ("1.000000000000") crashed a shard; such entries (δ ≥ P/2) are now
   UNTESTABLE. Catalogue windows below the search's 2/T are dropped. The DR4 period of a confirmed entry is now in the
   catalogue's convention (divided by the multiple k of the window it was found in; it had been reported as P/2 or 2P
   for 48 of 125 pilot confirmations). The daily-alias sign now follows section 5 (catalogued = DR4 + j), and its
   tolerance is max(2/T, 0.01 cycles per day), because a catalogued period carries its own small error (LINEAR 7526955
   differs from DR4 by 2.0026 cycles per day). Planted periods keep the catalogue's relative precision (rounded, not
   ceiled).
8. **Method checks.** Planted wrong periods are now of three kinds, all by sha256 of the OID: random factors (1 in 50,
   as in section 6), a frequency moved by ±1 cycle per day (1 in 100), and the period multiplied by 1.5 or 3 (1 in 100).
   Their rates are computed over plants on stars whose true period came out CONFIRMED (a plant on a star where DR4
   cannot see the true period says nothing). Gold families add `k2`, `corot` and `tess` to `kepler` and `ogle`. The
   ZTF referee takes the ZTF object with most points in the cone (two stars in the cone are two objects) and reports
   the share siding with DR4 both among decided entries and among all entries with enough ZTF data.

Known limits kept as findings, not fixed: the noise check (b) is weak, because a star DR4 calls non-variable has no strong
period and cannot be contradicted; a factor of 2 between catalogued and true period is never judged (the
eclipsing-binary convention), so a pulsator listed at twice its period counts as confirmed; the ZTF sample excludes the
south (dec < −28°, the bulge), where blends are most common; a period whose provenance is ZTF but whose name is not can
be refereed by ZTF.

**A3 (2026-12-06 22:40 UTC, after the audit pass had judged about 30 of 2,467 shards; one shard was read).** The
shard read was region `700330`, a crowded Galactic-bulge field (OGLE and Gaia DR3 entries). There, 14 coherent entries
came out NOT_SEEN although DR4's light curve had structured variation (R² 0.5 to 0.8 at periods such as 0.07 or 5 d),
and 4 came out MISIDENTIFIED with the matched star's own "period" near 12 or 16 cycles per day. Gaia's photometry of a
faint star with a neighbour depends on the scan angle, which makes structured, spurious variability. Two changes,
applied when the results are generated, with no change to any statistic:

1. **NOT_SEEN** also requires R²_best < 0.25 (the light curve shows no structured variation at all); otherwise the
   entry is INCONCLUSIVE. The prediction document's verdict is kept in the published table as `verdict_prereg`.
2. **The headline is uncrowded**: coherent, non-Gaia-DR3 entries with no other DR4 source within 5 arcsec less than
   4 mag fainter than the match. Crowded entries are judged by the same rules and reported beside it, never mixed in.
   Every published verdict carries the `crowded` flag.

Both are stricter than the rules they amend: neither can add a contradiction.
