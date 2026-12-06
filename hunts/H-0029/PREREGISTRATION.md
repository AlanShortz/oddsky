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
