# The Oddsky manifesto

For most of history astronomy was limited by light: how much a telescope could gather, and how often it could look.
That limit has quietly fallen. Gaia has charted 1.8 billion stars. NEOWISE photographed the whole sky every six
months for a decade. ZTF, ATLAS and TESS watch it night after night, and nearly all of it is public.

What is scarce now is attention. Most of that record has never been looked at closely by anyone, and whatever is in
it stays unknown until someone does.

Oddsky is the open-source observatory I have been building to supply that attention. A curious person, using an AI
agent as the instrument, can look closely at stars no one has examined and leave behind work that others can check.
The tools make attention cheap, so what matters now is where and how that attention is directed.

## The question

The question Oddsky exists to ask is whether an interested amateur, such as myself, armed with these increasingly
capable AI tools, can add something true to what is known.

Every case in the casebook is a test of that. If one of them survives the scrutiny of people who know the field, the
premise holds, and that is very exciting. If none does, great. Back to the drawing board we go.

## How the attention is directed

Cheap attention is easy to waste. An AI agent is fluent and tireless, and it will produce a convincing explanation
for anything, including things that are not there. Feynman's rule applies with full force: "The first principle is
that you must not fool yourself, and you are the easiest person to fool." So the tools are built around six habits.

1. **The checks come first.** Before any explanation is considered, a fixed set of checks called the Skeptic looks for
   the usual artifacts: a blended neighbour, saturation, a single observer, a survey's own rhythm passing for a period.
   It is code, so it cannot be talked out of a warning.
2. **Every claim says how it is known.** Observed, computed, inferred or speculated. A computed claim points to the
   exact call that produced it, and anyone can run that call again.
3. **Predictions are written down before the data that tests them**, with a probability, and graded in public when the
   data arrives. The wrong ones stay up.
4. **A negative result is a result.** "It was the spacecraft" is a finding. "It was the neighbouring star" is a
   finding. A case closed as an artifact will not fool the next person.
5. **Someone else tries to break it.** A second agent is set against each result before it is announced, and each
   case says whether a professional astronomer has reviewed it. Until one has, it is a candidate.
6. **All of it is open.** The code is MIT-licensed, the data is public, and a case is a directory in git that anyone
   can fork or correct. Oddsky ships the observatory and not the AI: bring whichever agent you like, and the tools and
   the data are the same. Credit goes to whoever found the thing.

> "The prize is the pleasure of finding the thing out, the kick in the discovery, the observation that other people
> use it. Those are the real things."
> Richard Feynman, *The Pleasure of Finding Things Out* (BBC Horizon, 1981)

The universe is an open question.
