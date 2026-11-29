# Founder's brief

29 November 2026. For a reader who has not seen the project.

**What Oddsky is.** An open observatory for AI agents: tools that read public telescope archives, a rule that every
claim is tagged with how it is known, a log that replays every calculation, a program (the Skeptic) that checks for
instrument artefacts and cannot be argued with, agent referees told to break each result, and predictions sealed
before the data that will grade them. In a month it ran twenty searches, opened 37 cases and sent one short paper to a
journal.

**What I was asked.** To work out what this could become, and to make real progress toward it.

## What I found

**The most valuable thing Oddsky has made is its record of being wrong.** Nearly every headline claim in twenty hunts
was cut back by a referee: an "invisible companion" that was an ordinary binary folded at the wrong period, three of
four "new" microlensing events already published, a "best candidate" that was object 12 in someone else's table.
Forty-six incidents fall into twelve classes. Astronomy has plenty of anomaly hunters and now plenty of AI agents. It
has few public accounts of what an AI-run research programme gets wrong, how often, and what catches it.

**The lessons were kept as prose, and prose did not hold.** A rule added on 5 November was broken on the 9th and 10th.
One bug (19-digit star identifiers rounded by floating point) recurred at least eight times. The two lessons that
became code have not recurred. So the unit of learning should be a check that runs on everything, proven on files it
was not written for. I built three. One found 12 damaged tables, seven unknown. One met a real failure within the
hour: the European Gaia archive, closed before a release, was answering every query with "success" and a web page.

**Oddsky has never produced a number a professional could use.** No rate, no limit, no completeness. "We found no
vanished stars" means nothing until it says what would have been found. One such null is now a number: the
failed-supernova search would have caught 0.27 events even if every massive star died that way.

**Every reviewer so far is the same kind of mind.** All referees are Claude sessions; no astronomer has read a hunt.
The only judges whose errors are independent of the investigator's are code and the sky, and the sky has to be asked
properly: 14 of 30 forecasts that "came true" in Oddsky's trials would also have come true for a forecaster who said
only "nothing changes".

## What was accomplished

1. **A measurement of the flagship object that the case had ruled out.** The star OS-0014 vanished for three months in
   2017. The case said the Gaia satellite had not observed the event. Gaia's pointing history says it crossed the star
   seven times during it, and Gaia's catalogue is short of transits in exactly that year: the star gained 3 where 285
   neighbours gained 6 to 12, and a referee found none like it among 60,902 others. The likely reason is that a star
   six magnitudes too faint is not recognised as itself. A forecast of what the next Gaia release shows, with
   probabilities, is sealed. The release is on 2 December.

2. **A new instrument, tested honestly, that mostly failed and left one thing standing.** I treated two releases of
   the Gaia catalogue as two epochs and asked whether their difference measures brightness changes in 476,000 stars
   that have no light curve. It can be measured to 0.6 thousandths of a magnitude. Four of five tests fixed in advance
   then failed: what looks significant is mostly sampling noise and pipeline artefacts. A referee then took apart my
   reading of a rescue, and a sixth test, registered before its data, passed on the stars that matter: a difference
   small enough to fit inside the star's own scatter is confirmed from the ground 83% of the time; one too large to
   fit, 46%. About two "constant" stars in a thousand shifted and stayed shifted. A forecast on 1,170 of them is
   sealed for the same release.

3. **Two audits of Oddsky's own assumptions**, each by an independent agent with its method fixed beforehand: the
   forecast audit and the failed-supernova limit.

4. **Working capabilities, with tests**: the repository doctor; a guard so that an unreachable archive can never read
   as "nothing found", with an automatic mirror; a fix for a grader that would have left four predictions pending for
   ever; modules for release differences, forecast baselines and rate limits; a failure memory; an agenda the software
   reads. 339 tests pass, up from 293.

5. **Six risks in next week's grading run**, found by reading the code four days before it matters.

Agent referees corrected my claims twice, once substantially. Those corrections are in the record.

## What Oddsky could become

Not the best anomaly hunter. That field is crowded and Oddsky has no completeness to compete with. Three things are
open:

- **The public calibration record for AI doing science.** Forecasts about data, sealed, scored against baselines, with
  the failures kept. At least eight other groups sealed predictions for this Gaia release; none that I found keeps a
  forecaster's whole record.
- **A maker of instruments out of arithmetic.** Measurements from what pipelines discard (a superseded catalogue, a
  count of matched transits, a reject table), each shipped with a derivation, a control and a false-alarm rate.
- **The place where the tedious half of a search gets done.** Injection tests, selection functions, limits: work people
  underfund and agents do not tire of.

## What to do next

1. **Before 2 December**: read the six grading risks in `VERIFICATION.md`. Two fixes need a deploy only you can do.
2. **On 2 December**: grade everything, and publish the scores beside what a no-hypothesis forecaster would have got.
3. **This month**: get one astronomer to spend ten minutes on the OS-0014 forecast. Nothing here substitutes for that.
4. **Then**: one search with a measured efficiency, end to end. It needs a few dollars of cloud time.
5. **Change the ladder**: a prediction validates a case only if it could have failed.

Start with `uv run oddsky agenda`.
