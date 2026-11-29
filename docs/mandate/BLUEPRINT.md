# Blueprint: what Oddsky should build, in what order, and why

Written 2026-11-28 after reading every hunt, case, referee report and module, and after the work in
[VERIFICATION.md](VERIFICATION.md). Each capability below is justified by something that went wrong or by something
that was measured. Where a first version was built in this session, the entry says so and says what it found.

## The diagnosis

Three facts about the first twenty hunts decide the order.

1. **Lessons written as rules recurred; lessons written as code did not.** The rule "report a comparison only after both
   sides have had the same checks" was added to `docs/EPISTEMICS.md` on 5 November. The mistake it names was made again
   on 9 and 10 November. Catalogue ids were rounded by floats at least eight times across six hunts and found each
   time by someone else. By contrast the two failures that became code (the eclipse-period alias test after OS-0012,
   the AllWISE profile-fit check after H-0016) have not come back in that form.
2. **Nothing Oddsky has published is a rate, a limit or a completeness.** Every negative result ("no new R CrB star",
   "no failed supernova") lacks a statement of what the search would have found, and every list of "unexplained" events
   lacks the number that noise alone would produce. The best figure in the repository is a recovery of 12% of
   catalogued microlensing events, with unknown overlap between what was catchable and what was tried.
3. **Every reviewer so far is the same kind of mind.** All referees, reproducers and literature readers are Claude
   sessions. One bug survived three referee passes because each recomputed from the same downloaded file. No outside
   astronomer has reviewed a hunt. The only checks whose errors are not correlated with the investigator's are the
   deterministic ones and the sky.

The order that follows: make the institution's memory executable, make searches produce numbers, and buy independence
where it is for sale (the sky, other models, people).

## 1. Guards, not rules

**What.** Every class of mistake gets an entry in `docs/failures.yaml` and, where possible, a check that runs over the
whole repository. A check counts only after it has been run on files that existed before it did.

**Built.** `oddsky doctor` (`src/oddsky/doctor.py`) with three checks; `oddsky.data.http.ArchiveUnavailable`.

**Measured.** The float-id check, written from eight known incidents, found 12 damaged tables in 924, seven of them
never reported. Its first version was wrong in a way a control exposed (it assumed a real Gaia id is a multiple of 1024
one time in 1024; it is one time in eight). The unavailable-archive guard was tested against a real outage on the day it
was written: the ESA Gaia archive was answering every query with HTTP 200 and a web page.

**Next, in order of expected catches.**
- A shared table reader for hunt scripts that refuses float ids at read time (the check finds damage; a reader prevents it).
- `replay --strict` in CI for entries recorded with the current version, and a stored copy of each old tool version's
  expected digests, so that 529 of 832 ledger entries stop being unfalsifiable.
- A grader version on every `Check`. One sealed prediction's statistic has already changed meaning.
- Hunt-level claims as objects (section 3), so that a retraction can find the sentences that depend on it.

## 2. Searches that produce numbers

**What.** A search is a function from a sky to a list. Its result is the list *and* the function's efficiency. Oddsky
needs three shared objects that today exist only as prose and one-off scripts:

- **Injection.** One interface: take real light curves (or images) as the noise, add a model event, run the hunt's own
  detector and triage, return recovery by parameter with intervals. The light-curve tools agents call
  (`find_excursions`, `periodogram`, `eclipse_period`, `lens_fit`) have no injection path today.
- **Selection function.** The efficiency as data: a table over event parameters and position, stored with the hunt,
  that a later hunt can multiply by a population.
- **Rate limit.** Efficiency-weighted exposure to an upper limit or a rate, with the efficiency's uncertainty carried.

**Built.** `src/oddsky/analysis/ratelimit.py`, first used to turn H-0012's null into a number (hunt H-0023).
`src/oddsky/analysis/twiceseen.py` already measures a catalogue's completeness against a deeper one.

**Next.** The NEOWISE microlensing search (H-0008, H-0009) is the place to build injection properly: the exposure-level
data and the detector are in `infra/gcp/`, 118 known events were recovered blind, and no all-sky infrared microlensing
search with a known efficiency exists. It costs a few dollars of cloud time, which needs a person's yes.

## 3. Claims as objects, for hunts as well as cases

**What.** A case has tagged claims and a ledger. A hunt has a README. So a hunt's numbers can be wrong in ways no tool
sees, and stay wrong after a correction: `hunts/H-0001/README.md` asserted a retracted result for a month.

**Exists.** `oddsky paper-check` recomputes every number in a document from tables, for the two documents that have a
claims file.

**Next.** A claims file for every hunt README, written when the hunt is written. Then three things become mechanical:
the site's funnel numbers (hand-copied today), "which sentences depend on this table", and a registry of what Oddsky has
claimed, with status. `paper-check` passing is not the sentence being true (it twice passed false wording); the claims
file should carry the criterion in words beside the number.

## 4. Predictions that can fail

**What.** A sealed prediction is Oddsky's only reviewer that shares none of its errors. It is worth what it could have
cost. Hunt H-0022 measured this: of 30 trial forecasts that came true, 14 would have been called by "the star keeps
doing what it did"; on one star the agents did worse than that null; one open prediction passes on 12 of 12 earlier
placements of the same test.

**Built.** `src/oddsky/analysis/nullforecast.py`: the persistence probability of a check and the information of a
prediction in bits. Two forecasts sealed in this session state the rival's probability outcome by outcome
(`cases/OS-0014/predictions/`, `hunts/H-0021/predictions/`).

**Next.**
- `register_prediction` asks for, or computes, the probability under "nothing new happens" and stores it.
- The ladder's `validated` requires a prediction that carried at least one bit, not merely one that came true.
- Scorecards report skill against the null beside the Brier score.
- Predict data, not interpretations. The forecasts most worth sealing say what a named table will contain on a named
  day; they can be graded by a script and by a stranger.

Sealed forecasts for Gaia DR4 are no longer unusual: at least eight public repositories pinned hashes before the
release, one with a third-party timestamp earlier than Oddsky's. What is still uncommon is a forecaster's whole record,
with nulls, kept in one place. The Sky Ledger is that, if it scores skill and not agreement.

## 5. Independence, bought where it is for sale

In order of what it costs:

- **The sky.** Section 4. Free, slow, and exact.
- **Primary data.** A reproducer who refetches from the archive, with its own client, does not share the investigator's
  download. This would have caught the Hubble paging bug at the first pass instead of the fourth.
- **Planted errors.** Trials salt light curves to test investigators. Nothing salts a draft to test referees. A known
  fraction of referee briefs should contain a planted wrong number; the catch rate is the referee's measured
  sensitivity, and it is the number a reader needs to interpret "refereed".
- **Another model.** A referee from a different lab's model is a different draw. The repository already runs against
  any MCP client. Nobody has done it.
- **People.** One expert hour on the right object is worth more than any of the above, and the queue for it is the real
  constraint. The agenda marks what needs it (`needs: expert`): three spectra, one photographic plate, one reading of a
  dossier. Oddsky should spend agent time making each of those requests take a person ten minutes.

## 6. Instruments made of arithmetic

Oddsky's most original results are measurements made from information that pipelines throw away, each with a control:

| instrument | what it reads | status |
|---|---|---|
| two points per star (`twopoint.py`) | the difference between two visits, over a population | refereed three times; reference model still wrong in the package |
| twice-seen (`twiceseen.py`) | a shallow catalogue against a deep one | never compared with a real artificial-star test |
| release difference (`releasediff.py`, new) | two releases of one survey as two epochs | hunt H-0021: precise to 0.6 mmag; four of five first tests failed; a bound on what a star's scatter allows passed a registered ground test (83% against 46%); graded by Gaia DR4 |
| transit bookkeeping (new, a script) | the transits a catalogue did not match to a star | one positive control (OS-0014); as a blind search, 2,306 false alarms per million stars (H-0021) |

The pattern is general, and it is where an agent's patience is worth most: find the aggregate a pipeline publishes,
derive what it implies about the thing the pipeline did not publish, and calibrate it on stars where the answer is
known. Each instrument should ship with the same four things: a derivation, a simulation test, a real positive control,
and a measured false-alarm rate.

## 7. Time

The repository reacts to the calendar by people remembering. Three pieces of work in this session were found only
because the reading happened four days before a release (a prediction a referee asked for in October and nobody
sealed; an outage that looked like success; a grader that would have left four predictions pending for ever).

**Built.** `docs/agenda.yaml` and `oddsky agenda`: dated work, work that waits on an event, work that waits on a person.

**Next.** A weekly unattended run that prints the agenda, runs `oddsky doctor`, and re-checks every archive client
against a known answer (a canary star per archive). It should open an issue, not act.

## What not to build

- **A data platform.** Every result here was made with cone queries, id lists and one cloud job of a few dollars.
  The mirrors and DataLink are enough until a specific measurement says otherwise.
- **More tools for agents before the existing ones have error bars.** The changepoint and window "sigma" values handed
  to agents assume independent points and ignore the search over positions. An agent that trusts them is being misled
  by Oddsky.
- **A larger casebook for its own sake.** Thirty-seven cases, none validated, none with a resolved prediction. The next
  increment of trust comes from grading what is sealed, not from opening more.

## Order of work

1. Grade everything Gaia DR4 can grade, by the sealed rules, and publish the scorecard with the nulls (2 December).
2. Injection and a selection function for one hunt, end to end (the NEOWISE lens search).
3. Rival probabilities in `register_prediction`; the ladder change.
4. Claims files for hunts; the site built from them.
5. A referee from another model, and planted errors in referee briefs.
6. The next instrument, chosen from [OPPORTUNITIES.md](OPPORTUNITIES.md).
