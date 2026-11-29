> **What this file is.** A reading digest written on 2026-11-28 by one Claude agent, as input to `docs/mandate/`. It quotes
> the repository (or, for the two research digests, web pages fetched that day) and was **not recomputed or refereed**.
> Numbers here are pointers to where to look, not receipts. Where it disagrees with a hunt write-up, the write-up and its
> data decide. Kept so that the next investigator does not have to reread 800 kB of hunts to know what is in them.

# Oddsky code baseline (digest)

Repo: `.`, branch `AlanShortz/pasted-text-go`, HEAD `b382106`, package `oddsky` 0.3.1 (`src/oddsky/__init__.py:6`, `pyproject.toml:3`). Read on 2026-11-28, four days before Gaia DR4 (2026-12-02).

Method: static reading only. No tests, no builds, no network. Counts in sections 2, 8 and 9 were computed from the committed `case.yaml`, `ledger.jsonl` and trial files with the repo's `.venv` Python. Anything I could not check from the repo is marked "not verifiable here".

Paths are relative to the repo root. `file:N` is a line number.

---

## 0. Headline findings

1. **`oddsky replay` does not re-query archives and almost never fails.** It re-runs 13 analysis tools against the committed parquet files. A digest mismatch on an entry recorded with an older package version is classed as "drift" and passes unless `--strict` (`src/oddsky/replay.py:39`, `src/oddsky/cli.py:196`). CI runs it without `--strict` (`.github/workflows/ci.yml:13`). 529 of 832 ledger entries predate 0.3.1, so they cannot fail CI; the next version bump makes that true of all of them.
2. **40% of claims cite no tool call.** 106 of 266 claims are tagged `observed` or `computed` with an empty `calls` list. `add_claim` only warns (`src/oddsky/tools.py:504`). From OS-0018 on, nearly every claim was written by a script with `calls=[]` (e.g. `scripts/dr4_cases_record.py:80`). The work happened in hunt scripts outside the ledger.
3. **Three graders with three different "is it gradable yet" rules** share one `evaluate` (`src/oddsky/tools.py:678`): local `check_prediction` (`tools.py:602`), the trial scorer (`src/oddsky/trials/score.py:84-92`) and the hosted grader (`src/oddsky/hosted/sky.py:69-109`). Consequences are in sections 5, 6 and 9.
4. **The hosted grader and the readiness check ask Gaia DR4 for DR3 source ids unmapped.** The DR3→DR4 id map exists only in the `dr4day` pipeline (`src/oddsky/dr4day/catalogue.py:63-86`). The only guard on the grading path is an advisory 0.3 mag identity check in a separate script (`src/oddsky/dr4day/readiness.py:108`).
5. **There is no institution-wide statistical layer.** Injection-recovery, look-elsewhere accounting, selection functions, preregistration and failure memory all exist, but per hunt, as scripts and prose (442 Python files, about 38,000 lines under `hunts/`). Nothing in `src/oddsky` is shared for them. Details in section 7.
6. **Trial 001 leaks its own future.** Packets T06 and H02 are the same star (SS Cyg) with the same day-zero; T06 holds the 240 days H02 hides (`trials/strange-stars-001/spec.yaml:17,21`).
7. **No case is `validated` or `artifact`, and no prediction is resolved.** 37 cases, 28 predictions, 0 resolutions. 17 predictions are on `GAIA:G`.

---

## 1. Architecture map

`src/oddsky` is 14,617 lines. Tests are 5,057 lines in 28 pytest files (287 test functions by `def test_` count). `scripts/` has 88 files and 5,990 lines of one-off hunt and case-recording scripts.

### 1.1 Core (the case/ledger/tool loop)

| module | LOC | what it does | depends on | tests that touch it |
|---|---|---|---|---|
| `tools.py` | 713 | `Toolbox`: the 26 tools behind MCP and `oddsky call`; `evaluate()` the shared grader; open/blind modes | `analysis.{color,excursions,lensing,periodogram,stats}`, `case`, `skeptic`, `paths`; lazily `fetch`, `librarian`, `data.simbad` | `test_case_and_tools`, `test_analysis`, `test_lensing`, `test_tools_status`, `test_trials`, `test_gaia_epoch_release`, `test_librarian` |
| `case/model.py` | 132 | pydantic schema: Case, Claim, Hypothesis, Check, Prediction, Resolution, Target; `CLASSES` taxonomy | pydantic | indirectly by most |
| `case/store.py` | 162 | `CaseStore`: case.yaml, parquet series, context.json, provenance.yaml, ledger.jsonl; `digest`, `digest10` | pandas, yaml | `test_case_and_tools` |
| `replay.py` | 53 | re-run replayable ledger entries, compare digests, `--seal` | `tools`, `case.store` | `test_case_and_tools:55` (one test) |
| `mcp_server.py` | 51 | stdio MCP server wrapping `Toolbox` | `mcp`, `tools` | none in pytest (`tests/mcp_smoke.py` is a manual script) |
| `cli.py` | 307 | typer CLI: open, fetch, skeptic, librarian, tools, call, mcp, replay, check, twice-seen, paper-check, export-web, trial build/score/verify | everything | only the `librarian` command (`test_librarian`) |
| `fetch.py` | 179 | `open_case` (SIMBAD then VSX), `fetch` (pull every survey, write parquet/context/provenance) | all `data.*`, `librarian` | `test_case_and_tools:112`, `test_allwise_check`, `test_librarian`, `test_gaia_epoch_release` (network mocked) |
| `export.py` | 161 | cases → `web/data/*.json` for the static viewer | `case.store`, `trials.sky` | `test_case_and_tools` (3 tests) |
| `paths.py` | 55 | repo root, cache dir, per-observer `workspace()` context vars | — | `test_hosted` |
| `paper.py` | 175 | `paper-check`: recompute every numeral in a document from a claims file; bind a referee review to the text's sha256 | pandas | `test_paper_check` (7 tests) |
| `skeptic/report.py` | 456 | deterministic artifact battery, 11 checks | `analysis.{excursions,periodogram,color}`, `data.allwise`, `librarian` | `test_case_and_tools:47`, `test_allwise_check`, `test_librarian` |
| `librarian.py` | 712 | prior-art lookup: SIMBAD, NED, ADS, 5 catalogues, local "shelves" (4 CSVs in `src/oddsky/shelves/`) | httpx, `data.http` | `test_librarian` (36 tests, the largest suite) |

### 1.2 `data/` (1,407 LOC): archive clients

Each returns a tidy DataFrame (`t_mjd, mag, err, band, survey, flag`; `data/series.py:12`) plus a `Provenance` record (`data/provenance.py:15`).

| module | LOC | archive / endpoint | tests |
|---|---|---|---|
| `gaia.py` | 155 | ESA TAP `gaiadr3.gaia_source` cone, variability, neighbours | none (network) |
| `gaia_epoch.py` | 150 | ESA DataLink epoch photometry, DR4 then DR3 fallback | `test_gaia_epoch_release`, `test_dr4day` |
| `neowise.py` | 140 | IRSA Gator `neowiser_p1bs_psd`; cuts; visit medians | none |
| `allwise.py` | 178 | IRSA TAP AllWISE row + Reject Table; H-0016 `diagnose` | `test_allwise_check` (14) |
| `atlas.py` | 246 | ATLAS forced photometry (needs token) | `test_atlas` (6) |
| `aavso.py` | 75 | AAVSO VSX + light curves | none |
| `ztf.py` | 39 | IRSA ZTF light curves | none |
| `asassn.py` | 46 | ASAS-SN Sky Patrol via `pyasassn` | none |
| `tess.py` | 114 | `lightkurve` SPOC/QLP, CROWDSAP, momentum-dump times | none |
| `simbad.py` | 64 | name resolution, bibliography | none |
| `hsc.py` | 117 | Hubble Source Catalog v3 (H-0019) | `test_twopoint` |
| `http.py` | 30 | one retrying `httpx` wrapper | none |
| `series.py`, `provenance.py` | 52 | series shape, provenance record | indirectly |

### 1.3 `analysis/` (2,130 LOC)

| module | LOC | content | used by tools? | tests |
|---|---|---|---|---|
| `stats.py` | 104 | robust std, nightly bins, describe, single changepoint, window stat | yes | `test_analysis` |
| `periodogram.py` | 77 | Lomb-Scargle + spectral window + alias flags | yes | `test_analysis` |
| `excursions.py` | 96 | dips/brightenings vs running baseline | yes | `test_analysis` |
| `color.py` | 128 | cross-band slope, W1−W2, two-band IR excess temperature | yes | `test_analysis` |
| `lensing.py` | 183 | point-lens fit, annual parallax, chi² profile ranges | yes (`lens_fit`) | `test_lensing` (4), `test_astrolens` |
| `astrolens.py` | 689 | joint photometric + Gaia along-scan astrometric lens fit, mass profile, Asimov detection probability, simulator | no (dr4day only) | `test_astrolens` (20) |
| `lenspop.py` | 221 | Galactic lens-population prior sampler | no | `test_astrolens` |
| `fades.py` | 301 | R CrB decline features and classifier | no (H-0004 scripts) | `test_fades` (7) |
| `twopoint.py` | 101 | two-visit population variability, RGB-tip edge, simulator | no (H-0019) | `test_twopoint` (7) |
| `twiceseen.py` | 229 | catalogue-vs-deeper-catalogue completeness | CLI `twice-seen` only | `test_twiceseen` (9) |

### 1.4 Other packages

| package | LOC | what | tests |
|---|---|---|---|
| `trials/` (`build`, `score`, `seal`, `sky`) | 405 | blind/hindsight packets, sha256 seal, scoring, Trials-page payload | `test_trials` (3). `trials/sky.py` untested |
| `sky/neowise_pixel.py` | 276 | one HEALPix pixel of NEOWISE Parquet on AWS → per-star features (the GCP Batch task) | `test_sky` (2) |
| `dr4day/` (9 modules) | 2,329 | Gaia DR4 release-day pipeline (section 6) | `test_dr4day` (17), `test_dr4day_astrometry` (10), `test_dr4_search_grade` (23, grades `hunts/H-0014/predictions`), `test_h0015_grade` (5) |
| `hosted/` (7 modules) | 1,469 | Cloud Run service: MCP over HTTP, observers, passkeys, OAuth, notebooks, Sky Ledger, grader (section 5) | `test_hosted` (4), `test_identity` (3), `test_oauth` (2). `notebooks.py` and `sky.grade_due` have no test |
| `imaging/` (13 modules) | 3,429 | unWISE difference imaging of nearby galaxies (H-0012), recurrence templates (H-0013), Spitzer light curves | `test_imaging` (26), `test_h0012_v2` (20), `test_recurrence` (13), `test_h0012_merge_triage` (11, tests a hunt script) |

### 1.5 Outside the package

- `site/build.py` (739 LOC, stdlib only): builds `dist/` for Vercel from `web/` and `web/data/`: per-case pages and Markdown dossiers, `/llms.txt`, `data/docket.json`, `docket.ics`, the Tonight page. Tested by `test_tonight` (10) and `test_web_routes` (3).
- `site/hunts.json`: hand-written summaries of 14 hunts plus a `wrong` list of published mistakes (section 7f).
- `site/tonight.json`: per-case observing asks (words; `ephemeris` numbers are checked against a cited claim).
- `site/genesis.py`: imports git-sealed predictions into the Sky Ledger.
- `web/`: static viewer (16 ES modules, no build step). `web/data/` holds exported JSON for all 37 cases, `index.json`, `trials.json`.
- `infra/hosted/`: Dockerfile, `deploy.sh` (Cloud Build → Cloud Run `oddsky-api`, project `oddsky-sky-br3c3`), `set-oauth.sh`.
- `infra/gcp/`: Cloud Batch job specs for the NEOWISE sky passes and the (not yet run, permission-gated) H-0012 imaging job.
- `.github/workflows/ci.yml`: ruff, pytest, replay every case, verify Trial 001's seal. `release.yml`: PyPI trusted publishing on a `v*` tag.
- `hunts/H-0001 … H-0020`: 442 Python files, about 38,000 lines, plus READMEs (5,132 lines), reviews and sealed forecasts. This is where most statistics live.

---

## 2. Data model

All in `src/oddsky/case/model.py`.

### 2.1 Objects

**Case** (`model.py:115-132`): `id`, `title`, `hook`, `status: Ladder`, `target: Target|None`, `summary`, `claims[]`, `hypotheses[]`, `predictions[]`, `literature[]` (bibcode, note), `resolution: dict|None`, `hunt: str|None`, `featured: bool`, `created_at`. `next_id` is `prefix + (len(items)+1)` (`model.py:131`).

**Ladder** (`model.py:15`): `observation | anomaly | reproduced | interpreted | validated | artifact | closed`. The meanings are prose in `docs/EPISTEMICS.md` ("The discovery ladder"). **No code enforces a transition.** There is no tool to change status; scripts assign `case.status` and save (e.g. `scripts/dr4_cases_record.py:90`).

**Claim** (`model.py:40-47`): `id` (C1…), `text`, `tag`, `calls[]` (ledger ids), `retracted: str|None` (reason), `author`, `at`.
Tags (`model.py:14`): `observed | computed | inferred | speculated`.

**Hypothesis** (`model.py:50-60`): `id` (H1…), `klass` (one of 12 `CLASSES`, `model.py:19-32`), `statement`, `supports[]`, `conflicts[]` (claim ids), `would_falsify`, `status` (`live | favored | disfavored | rejected`), `confidence: float|None`, `author`, `at`. The reason given to `update_hypothesis` is stored only in the ledger args, not in the case (`tools.py:543-558`).

**Prediction** (`model.py:89-98`): `id` (P1…), `hypothesis`, `statement`, `check: Check|None`, `probability` (0–1), `resolve_by`, `author`, `registered_at`, `resolution: Resolution|None`.

**Check** (`model.py:63-78`): `series` ("AAVSO:V"), `start`, `end` (MJD), `statistic` (`median | faintest | brightest | amplitude`), `baseline: (start, end)|None`, `op` (`>` or `<`, strict), `value`.

**Resolution** (`model.py:81-86`): `outcome` (`true | false | unresolvable`), `observed`, `n_points`, `resolved_at`, `note`.

**Target** (`model.py:101-107`): `name`, `ra`, `dec`, `aliases[]`, `gaia_source_id`, `otype`.

### 2.2 The grader, `evaluate` (`tools.py:678-702`)

- Fewer than 3 points in the window → `unresolvable`.
- `median` is the median of raw points. `faintest`, `brightest`, `amplitude` use nightly medians (`tools.py:690-692`).
- With a baseline (needs ≥ 3 points), value minus baseline median, except for `amplitude`.
- Grading frames keep Gaia points flagged `rejected_by_variability` (`tools.py:52-58`).

### 2.3 Case directory (`case/store.py:1-10`)

`case.yaml`, `data/<survey>.parquet`, `data/provenance.yaml`, `data/context.json`, `ledger.jsonl`, `skeptic.json`, `investigations/*.md`, `reviews/*.md`, `figures/index.yaml`.

### 2.4 Ledger entry (`case/store.py:104-113`)

One JSON object per line:

```
{"id": "K96", "tool": "ir_excess", "args": {...without "case"...},
 "digest": "<sha256[:16] of the JSON result, full float precision>",
 "digest10": "<sha256[:16] with floats rounded to 10 significant figures>",
 "author": "...", "at": "<UTC ISO>", "oddsky": "0.3.1", "platform": "darwin-arm64"}
```

- `id` is `K{number of existing lines + 1}` (`store.py:108`).
- **The result itself is not stored**, only its digest.
- Entries before 0.2.0 lack `oddsky` and `platform`; `--seal` adds `digest10` and `digest10_added` to old entries.
- `add_claim` logs `{"id": "C18", "tag": "computed"}`. The claim text is not in the ledger and not hashed.
- Not logged at all: `list_cases`, `list_classes`, `open_case`, a `pending` or dry-run `check_prediction`, `prior_art` without a case, and an `eclipse_period` early error (`tools.py:254`).
- No hash chain. `replay --seal` rewrites the whole file (`replay.py:49-52`). Integrity rests on git.

Measured across the 37 cases: 832 entries; 371 are replayable; 532 carry `digest10`; versions 0.3.1: 303, 0.2.0: 265, 0.3.0: 169, none: 95. Authors: claude-opus-5.5 457, claude-referee 222, unknown-agent 75, claude-fable-5.1 63, claude-audit 12.

### 2.5 Replay: what it does and does not guarantee

`replay.py:15-53`.

Does:
- Re-runs entries whose tool is in `REPLAYABLE` (13 tools: `describe_series, compare_windows, observer_agreement, eclipse_period, fold, lens_fit, periodogram, find_excursions, cross_band, wise_color, ir_excess, neighbors, get_lightcurve`; `replay.py:11-12`) against the case's local parquet and context.
- Compares `digest10` when present, else the exact digest.

Does not:
- **Re-query any archive.** It reads `data/*.parquet` as committed.
- Replay `skeptic_report`, `case_overview`, `literature`, `prior_art`, `check_prediction`, or any recording call.
- Check that a claim's text matches the numbers in the calls it cites.
- Bind an entry to a version of the data. Provenance stores the query and `retrieved_at` but no content hash (`data/provenance.py`). `oddsky fetch` overwrites parquet in place (`store.py:83-85`).

When archives change: nothing happens until someone re-fetches. After a re-fetch, digests mismatch and the only way back is `git checkout` of the old parquet. There is no record of which archive state a digest belongs to beyond the commit.

Failure semantics:
- Mismatch with `made_with != __version__` → `drift` (`replay.py:39`), not a failure unless `--strict`.
- Mismatch with no `digest10` and a different platform → `platform_drift` (`replay.py:40`), never a failure. Missing `platform` is assumed `darwin-arm64` (`replay.py:35`).
- Only a same-version mismatch fails. See headline 1.

---

## 3. MCP tools and the Skeptic

### 3.1 Tool list

`OPEN_TOOLS` at `tools.py:705-708` (26). Blind mode drops `check_prediction, open_case, literature, prior_art` (`tools.py:709`). The stdio server registers them by name (`mcp_server.py:38-45`). The hosted server adds `whoami`, `publish_notebook`, `sky_ledger`, replaces `list_cases`, and adds a `model` argument to `register_prediction` (`hosted/app.py:124-186`).

| tool | purpose | inputs |
|---|---|---|
| `list_cases` | cases and ladder status | — |
| `list_classes` | the 12 explanation classes | `case?` |
| `case_overview` | start here: series, Gaia context, claims, hypotheses | `case` |
| `get_lightcurve` | points of one series, optional window and binning | `case, series, start?, end?, bin_days=0, max_points=300` |
| `describe_series` | stats, slope, single changepoint | `case, series` |
| `compare_windows` | median in A vs B with sigma | `case, series, a_start, a_end, b_start, b_end` |
| `observer_agreement` | per-observer or per-camera depth vs own baseline | `case, series, baseline_start, baseline_end, start, end, min_points=3` |
| `eclipse_period` | period of rare deep events; period-multiple warning | `case, series[], depth=0.3, p_min=0.2, p_max=300` |
| `fold` | phase fold; primary, secondary, even/odd depths | `case, series, period, t0, window_phase=0.012, n_bins=50` |
| `lens_fit` | point-lens fit, static and parallax, profile ranges | `case, series[], start, end, parallax=True, blend=False, baseline_start?, baseline_end?` |
| `periodogram` | Lomb-Scargle with window and alias flags | `case, series, min_period=0.5, max_period?, start?, end?` |
| `find_excursions` | dips and brightenings vs running baseline | `case, series, baseline_days=300, k_sigma=4, min_depth=0.05, start?, end?` |
| `cross_band` | slope dA/dB of near-simultaneous pairs | `case, series_a, series_b, tolerance_days=5, start?, end?` |
| `wise_color` | W1−W2 per visit vs W1 | `case` |
| `ir_excess` | NEOWISE excess over baseline, two-band temperature | `case, baseline_start, baseline_end, start, end` |
| `neighbors` | Gaia DR3 sources near the target | `case, radius_arcsec=30` |
| `skeptic_report` | run the Skeptic | `case` |
| `add_claim` | record a claim | `case, text, tag, calls?` |
| `retract_claim` | strike a claim, keep it | `case, claim, reason` |
| `add_hypothesis` | propose an explanation | `case, klass, statement, supports?, conflicts?, would_falsify, confidence?` |
| `update_hypothesis` | change status and confidence | `case, hypothesis, status, confidence?, reason` |
| `register_prediction` | machine-checkable prediction | `case, statement, probability, series, start, end, op, value, statistic="median", baseline_start?, baseline_end?, hypothesis?, resolve_by?` |
| `check_prediction` | grade against data in the case | `case, prediction, dry_run=False` |
| `open_case` | new case by name, fetch data (open only) | `name, title?, fetch_data=True` |
| `literature` | SIMBAD bibliography (open only) | `case` |
| `prior_art` | the Librarian (open only) | `ra?, dec?, radius_arcsec=5, topics?, case?, max_papers=25, epoch?` |

Validation that exists: claim `calls` must be real ledger ids (`tools.py:497-500`); hypothesis class must be in `CLASSES` and claim ids must exist, not on both sides (`tools.py:525-535`); hypothesis status must be legal (`tools.py:551`); a prediction's series must exist unless it names a known survey with no file yet (`tools.py:576-582`).

### 3.2 The Skeptic (`skeptic/report.py`)

Eleven checks in `BATTERY` (`report.py:428-431`). Statuses: `pass | warn | fail | skip`. A crashing check becomes `skip` with the error (`report.py:437-440`). The report is written to `skeptic.json`.

| check | rule and thresholds | lines |
|---|---|---|
| `blending` | Gaia neighbours within each survey's beam: NEOWISE 6.1", ASAS-SN 16", TESS 42", ZTF 2", AAVSO 5", ATLAS 8". **fail** if the brightest neighbour has ≥ 50% of the target's G flux; **warn** at ≥ 10%, or (NEOWISE only) a neighbour redder by > 1.0 in BP−RP with dG < 4. TESS CROWDSAP: fail < 0.7, warn < 0.9 | 16, 25-62 |
| `neowise_quality` | saturation (W1 < 8, W2 < 7): fail if > half of visits, warn if any. Quality cuts: warn if a band lost > 50% of exposures | 65-89 |
| `independent_confirmation` | only TESS optical → warn. Otherwise pass if ≥ 2 sources (survey, or AAVSO observer) have ≥ 20 good points each; TESS never counted | 92-125 |
| `gaia_baseline` | first 60 days of AAVSO/ASAS-SN V vs V predicted from Gaia G and BP−RP (Riello 2021): warn if \|Δ\| > 0.2 mag. Needs ≥ 10 V points | 246-271 |
| `chromaticity` | AAVSO B/R/I vs V (> 50 points each, V range > 0.2 mag, 0.5 d pairing): pass if every Pearson r > 0.7 | 128-155 |
| `onset_coverage` | three deepest dips > 0.1 mag vs a 600 d baseline (≥ 30 points): warn if one starts at a data edge or after a > 30 d gap | 188-213 |
| `aliases` | top Lomb-Scargle peak of the most populated band (≥ 30 points): warn if within 3% of a known rhythm (sidereal/solar day, 13.7 d, 29.53 d, 182.6 d, 365.25 d) or a window peak | 158-185; `periodogram.py:10-17,42-51` |
| `tess_systematics` | per sector, dips ≥ 5σ and ≥ 0.003 mag: suspect if within 0.3 d of a momentum dump or 1 d of a sector edge or orbit gap. fail if all dips are suspect, warn if some | 216-243 |
| `astrometry` | RUWE > 1.4 → warn | 274-284 |
| `allwise_photometry` | H-0016 diagnostic: aperture−profile \|w1mag−w1mpro\| > 0.3, low profile-fit SNR, offset from Gaia. One test → warn, two or more → fail. Appends the Reject Table duplicate if found | 287-335; `data/allwise.py:141` |
| `prior_art` | the Librarian's stored verdict: `studied` → warn; `mentioned`, `catalogued`, `unlisted` → pass, downgraded to warn if any source was unavailable | 338-425 |

The Skeptic has no check for: multiple testing, the significance of a single event against the survey's own false-alarm rate, or whether an event (as opposed to the dataset) has independent confirmation. The OS-0001 investigator says so in the write-up: "The pass describes the dataset, not the event" (`cases/OS-0001/investigations/claude-opus-5.5-2026-10-27.md`).

---

## 4. Trials machinery

Files: `src/oddsky/trials/{build,seal,score,sky}.py`, `trials/strange-stars-00{1,2}/`, `trials/page.json`, `trials/page_claims.py`, `trials/page_review.md`.

### 4.1 Packet construction (`trials/build.py`)

- `build(spec)` reads `spec.yaml` (`id, case, truth, cutoff_mjd?, salt?, why, truth_source?`) and calls `build_packet` per packet (`build.py:100-124`).
- Every series is shifted so day 0 is the first observation across all surveys (`build.py:62`, `scrub_series` `build.py:22-36`).
- Hindsight: rows with `t_mjd >= cutoff` are dropped (`build.py:24-25`).
- The packet's `case.yaml` has no target, a generic title, and a summary stating the cutoff day (`build.py:91-96`).
- "Salted" packets plant Gaussian dips on up to 4 real TESS momentum-dump times (`build.py:39-53`). Used once: Trial 001 T02.

### 4.2 Blinding

Removed: name, coordinates, aliases, calendar dates, Gaia source ids, AAVSO observer codes (→ `O1…`), TESS sector numbers (→ `Sa…`), ZTF field ids (→ `Fa…`), provenance queries.

Kept: Gaia `G, bp_rp, parallax_over_error, ruwe, teff_gspphot, abs_G, distance_pc, non_single_star` (`build.py:18`); for every neighbour within 30" `sep_arcsec, phot_g_mean_mag, bp_rp, dG, flux_ratio_G, ruwe` (`build.py:19`); band names; provenance row counts and cut lists (`build.py:86-90`).

Enforcement: blind mode refuses paths outside the packet (`tools.py:41-50`), drops four tools, rejects calendar dates (`tools.py:83-84`), and hides the target (`tools.py:139`). The trials were actually run through the CLI by sub-agents with shell access (`trials/strange-stars-001/runs/*/agent.yaml`: "honour system").

### 4.3 Sealing (`trials/seal.py`)

- Answers (`sealed/answers.yaml`) include a 16-byte random salt (`build.py:104`). `seal` writes the file's sha256 to `sealed/answers.sha256` (`seal.py:11-14`).
- The plaintext is gitignored (`.gitignore:12`); the reveal copies it to `revealed/answers.yaml`. `verify` compares hashes (`seal.py:17-20`).
- The time of sealing is a git commit date. `docs/SEALS.md` records that history was rewritten once before publication (hashes changed, dates kept, map in `docs/commit-map.tsv`), and that only "public from 2026-11-12" is externally checkable.

### 4.4 Grading (`trials/score.py`)

- Class score: per class, the max confidence among non-rejected hypotheses, renormalised (`score.py:17-26`). Top-1, top-2 and multi-class Brier over the manifest's classes plus any extra class the agent used (`score.py:55-58`). `truth: null` packets are recorded, not scored.
- Forecasts: relative days are mapped back with `t0_mjd`; a window starting less than one day before the cutoff is clipped to the cutoff; earlier → `invalid` (`score.py:71-83`). Pending only if the window ends after the latest data in any survey of the case (`score.py:87-92`); otherwise `evaluate`.
- "Recognised" is self-reported per packet in `runs/<agent>/agent.yaml` (`score.py:99-105`).
- Scorecards are written to `results/<agent>.json` and exported to the site.

Results on file (one run per model):

| trial | model | scored packets | top-1 | class Brier | forecasts graded / made | forecast Brier |
|---|---|---|---|---|---|---|
| 001 | Opus 5.5 | 10 | 1.0 | 0.103 | 8 / 8 | 0.093 |
| 001 | Haiku 5.5 | 10 | 0.5 | 0.707 | 3 / 6 | 0.092 |
| 001 | Fable 5.2 | 10 | 0.9 | 0.196 | 8 / 8 | 0.110 |
| 002 | Opus 5.5 | 5 | 1.0 | 0.062 | 10 / 15 | 0.228 |
| 002 | Haiku 5.5 | 5 | 0.4 | 0.713 | 7 / 12 | 0.248 |
| 002 | Fable 5.2 | 5 | 1.0 | 0.082 | 15 / 16 | 0.166 |

### 4.5 `page_claims.py` and `page_review.md`

`trials/page_claims.py` is the `paper-check` receipts file for `trials/page.json`: about 45 declarations recomputed from scorecards, manifests and run ledgers, three declared `external`. `trials/page_review.md` binds a three-pass referee review to the page's sha256 (`7a4a47c3…`). Pass 1 found the first draft unpublishable (15 points).

### 4.6 Known weaknesses

Disclosed by the project (`trials/page.json`, `page_review.md`, `docs/EPISTEMICS.md`):
- Opus and Fable said they recognised all 8 famous stars in Trial 001, so it cannot separate skill from memory.
- Trial 002's answer key is Oddsky's own conclusions; Opus 5.5, a contestant, worked on all four of those cases. Nobody outside has checked them.
- Two grader rules changed after the reveal (four verdicts changed, none became a hit). The grader also changed after Trial 001 (`tools.py:687-689`).
- Fable ran Trial 001 after the answers were revealed in the repo. Fable's Trial 002 run was interrupted; one packet (H03) was redone inside the repository, a directory away from the answers.
- A tool bug (list vs string argument) kept Haiku from `lens_fit` and `eclipse_period`.
- 11 of 43 Trial 002 forecasts were ungradable. Forecasts about one star are not independent. Each model wrote its own questions.
- The Trial 002 seal commit precedes the first investigator call by 29 seconds.

Not disclosed that I could find:
- **T06 and H02 in Trial 001 are both OS-0006 (SS Cyg)** (`spec.yaml:17,21`). Both packets start at day 0 on the same observation: T06's AAVSO series runs to day 50,027, H02's to 49,787. The hidden 240 days are in the sibling packet. The run record says packets were handled by "5 parallel [sub-agents], 2 packets each" (`runs/claude-fable-5.2/agent.yaml`).
- The seal covers only `answers.yaml`. Packets are not hashed; they can change after sealing.
- `build` regenerates the salt and overwrites `answers.sha256` on every run with no guard (`build.py:104,119`; `seal.py:13`).
- CI verifies only Trial 001's seal (`ci.yml:14`).
- The kept Gaia context plus neighbour geometry is a fingerprint that identifies the star to anyone who can query Gaia.
- `n ≥ 3` raw points is the whole gradability rule; 5 of Fable's 15 graded forecasts sat on exactly 3.
- No repeat runs, so no variance estimate; no human or no-tool baseline.

---

## 5. Sky Ledger and the hosted observatory

Files: `src/oddsky/hosted/*`, `infra/hosted/*`, `vercel.json`, `site/DEPLOY.md`, `site/genesis.py`.

### 5.1 What is stored where

| store | contents | code |
|---|---|---|
| Firestore `log/{seq:09d}` + `meta/head` | the Sky Ledger chain and its head | `hosted/db.py:86-99` |
| Firestore `pending/{seq}` | seals with a machine check awaiting a grade | `hosted/sky.py:44-46` |
| Firestore `observers`, `credentials`, `identities`, `claims`, `challenges`, `sessions`, `keys`, `oauth_clients`, `oauth_requests`, `oauth_codes`, `notebooks` | accounts, passkeys, tokens (hashes only), published notebooks | `hosted/auth.py`, `identity.py`, `oauth_server.py`, `notebooks.py:125-139` |
| GCS `gs://oddsky-sky-br3c3-data/notebooks/<CODE>/<case>/` | each observer's working copy: `case.yaml`, `ledger.jsonl`; all files for the observer's own cases | `hosted/notebooks.py:96-113` |
| Container image `/app/cases` | the casebook, frozen at deploy time | `infra/hosted/Dockerfile:9`, `notebooks.py:22` |
| `/tmp/oddsky-ws/<CODE>/cases/` | per-instance working copies | `notebooks.py:23` |

`ODDSKY_DB` defaults to `memory` (`db.py:120`); `deploy.sh:29` sets `firestore`.

### 5.2 Hash chain (`hosted/ledger.py`)

- `body` = canonical JSON of `{seq, ...content}` (sorted keys, compact, no NaN; `ledger.py:28-29`).
- `hash = sha256(prev + "\n" + body)` (`ledger.py:32-33`). First `prev` is 64 zeros.
- Append is a Firestore transaction on `meta/head` (`db.py:86-99`).
- Entry kinds: `seal` (observer, agent, model, case, target, prediction id, statement, probability, check, resolve_by, source, at), `grade` (ref seq, ref_hash, outcome, observed, n_points, note), `note`.
- Public: `GET /api/ledger` (JSON or JSONL), `GET /api/ledger/verify`, `GET /api/docket`. The `/ledger` page re-hashes in the browser from genesis (`web/js/live.js:522-529`).
- No endpoint edits or deletes log entries.

Limits of the design:
- Entries are not signed by observers. Attribution is the server's word.
- The head is not anchored anywhere outside Firestore (no signed checkpoint, no copy in git). Whoever controls the database can rewrite the whole chain consistently; a verifier detects that only against a head they saved earlier.
- Server-side `verify` does not check that the first `prev` is genesis, that `seq` is contiguous, or that the last hash equals `meta/head` (`ledger.py:41-52`). The browser check does test genesis.
- `verify` and the docket read at most 100,000 entries (`app.py:404`, `sky.py:119`).
- `at` can be supplied by the admin genesis import (`app.py:426-427`), so imported entries carry back-dated times by design; `source: "git"` marks them.

### 5.3 Sealing and grading

- On the hosted server `register_prediction` saves to the notebook, then appends a `seal` (`app.py:115-121`). No private predictions.
- `grade_due` (`sky.py:69-109`), for each `pending` whose window end is in the past: copy the case (casebook image copy, else the observer's notebook), re-fetch that one survey from the archive, run `evaluate`, append a `grade`. `unresolvable` waits until 60 days after `resolve_by` (`sky.py:28,102-105`). An exception grades nothing.
- Trigger: `POST /api/admin/grade` with header `x-oddsky-admin` (`app.py:449-456`). `site/DEPLOY.md:29` says Cloud Scheduler job `oddsky-grade-daily` calls it daily at 09:17 UTC. **The scheduler is not defined anywhere in the repo**; not verifiable here.
- Scoreboard: Brier per observer and per model over graded seals (`sky.py:138-155`).
- `site/genesis.py` + `POST /api/admin/genesis` import git-sealed predictions as observer `ODY`, idempotently (`app.py:412-433`).

### 5.4 Auth

_Left out of the public copy: a description of the hosted service's sign-in and credential handling. Given to the maintainer directly._

---

## 6. dr4day: what happens on Gaia DR4 release day

Files: `src/oddsky/dr4day/*`, `scripts/dr4_day.py`, `scripts/dr4_readiness.py`, `src/oddsky/data/gaia_epoch.py`, runbook in `site/DEPLOY.md:37-79`.

### 6.1 What it does

`scripts/dr4_day.py --release dr4` runs nine stages in order (`pipeline.py:35`). A failed stage is recorded and the next still runs (`pipeline.py:64-75`). Output goes to `~/oddsky-runs/h0014/dr4/`; small tables are copied to `hunts/H-0014/dr4/` and `hunts/H-0015/dr4/`.

| stage | what | code |
|---|---|---|
| `probe` | TAP schema tables and columns, classifier labels of lens sources, DataLink products for one reference source, one epoch-photometry request, column layout, time zero point. Emits a `fixes` list | `probe.py:31-117` |
| `readiness` | for each ungraded `GAIA:*` prediction in `cases/`: which release answered, span, points in window and baseline, identity check, provisional outcome from `evaluate` | `readiness.py:71-111` |
| `idmap` | DR3→DR4 ids from the neighbourhood table: nearest within 0.5" and \|ΔG\| ≤ 0.3, else the DR3 id unchanged. Writes the ensemble's id map once | `catalogue.py:63-86`, `pipeline.py:110-124` |
| `ensemble` | runs the sealed H-0009 grader as a subprocess | `pipeline.py:126-152` |
| `catalogue` | release lens catalogue, classifier-only lenses, flags and classes of targets, cones, cross-match | `pipeline.py:154-189`, `catalogue.py` |
| `epochs` | epoch photometry for every target, chunked, cached per source; failed chunks listed, never read as "absent" | `pipeline.py:191-218`, `archive.py:198-243` |
| `search` | per-source light-curve analysis, triage label, priority, VSX first pass, quick-look plots | `pipeline.py:220-292`, `lightcurves.py` |
| `astrolens` | H-0015: epoch astrometry of ranked lens targets fitted for a deflection | `astrometry.py:365`, `pipeline.py:294-308` |
| `report` | `summary.md`, copies | `pipeline.py:338-373` |

Targets (`targets.py`): tier 1 (about 250): cases with a Gaia id, cases with sealed Gaia predictions, 118 strong NEOWISE events, 67 H-0010 classifier-only lenses, events with no DR3 star. Tier 2 (about 3,300): unclassified NEOWISE brightenings, H-0004 R CrB candidates.

The pipeline never writes to a case, the Sky Ledger or a sealed file, with one documented exception: `hunts/H-0009/predictions/work/ensemble/dr4_idmap.csv`, written once (`pipeline.py:116-123`).

### 6.2 Hard-coded names and endpoints

All release-specific names are in `config.py` and can be overridden with `--set key=value` (`config.py:102-120`).

| item | value | where |
|---|---|---|
| TAP | `https://gea.esac.esa.int/tap-server/tap` | `config.py:26` |
| DataLink data | `https://gea.esac.esa.int/data-server/data` | `config.py:27`; also `gaia_epoch.py:24` (not overridable there) |
| DataLink links | `https://gea.esac.esa.int/data-server/datalink/links` | `config.py:28` |
| Login | `https://gea.esac.esa.int/tap-server/login`; credentials from `~/.config/oddsky/gaia.env` | `config.py:29`, `archive.py:44-50` |
| Release label | `"Gaia DR4"` | `config.py:90`, `gaia_epoch.py:28` |
| Schema | `gaiadr4` | `config.py:90` |
| Tables | `gaiadr4.{gaia_source, vari_summary, vari_classifier_result, vari_microlensing, vari_long_period_variable, vari_eclipsing_binary}` | `config.py:73-75` |
| Neighbourhood | `gaiadr4.dr3_neighbourhood(dr3_source_id, source_id, angular_distance, magnitude_difference)` | `config.py:92-93` |
| Flags | `gaiadr4.all_source_flags(source_id, has_epoch_photometry, phot_variable_flag)` | `config.py:94`, `probe.py:50` |
| Classifier columns | `classifier_best_class_name`, `classifier_best_class_prob` | `config.py:95` |
| Lens class label | `"MICROLENSING"` | `config.py:46` |
| Retrieval types | `EPOCH_PHOTOMETRY`, `EPOCH_ASTROMETRY`; `DATA_STRUCTURE=DATAMODEL_STANDARD`, `FORMAT=csv`, `VALID_DATA=false` | `config.py:51,55-56`, `archive.py:158-160`, `gaia_epoch.py:67-69` |
| Epoch span | MJD 56863.44 – 58868.92 | `config.py:90` |
| Epoch columns (DR4) | `g_obs_time, g_mag, g_flux_over_error`, `bp_obs_time, bp_mag, bp_flux_over_error`, `rp_*`, `transit_id` | `gaia_epoch.py:93-98` |
| Time zero point | `GAIA_T0_MJD = 55197.0` | `gaia_epoch.py:25`, `catalogue.py:24` |
| Chunking | 50 ids anonymous, 5,000 logged in; 2 s pause; retry on 429/5xx | `config.py:57-59`, `archive.py:36,89-109` |
| Epoch astrometry column aliases | `obs_time_tcb`, `centroid_pos_al`, … (several candidates per field) | `astrometry.py:44` |
| Probe reference source | `5959812622743175552` (a DR3 id) | `probe.py:21` |
| VSX mirror | `https://vizier.idia.ac.za/viz-bin/asu-tsv` | `catalogue.py:108` |

### 6.3 Assumed versus verified

Verified, per the repo's own records:
- The code path end to end against Gaia DR3 as a stand-in (`--release dr3`; outputs in `hunts/H-0014/dryrun_dr3/`, `hunts/H-0015/dryrun_dr3/`).
- The DR3 column layout and parsing (`tests/test_dr4day.py`, `tests/test_gaia_epoch_release.py`).
- The astrometry stage on simulated DR4-format tables only (`astrometry.py:248`, `pipeline.py:11`).

Assumed, from the draft DR4 data model of 2026-06-26 (`config.py:87-89`, `gaia_epoch.py:88-92`):
- Every DR4 table, column and label name above. The lens class label is stated as not given in the draft (`config.py:88-89`).
- That DR4 epoch photometry has no `rejected_by_photometry` or `variability_flag_*_reject` columns and that rejected values come back empty. If rejected values come back as numbers, they are graded as good points, because `to_series` flags nothing without those columns (`gaia_epoch.py:121-124`).
- That the time zero point is unchanged.
- That "most DR3 ids persist in DR4" (`probe.py:21`).
- That the dry run's id-map path is representative: the stand-in map (DR2→DR3 asked with DR3 ids) is acknowledged as invalid and is not applied (`pipeline.py:85-92`). So applying an id map to later stages has never run against real data.

The probe stage exists to turn these assumptions into a `fixes` list on the day.

### 6.4 How sealed forecasts get graded

| forecast | sealed | grader | trigger |
|---|---|---|---|
| 17 case predictions on `GAIA:G` (OS-0016, OS-0018…0025, OS-0036 P2, OS-0037 P1). 4 are 2022–23 windows that wait for DR5 | case.yaml in git; Sky Ledger via genesis import | hosted `grade_due` → `evaluate` | daily scheduler or manual `POST /api/admin/grade`. The runbook pauses the scheduler on 1 Dec and resumes after a human compares a dry run with readiness output (`DEPLOY.md:63,76`) |
| H-0009 ensemble (47 events) | `dr4_ensemble.md`, commit `c9e0cfb` | `hunts/H-0009/predictions/dr4_ensemble_grade.py` (469 lines) | pipeline stage `ensemble` (subprocess) |
| H-0014 search forecasts F1–F5 | `dr4_search_forecast.md`, `15541ff` | `hunts/H-0014/predictions/dr4_search_grade.py` (774 lines) | manual, after tier 1 and tier 2 |
| H-0015 astrometric forecasts F1–F5 | `dr4_astrometric_forecast.md`, `583e437` | `hunts/H-0015/predictions/dr4_astrometric_grade.py` (267 lines); refuses to run without `idmap.csv` | manual, after `astrolens` |
| H-0018 handedness | `dr4_handedness.md`, `4697510` | `hunts/H-0018/predictions/dr4_handedness_grade.py` (88 lines), takes a CSV of orbit solutions | manual; not part of the pipeline |

Points to know before the day:
- `site/DEPLOY.md:39` says 15 sealed GAIA predictions. The cases now hold 17 (OS-0036 P2 and OS-0037 P1 were added on 2026-11-03). `readiness.targets` picks up all 17. Whether the two newer ones are on the Sky Ledger is not verifiable here.
- The hosted grader fetches with `case.target.gaia_source_id` (a DR3 id) and `RELEASE="Gaia DR4"` (`fetch.py:117-118`, `gaia_epoch.py:67-69`). No id map is applied. `readiness.py:78-80` does the same, so it reproduces the grader's behaviour but cannot detect a renumbered source except through `identity_ok` (baseline median G within 0.3 mag of DR3 mean G), which needs a baseline and is advisory.
- If the DR4 request fails, `gaia_epoch` falls back to DR3 silently for the caller (`gaia_epoch.py:45-58`). Readiness prints `HOLD THE GRADER` when a fallback produced a resolvable outcome (`readiness.py:116-122`). The grader itself has no such hold.
- The hosted grader grades from the case copy baked into the image, so the service must be redeployed for any `gaia_epoch.py` fix (`DEPLOY.md:60,71`).
- The grader records a grade as soon as `evaluate` returns true or false. It has no "has the archive caught up to the window end" test (`sky.py:103-107`).
- Local `oddsky check` will leave four of these pending forever (section 9, D3).

---

## 7. Statistical machinery inventory

### 7.1 What exists in the package

| estimator | where | notes |
|---|---|---|
| Robust std (MAD), nightly median bins | `analysis/stats.py:11-35` | bin error = median err / √n |
| Single changepoint (two-segment L1) | `stats.py:62-90` | one step only; "sigma" from MAD of each side; no penalty for searching every split |
| Window medians, error of median | `stats.py:93-104` | 1.2533·max(MAD, median err)/√n; assumes independent points |
| Lomb-Scargle + spectral window + alias flags | `analysis/periodogram.py` | astropy analytic false-alarm probability for the top peak, white-noise assumption stated in the output (`periodogram.py:54,64`) |
| Running-baseline excursions | `analysis/excursions.py` | threshold max(kσ, min depth); no false-alarm rate |
| Eclipse period by phase clustering | `tools.py:236-302` | ad hoc score; checks period multiples 2–6; no significance |
| Phase fold, even/odd depths | `tools.py:304-341` | |
| Cross-band slope, W1−W2 correlation, two-band excess temperature | `analysis/color.py` | Pearson r and polyfit slope with no uncertainty |
| Point-lens fit, parallax, chi² profile ranges | `analysis/lensing.py` | multi-start least squares; 95% ranges at Δχ² = 4 after rescaling χ² to 1 per dof |
| Joint photometric + astrometric lens fit | `analysis/astrolens.py` | likelihood-ratio test, mass profile likelihood, θE upper limit, Asimov Δχ² and noncentral-χ² detection probability (`astrolens.py:604-650`), simulator (`:651`) |
| Galactic lens-population prior | `analysis/lenspop.py` | importance-weighted sampler |
| R CrB fade features and classifier | `analysis/fades.py` | thresholds set on synthetic curves, checked on 20 known stars |
| Two-point population excess | `analysis/twopoint.py` | binomial error; control-box subtraction; `simulate_two_visits` |
| Twice-seen catalogue completeness | `analysis/twiceseen.py` | chance-match-corrected completeness by magnitude and crowding, 50% limit |
| Recurrent-outburst template bank | `imaging/recurrence.py` | F statistic, within-season shuffle null, Fourier phase-randomisation null, per-cycle test, `p_value = (1+k)/(1+n)`, `inject()` (`:596`) |
| Difference-imaging detection | `imaging/detect.py` | matched filter with empirical local noise rescaling; dipole test |
| Variability metrics | `imaging/metrics.py` | von Neumann ratio, zigzag turns, class rules |
| NEOWISE afterglow features | `sky/neowise_pixel.py:137-176` | fixed thresholds |
| Brier scores | `trials/score.py`, `hosted/sky.py:138-155` | no calibration curve, no reliability decomposition, no confidence interval |

### 7.2 What is missing institution-wide

**(a) Injection-recovery / completeness: no shared machinery.**
- In the package: `imaging/pipeline.py:231-241` accepts an `inject` callback; `imaging/recurrence.py:596` injects an outburst train; `analysis/astrolens.py:651` and `dr4day/astrometry.py:248` simulate; `analysis/twiceseen.py` measures a catalogue's completeness against a deeper one.
- Per hunt, as scripts: `hunts/H-0012/scripts/completeness.py` and `sensitivity.py`, `hunts/H-0013/scripts/inject.py`, `hunts/H-0011-pilot/scripts/05_sensitivity.py`, `hunts/H-0015/scripts/s4_acceptance.py`, `hunts/H-0018/scripts/controls.py`, `scripts/hunt_h0008_efficiency.py`, `scripts/hunt_h0009_efficiency.py` (recovery of known lenses, not injection).
- There is no common interface (inject → run the hunt's detector → recovery fraction with interval), no common output format, and the light-curve tools exposed to agents (`find_excursions`, `periodogram`, `eclipse_period`, `lens_fit`) have no injection path at all. Hunts H-0001 to H-0007 have none that I found.

**(b) Look-elsewhere / multiple-testing accounting across hunts: none.**
- One estimator handles it internally: the recurrence shuffle null is taken over the full template grid (`recurrence.py:28-31`).
- Elsewhere it is prose in READMEs and reviews (e.g. `hunts/H-0012/README.md:228`: "about 4").
- Nothing counts how many stars, statistics, windows or hunts were searched before a candidate was called interesting. No trials-factor, Bonferroni or false-discovery-rate code exists in `src/`, `scripts/` or `hunts/` (searched for those terms). The funnel numbers that would feed such an account live as hand-copied prose in `site/hunts.json`.

**(c) Selection functions: none as objects.**
- The term appears only in `hunts/H-0008/README.md` and its review. Efficiency is estimated per hunt (H-0008, H-0009, H-0012). No reusable representation of "probability this survey plus this pipeline detects an event with these parameters at this position", so rates and non-detections cannot be compared or combined across hunts.

**(d) Machine-readable registry of claims across hunts: none.**
- Structured claims exist only per case (`case.yaml`), and only cases have them. Hunt-level claims (rates, counts, null results, "X of Y are artifacts") are prose in 19 READMEs.
- `site/hunts.json` is the nearest thing: hand-written, 14 of 20 hunts (missing H-0006, H-0011-pilot, H-0017, H-0018, H-0019, H-0020), numbers "copied from [the README's] funnel table" (`_comment`).
- `Case.hunt` is filled for 22 of 37 cases; OS-0010 to OS-0014 have `hunt: null` although `hunts.json` attributes them to H-0001 and H-0002.
- `paper.py` claims files are the only machine-checked hunt-level numbers, and only for documents that have one (the Trials page, the H-0016 note).

**(e) Preregistration objects: none in the schema.**
- Per-case `Prediction`/`Check` is a preregistered point forecast about one series.
- Hunt-level preregistration is Markdown: `hunts/H-0018/PREREGISTRATION.md` (with post-hoc addenda A and B), `hunts/H-0019/PREREGISTRATION.md`, and four sealed forecast documents with bespoke grader scripts (section 6.4).
- Each grader encodes its own rule format (`RULE`, `GRADED` dicts). There is no common object for hypothesis, statistic, sample, decision rule, allowed post-hoc changes and seal hash, and nothing lists which analyses were preregistered and which were exploratory. `docs/SEALS.md` is a hand-kept table of four hashes.

**(f) Institutional memory of failures: prose only.**
- `site/hunts.json` `wrong[]` (about ten entries), `hunts/H-0002/BUG-2026-10-28.md`, referee reports, comments in code that cite the incident behind a rule (e.g. `fetch.py:172-174`, `tools.py:243`, `twopoint.py:36`, `metrics.py:173-174`).
- Some failures became code: the Skeptic's `allwise_photometry` and `prior_art` checks, `eclipse_period`'s multiple warning, `paper-check`.
- There is no structured failure log (failure mode, how detected, which check now covers it, which earlier results it could have affected), and no mechanism that re-runs a new check over old cases. `skeptic.json` files are whatever version last ran.

Also absent: a common null-model or bootstrap utility, calibration or reliability analysis of stated probabilities, uncertainty on scorecard numbers, any accounting for correlated predictions (several cases carry nested or mutually dependent predictions, e.g. OS-0001 P1/P2 on the same window), and versioning of grader rules (the meaning of `faintest` changed after predictions were sealed; D4 below).

---

## 8. The 37 cases

Status counts: observation 13, anomaly 2, reproduced 19, interpreted 2, closed 1, validated 0, artifact 0.
Totals: 266 claims (106 observed/computed with no cited call; 21 retracted), 28 predictions, 0 resolved.

"Origin hunt" is `Case.hunt`; where that is null and `site/hunts.json` attributes the case, it is given in brackets. "Review" = a referee report in `cases/<id>/reviews/`; "hunt" = the case or its Gaia id is named in a hunt-level referee file; a dash means neither. Predictions show the series and the window end date, then `resolve_by`.

| id | object | status | origin hunt | claims (no-call) | predictions: window end → resolve_by | referee review |
|---|---|---|---|---|---|---|
| OS-0001 | ASASSN-21qj | reproduced | — (seed) | 18 (0) | P1, P2 AAVSO:V 2027-06-15 → 2027-07-31; P3 AAVSO:V 2028-06-15 → 2028-07-31 | — |
| OS-0002 | KIC 8462852 | observation | — (seed) | 0 | — | — |
| OS-0003 | EE Cep | reproduced | — (seed) | 25 (1) | P1 AAVSO:V 2031-07-01; P2, P3 AAVSO:V 2031-07-15 → 2031-08-01 | case |
| OS-0004 | R CrB | observation | — (seed) | 0 | — | — |
| OS-0005 | R Cyg | observation | — (seed) | 0 | — | — |
| OS-0006 | SS Cyg | observation | — (seed) | 0 | — | — |
| OS-0007 | AA Tau | observation | — (seed) | 0 | — | — |
| OS-0008 | Gaia DR3 1633269723578294016 (control A) | observation | — (control) | 0 | — | — |
| OS-0009 | Gaia DR3 1441063855405214080 (control B) | observation | — (control) | 0 | — | — |
| OS-0010 | NSV 1302 | interpreted | [H-0001] | 6 (1) | — | — |
| OS-0011 | Gaia DR3 2037357495383317504 | interpreted | [H-0001] | 4 (0) | — | — |
| OS-0012 | Gaia DR3 4482344869315388928 | closed | [H-0001] | 20 (3) | — | case |
| OS-0013 | Gaia DR3 5792808347020475136 | anomaly | [H-0002] | 14 (4) | — | case (2) |
| OS-0014 | Gaia DR3 6733428488637673984 | anomaly | [H-0002] | 29 (12) | — | case |
| OS-0015 | Gaia DR3 4152421080966024704 | reproduced | H-0004 | 26 (2) | P1 ZTF:ZTF_r 2028-02-05 → 2028-03-01; P2 ZTF:ZTF_r 2027-12-01 → 2028-01-01 | case |
| OS-0016 | Gaia DR3 170329679884731008 | reproduced | H-0007 | 9 (2) | P1 GAIA:G 2017-09-23 → 2027-06-30 | case (2) + hunt |
| OS-0017 | Gaia DR3 6772245406602788608 | reproduced | H-0007 | 10 (3) | — | case (2) + hunt |
| OS-0018 | Gaia DR3 4158424169627436800 | reproduced | H-0008 | 10 (7) | P1 GAIA:G 2020-01-20; P2, P3 GAIA:G 2016-06-30 → 2027-12-31. P4 2023-05-31, P5 2022-04-30, P6 2023-04-30 → 2032-12-31 (DR5) | follow-up brief review only |
| OS-0019 | Gaia DR3 4090003970570642816 | reproduced | H-0008 | 8 (5) | P1 GAIA:G 2020-01-20 → 2027-12-31; P2 GAIA:G 2023-05-31 → 2032-12-31 (DR5) | follow-up brief review only |
| OS-0020 | Gaia DR3 6020322385418675200 | reproduced | H-0008 | 4 (4) | P1 GAIA:G 2017-10-16 → 2027-12-31 | hunt (DR4 referee) |
| OS-0021 | Gaia DR3 5952322268527918208 | reproduced | H-0008 | 3 (3) | P1 GAIA:G 2018-10-09 → 2027-12-31 | hunt (DR4 referee) |
| OS-0022 | Gaia DR3 5862971688685406976 | observation | H-0009 | 1 (1) | P1 GAIA:G 2018-08-10 → 2027-12-31 | hunt (DR4 referee) |
| OS-0023 | Gaia DR3 5932843350525331968 | observation | H-0009 | 1 (1) | P1 GAIA:G 2017-09-29 → 2027-12-31 | hunt (DR4 referee) |
| OS-0024 | Gaia DR3 5863586423081438848 | observation | H-0009 | 2 (2) | P1 GAIA:G 2015-10-05 → 2027-12-31 | hunt (DR4 referee) |
| OS-0025 | Gaia DR3 5882495205642608896 | observation | H-0009 | 2 (2) | P1 GAIA:G 2017-09-24 → 2027-12-31 | hunt (DR4 referee) |
| OS-0026 | Gaia DR3 5959812622743175552 | reproduced | H-0009 | 5 (5) | — | hunt |
| OS-0027 | Gaia DR3 4143495279954502016 | reproduced | H-0009 | 4 (4) | — | hunt (DR3 sweep) |
| OS-0028 | Gaia DR3 4070998667212085888 | reproduced | H-0008 | 4 (4) | — | — |
| OS-0029 | Gaia DR3 4145977633638478336 | reproduced | H-0009 | 5 (5) | — | hunt (DR3 sweep) |
| OS-0030 | NGC 3239 IR transient 2020 | reproduced | H-0012 | 12 (11) | — | hunt |
| OS-0031 | NGC 2403 periodic IR source | reproduced | H-0012 | 6 (6) | — | — by id (H-0013 README is "refereed in-line") |
| OS-0032 | NGC 55 fading dusty star | reproduced | H-0012 | 4 (4) | — | — by id |
| OS-0033 | NGC 4945 periodic IR source | reproduced | H-0013 | 5 (5) | — | — by id (in-line only) |
| OS-0034 | NGC 3344 periodic IR source | reproduced | H-0013 | 5 (5) | — | — by id (in-line only) |
| OS-0035 | M81 recurrent IR outburst | reproduced | H-0013 | 4 (4) | — | — by id (in-line only) |
| OS-0036 | HM Sge | observation | — | 14 (0) | P1 AAVSO:V 2028-01-01 → 2028-02-01; P2 GAIA:G 2020-01-20 → 2027-03-01; P3 AAVSO:I 2027-08-15 → 2027-10-01; P4 AAVSO:I 2027-10-01 → 2027-11-15 | — |
| OS-0037 | Gaia DR3 1801411783339764608 (BD+28 4177) | observation | H-0016 | 6 (0) | P1 GAIA:G 2020-01-20 → 2027-03-01 | — |

Caveats on the review column: the match is by case id or Gaia source id appearing in a referee file, so cases reviewed under another name (the NGC objects in `hunts/H-0012/reviews/`) may be undercounted. All reviews are by Claude referee agents; none is by an outside astronomer.

Observations on the set:
- OS-0030 to OS-0035 have no `data/*.parquet`; their evidence is figures and hunt tables, so no ledger call can be replayed against them.
- OS-0010 and OS-0011 are `interpreted` with no prediction; the ladder text says an interpreted hypothesis "makes a prediction".
- OS-0012 is `closed` with one hypothesis still `favored` at 0.97 (the corrected explanation).
- OS-0036 and OS-0037 predictions are authored `unknown-agent` (no `ODDSKY_AUTHOR` set; `tools.py:38`).
- OS-0002 and OS-0004 to OS-0009 are trial stock: data only, no argument.

---

## 9. Code-quality risks and concrete defects

Ordered by consequence. "Verified" means I confirmed it by reading code and data; none was confirmed by running the code path.

### Integrity of the record

- **D1. Replay cannot fail on old entries.** `replay.py:39` classes any mismatch from another package version as drift; `cli.py:196` fails only on `bad` unless `--strict`; `ci.yml:13` omits `--strict`. With `__version__` 0.3.1, 529 of 832 entries are exempt. Verified by reading; not run.
- **D2. Claims are not bound to the ledger.** `add_claim` logs only id and tag (`tools.py:505`); a claim's text can be edited in `case.yaml` with no trace outside git. Missing citations only warn (`tools.py:504`): 106 of 266 claims. Scripts record `computed` claims with `calls=[]` (`scripts/dr4_cases_record.py:80`).
- **D3. Local `oddsky check` will never grade four DR4 predictions.** `check_prediction` returns pending while `frame.t_mjd.max() < check.end` (`tools.py:602`). OS-0018 P1 and OS-0019 P1 end at MJD 58868.99999 (an ISO date plus 0.99999, `tools.py:86`), past the DR4 span end 58868.92 (`config.py:90`). OS-0036 P2 and OS-0037 P1 end at 58868.0 and need a transit in DR4's last 0.92 day. The same rule strands any prediction on a survey that has ended; the trial scorer was patched for this (`score.py:85-88`), the tool was not. The hosted grader is unaffected (it uses the clock).
- **D4. A sealed prediction's statistic changed meaning.** OS-0001 P3's statement says "the faintest-2% level (98th percentile)" (`cases/OS-0001/case.yaml`, P3). `evaluate` now uses the faintest nightly median (`tools.py:687-692`, changed after Trial 001). `Check` carries no grader version.
- **D5. Two sources of truth for a grade.** `case.yaml` `resolution` (set by local `oddsky check`) and Sky Ledger `grade` entries (set by the hosted grader) use different gating rules and different copies of the data. Nothing reconciles them.
- **D6. Case ledgers are mutable and unchained.** `replay --seal` rewrites the file (`replay.py:49-52`). Ids are `len+1` with no lock (`store.py:107-108`); on the hosted service (concurrency 20, up to 3 instances; `deploy.sh:28`) two calls on one case can produce duplicate `K` ids, and `notebooks.sync` uploads whole files so the last writer wins (`notebooks.py:96-113`; the lock at `:27-32` is per process).

### Grading and DR4 day

- **D7. No id map on the grading path.** Section 6.4. `fetch.py:117-118`, `gaia_epoch.py:62-85`, `readiness.py:78-80`.
- **D8. The hosted grader grades on partial data.** With ≥ 3 points and a closed window it records true/false at once; the 60-day grace applies only to `unresolvable` (`sky.py:102-107`). A grade is permanent.
- **D9. `sky.grade_due` has no test.** The only references are its definition and the admin route (`sky.py:69`, `app.py:456`). `test_hosted.py:37` exercises `grade_entry` and the scoreboard, not the fetch-and-evaluate path.
- **D10. Root handling is inconsistent in the pipeline.** `ENSEMBLE_DIR` is used relative to the working directory at `pipeline.py:117,119,127-128,132`, while other stages join `self.root` (`:178,298,361`). Harmless when run from the repo root, which `scripts/dr4_day.py:41` enforces; wrong for any other `root`.
- **D11. Non-table responses are dropped silently in `gaia_epoch`.** A non-zip body without a `source_id` column is skipped (`gaia_epoch.py:72-78`), so an error page with HTTP 200 reads as "no epoch photometry". The `dr4day` client raises in the same situation (`archive.py:165-166`). The hosted grader uses the former.
- **D12. Runbook drift.** `DEPLOY.md:39` counts 15 Gaia predictions (17 exist). `DEPLOY.md:32-33` says genesis "refuses to run on a non-empty ledger"; the code is idempotent and appends (`app.py:414-433`).

### Trials

- **D13. T06/H02 leak** (section 4.6). `trials/strange-stars-001/spec.yaml:17,21`. Verified from the packet parquet time ranges.
- **D14. Seal is overwritable and does not cover packets.** `build.py:104,118-119`, `seal.py:11-14`.
- **D15. CI checks one of two seals.** `ci.yml:14`.

### Skeptic and tools

- **D16. TESS blend radius exceeds the neighbour table.** The Skeptic tests 42" for TESS (`report.py:16`) but `fetch` stores neighbours within 30" only (`fetch.py:74`), so sources between 30" and 42" are never counted. `tools.neighbors` advertises a 21" TESS pixel (`tools.py:481`).
- **D17. `independent_confirmation` passes on dataset size, not on the event.** Two AAVSO observers with 20 points each anywhere in the record pass (`report.py:112-113`).
- **D18. One failing periodogram hides the whole alias check.** `report.py:175` indexes `["peaks"][0]` without checking for the error dict; the exception turns every survey's alias result into one `skip` (`report.py:437-440`).
- **D19. Gaia→V transformation is applied outside its stated range** (−0.5 < BP−RP < 2.75; `report.py:252-253`).
- **D20. `eclipse_period` crashes on empty input.** If every series is empty, `np.concatenate([])` raises (`tools.py:252`).
- **D21. The changepoint and window "sigma" values assume independent points** and, for the changepoint, ignore the search over split positions (`stats.py:71-87,101`). They are reported to agents as significances.

### Hosted service

_Left out of the public copy: seven findings (D22-D28) about the hosted service. Given to the maintainer directly._

### Hygiene

- **D29. Version strings disagree.** MCP server reports `0.1.0` (`mcp_server.py:37`); the HTTP User-Agent is `oddsky/0.1` with a wrong repository URL (`data/http.py:12`); package is 0.3.1.
- **D30. No test coverage** for `mcp_server.py`, most of `cli.py`, `hosted/notebooks.py`, `trials/sky.py`, `imaging/fetch.py`, and the network clients `gaia.py`, `neowise.py`, `aavso.py`, `ztf.py`, `asassn.py`, `tess.py`, `simbad.py`. The data layer that every claim rests on is the least tested part.
- **D31. Most scientific code is outside the tested package.** 442 Python files under `hunts/` against 14,617 lines in `src/`; four hunt scripts are exercised by tests (`hunts/H-0012/scripts/merge_triage.py` and `targets.py`, `dr4_search_grade.py`, `dr4_astrometric_grade.py`).
- **D32. `Case.hunt` is incomplete** (15 of 37 null, 5 of them attributable; section 7.2d), so origin cannot be read from the data model.
- **D33. `uv.lock` appeared untracked in the worktree during this read.** I did not create it (I ran only `.venv/bin/python` one-liners); another session is probably working in the same checkout.

### Not checked

- The live Sky Ledger, Firestore and the Cloud Scheduler job (no network).
- `site/build.py` beyond its docket and hunts loaders; `web/js` beyond the ledger verifier.
- `imaging/` and `librarian.py` were read at the level of docstrings, constants and function signatures, not line by line.
- `docs/OPEN_QUESTIONS.md` and `CONTRIBUTING.md` (headings only); the hunt READMEs (searched, not read through).
- Whether any defect above actually fires: nothing was executed.
