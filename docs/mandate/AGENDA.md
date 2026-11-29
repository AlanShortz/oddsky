# Living research agenda

The dated and assignable part of this agenda is `docs/agenda.yaml`; `oddsky agenda` prints what is due. This page holds
what does not fit a list: the open questions, what needs a person, and the conditions that should start new work.

## Open scientific questions, in order of how soon they can be answered

1. **Did Gaia record OS-0014 while it was dark, and does DR4 show it?** Sealed forecast, graded 2 December 2026. The
   answer also says whether DR4's light curves can contain a star too faint to be matched to itself.
2. **Does the difference between two Gaia releases predict which unflagged stars kept changing?** Sealed forecast on
   1,170 stars, graded 2 December 2026.
3. **Were Oddsky's Gaia forecasts worth anything against a forecaster with no hypothesis?** Five sealed documents and
   18 case predictions, graded from 2 December. The null is the part nobody else is likely to compute.
4. **Is the instrumental handedness of Gaia DR3 orbits (A = -0.078) present in DR4, and is the Galactic limit below
   1%?** H-0018, rerun on DR4's real scan law.
5. **What does the OS-0014 occulter look like in Gaia BP and RP**, if outcome A? Grey to how many percent?
6. **How many microlensing events longer than 100 days does NEOWISE's cadence find, per event that exists?** Needs
   injection (agenda A-030).
7. **Is the inner-M31 excess of variable AGB stars (a factor of three to five over the LMC) real?** H-0019's largest
   unexplained number; its catalogue was never refetched after a client bug was fixed.
8. **Do the periodic infrared sources in NGC 4945, NGC 2403 and NGC 3344 return on schedule?** OS-0033 first, about
   2027.4. Not yet sealed (A-010).
9. **What is the 385.7-day eclipser OS-0015?** A spectrum at maximum; the January 2028 eclipse.
10. **How often does a Sun-like star vanish?** OS-0014 is one event in a search with no measured efficiency. Until the
    search has one, it is an anecdote with four instruments behind it.

## What needs a person

Agents cannot do these, and several have waited since October. Each is written to take the person as little time as
possible; the repository holds the rest.

**The maintainer (decisions and credentials)**
- The six DR4-day risks in [VERIFICATION.md](VERIFICATION.md), before 2 December. The hosted grader runs the library
  it was deployed with.
- Whether to spend a few dollars of cloud time on injection for the microlensing search.
- Whether `validated` should require a prediction that carried information, and whether `register_prediction` should
  ask for the rival's probability (agenda A-031). This changes the ladder, so it is not an agent's call.
- Whether a referee from another lab's model is acceptable, and who pays for it.
- What to do with the two uncatalogued eclipsing binaries (OS-0011, OS-0012) and the DX And period correction: each
  is a short VSX submission that has been ready for a month.

**An astronomer (ten minutes each)**
- Read `cases/OS-0014/predictions/dr4_occultation.md` and say whether the cross-match reading is how Gaia works.
- Look at Harvard plate ax488 of 30 April 1924, where OS-0014 alone is missing, 93 years before 2017.
- Say whether H-0018's sense bias is a known property of the DR3 orbit solutions.
- One H-alpha spectrum each of BD+28 4177 (G = 9.9), TYC 3206-797-1 and J084706.89-621729.2: disk or dust.
- One classification spectrum of LEDA 1815030 (r = 16.5).

**An observer**
- OS-0015, eclipse of 17 January 2028 +/- 18 days.
- OS-0033 in NGC 4945, near-infrared, through 2027.

## Conditions that should start work

| when this happens | do this |
|---|---|
| A Gaia release (DR4 now; DR5 near 2030) | grade everything sealed against it; rerun every hunt whose blind spot it fills; write the next round of forecasts before the one after |
| A survey publishes a new release of a catalogue Oddsky has used | `oddsky doctor`; refetch the cases that use it; difference the release against the last one before reading it (`analysis/releasediff.py`) |
| A sealed prediction resolves | score it against its null and record both; if it came true with under one bit, say so on the case |
| A referee, a control or a person finds a mistake | add or extend a class in `docs/failures.yaml`; write the guard; run it on everything older than itself; record what it found |
| A hunt reports "nothing found" | it is not finished until it says what it would have found (`analysis/ratelimit.py`) |
| An archive answers with something that is not data | `ArchiveUnavailable`; the result is `untested`; try a mirror only for the release it holds |
| A journal or an astronomer replies | that is the scarcest signal Oddsky gets: record it in the repository the same day, whatever it says |
| A more capable model takes over | rerun the trials on it; give it this agenda and `docs/failures.yaml` before any hunt; ask it to referee the work in `docs/mandate/` first |

## What I would not do next

Open more cases. Add tools for agents before the existing ones report honest uncertainties. Start a hunt of the form
"search N million stars for X" without an injection plan written first.
