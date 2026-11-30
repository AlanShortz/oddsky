# The November 2026 mandate: what was asked, what was done, where to start

On 28 November 2026 the maintainer asked for an investigation of what Oddsky could become, with real progress toward
it, and for the result to be left in the repository so that a later investigator could resume. This directory is the
written part. The working part is in the places each document points to.

| read this | for |
|---|---|
| [BRIEF.md](BRIEF.md) | the whole thing in 800 words |
| [VERIFICATION.md](VERIFICATION.md) | what is established, provisional, failed, untested, unreachable; the risks in the Gaia DR4 grading run |
| [OPPORTUNITIES.md](OPPORTUNITIES.md) | which questions are worth asking next, with prior art and cost |
| [BLUEPRINT.md](BLUEPRINT.md) | what to build, in what order, and what not to |
| [AGENDA.md](AGENDA.md) and `docs/agenda.yaml` | open questions, what needs a person, what starts new work; `oddsky agenda` |
| [CONTINUE.md](CONTINUE.md) | how to pick it up: commands, reproduction, traps |
| `docs/failures.yaml` | twelve classes of mistake, where each happened, what guards against it now |
| [FIELD_STUDY.md](FIELD_STUDY.md) and [field/](field/) | a survey of five areas of astrophysics for practices AI could change, each attacked by a critic; the synthesis |
| [digests/](digests/) | unrefereed summaries of all twenty earlier hunts, the code, the archives and the literature |

Executed research:

| | question | result |
|---|---|---|
| [`cases/OS-0014`](../../cases/OS-0014) (claims C30-C36, `predictions/`) | Did Gaia observe the star that vanished? | Its catalogue is short the transits of the event (3 gained, neighbours 6-12). Forecast sealed for DR4. |
| [`hunts/H-0021`](../../hunts/H-0021) | Is a superseded catalogue an epoch? | Precise to 0.6 mmag; four of five first tests failed; a physical bound passed a later registered ground test (83% against 46%); forecast sealed for DR4. |
| [`hunts/H-0022`](../../hunts/H-0022) | Would Oddsky's forecasts have passed anyway? | The agents beat persistence overall (Brier 0.146 against 0.419), not on every star; 14 of 30 passes were cheap. |
| [`hunts/H-0023`](../../hunts/H-0023) | What does H-0012's null say about failed supernovae? | Nothing: 0.27 detections expected even if every core collapse failed. |

Implemented: `oddsky doctor`, `oddsky agenda`, `oddsky.data.http.ArchiveUnavailable` with a Gaia mirror,
`analysis/releasediff.py`, `analysis/nullforecast.py`, `analysis/ratelimit.py`, a grader fix for windows that end on a
release's last day. Tests: 293 before, 339 after.

Everything was done by Claude sessions. No person has reviewed it.
