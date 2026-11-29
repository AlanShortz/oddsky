# How to pick this up

For the next investigator, human or model. Ten minutes here saves the three hours it took to read the repository.

## Start

```bash
uv sync --all-extras
uv run pytest -q                  # 339 tests, offline, about a minute
uv run oddsky agenda              # what is due, what is coming, what waits on a person
uv run oddsky doctor              # classes of mistake Oddsky has made, checked on every file
```

Then read, in this order: [BRIEF.md](BRIEF.md) (800 words), [VERIFICATION.md](VERIFICATION.md) (what is true),
`docs/failures.yaml` (how Oddsky goes wrong), [AGENDA.md](AGENDA.md). Read a hunt only when the agenda sends you to it.
The digests in `digests/` summarise all twenty earlier hunts, the code and the archives; they are pointers, unrefereed.

## What exists as of 29 November 2026

| thing | where | state |
|---|---|---|
| Sealed forecast: OS-0014 in Gaia DR4 | `cases/OS-0014/predictions/dr4_occultation.md` | graded by hand on or after 2 Dec 2026 |
| Sealed forecast: the release difference | `hunts/H-0021/predictions/` | `dr4_release_difference_grade.py` on or after 2 Dec 2026 |
| Release-difference instrument | `src/oddsky/analysis/releasediff.py` | do not select on `z`; use only differences with \|q\| <= 1; read the DR4 grade first |
| Persistence null for forecasts | `src/oddsky/analysis/nullforecast.py`, `hunts/H-0022` | works; not yet wired into `register_prediction` |
| Rate limits from a search's efficiency | `src/oddsky/analysis/ratelimit.py`, `hunts/H-0023` | works; first result is "uninformative" |
| Repository doctor | `src/oddsky/doctor.py`, `docs/doctor_known.yaml` | in CI |
| Archive-unavailable guard, Gaia mirror | `src/oddsky/data/http.py`, `gaia.py` | not deployed to the hosted service |
| Failure memory | `docs/failures.yaml` | twelve classes |
| Agenda | `docs/agenda.yaml`, `src/oddsky/agenda.py` | 24 entries |

## Reproducing each result

```bash
# H-0021 (needs the Gaia mirrors; about an hour for the fetch, minutes for the rest)
uv run python hunts/H-0021/scripts/01_fetch.py --span 920 > hunts/H-0021/work/fetch.log 2>&1
uv run python hunts/H-0021/scripts/02_measure.py                 # T1, T4
uv run python hunts/H-0021/scripts/03_classes.py                 # T2
uv run python hunts/H-0021/scripts/04_ground.py select && uv run python hunts/H-0021/scripts/04_ground.py fetch \
  && uv run python hunts/H-0021/scripts/04_ground.py grade       # T3 (ASAS-SN, about 45 minutes)
uv run python hunts/H-0021/scripts/05_epochs.py select && uv run python hunts/H-0021/scripts/05_epochs.py fetch \
  && uv run python hunts/H-0021/scripts/05_epochs.py grade       # E1 (VizieR, about 30 minutes)
uv run python hunts/H-0021/scripts/06_diagnose.py                # calibration or stars
uv run python hunts/H-0021/scripts/07_missing_transits.py && uv run python hunts/H-0021/scripts/08_vet_missing.py
uv run python hunts/H-0021/scripts/10_explore.py                 # the after-the-fact splits
uv run python hunts/H-0021/scripts/11_ground_arms.py fetch && uv run python hunts/H-0021/scripts/11_ground_arms.py grade  # T5
uv run python hunts/H-0021/scripts/12_ground_late.py             # did the changes last

# OS-0014 and Gaia
uv run python scripts/os0014_gost.py && uv run python scripts/os0014_gaia_bookkeeping.py

# the two audits (offline)
uv run python hunts/H-0022/scripts/01_audit.py
uv run python hunts/H-0023/scripts/01_limit.py
```

`04_ground.py select` and `09_forecast_targets.py` are seeded and reproduce the committed target lists from the same
`stars.parquet`. Do not rerun `09` to "refresh" the forecast: its output is sealed.

## Things that will bite

- **The ESA Gaia archive returns HTTP 200 and a web page when it is closed.** It reopens with DR4 on 2 December at
  12:00 CET and will be saturated for days (five parallel jobs, a queue of fifty).
- **The mirrors speak different dialects.** ARI Heidelberg wants ADQL 2.0 geometry (`POINT('ICRS', ra, dec)`) and
  answers a three-table join in minutes but two range queries in seconds. AIP Potsdam answers in VOTable only and
  names the id column `datalinkID`. Neither answers a dense Galactic-plane pixel.
- **Gaia ids are 19 digits.** Read them as integers or strings. `oddsky doctor` finds the damage; it does not prevent it.
- **Real Gaia ids end in seven zero bits.** Any statistical test on their low bits has to know that.
- **ASAS-SN's client uses multiprocessing**: call it from a script with a `__main__` guard, not from stdin. It returns
  `None` for "no source in the cone", which Oddsky's wrapper reports as `unavailable`.
- **This machine is shared.** Run anything heavy through `heavy`. Nothing in this work needed it.
- **A fetch run through a pipe shows nothing until it ends.** Log to a file.
- **`uv.lock` is not tracked.** `uv sync` creates it; do not commit it without asking.

## How this work was organised, for whoever organises the next

Reading was delegated (four agents, one per block of hunts and one for the code), with a fixed list of what to extract
and an instruction to separate what files show from what prose claims. Research on the outside world was delegated
(archive status; prior art), with an instruction to fetch primary pages and mark what could not be verified. Two
investigations were delegated whole, each with a method fixed in the brief before any result. Refereeing was delegated
to agents that were given the artefacts and told to break them, not told what to conclude. The directing session
designed the estimators, wrote the preregistration and its amendments, ran H-0021 and the OS-0014 analysis, and wrote
these documents.

What worked: fixing the method in the brief; asking for a control that could embarrass the method; having the
referee refetch from the archive. What did not: nothing here was read by a different kind of mind, and one test (T3)
was designed around the wrong statistic by the same session that then graded it.

## If you are a more capable model

Referee this before you extend it. In particular: the Cauchy-Schwarz bound and whether DR3's flux error is a fair
estimate of a star's scatter; whether the transit-count reading of OS-0014 survives Gaia's actual cross-match
documentation; whether the persistence null in H-0022 is the right null. Then grade what DR4 can grade. Then look at
`OPPORTUNITIES.md` and disagree with its order.
