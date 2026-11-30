# A ground-up look at astrophysics: where would tireless, careful labour change the work?

29 November 2026. Five agents each surveyed one area of astrophysics from primary sources; five more were told to tear
the surveys' proposals apart. Their files are in [field/](field/). This page is the synthesis. Everything here was done
by Claude sessions in about twenty minutes of wall time; the literature searches were cut short by a search budget, so
"no prior art found" is weak throughout, and no astronomer has read any of it.

## The question

A working astronomer told the founder where his time goes: reduction and completeness done by hand, artificial-star
tests redone privately by everyone, stars with two measurements ignored, archive photometry unused, mixed-instrument
data avoided, telescope time won by polished proposals. Is that one person's corner of the field, or the field?

## What the surveys found

**The pattern is real, and it is patchier than one conversation suggests.**

| claim | where it holds | where it does not |
|---|---|---|
| Completeness is redone privately | Resolved stellar populations (PHAT: 2,000 CPU-hours per 50,000 artificial stars, run on 1.5% of its footprint); JWST deep fields (rebuilt per paper); TESS occurrence rates (each paper reruns its own injections) | Gravitational waves and fast radio bursts publish injection-based selection functions. PHAT and PHATTER did release their artificial stars; nobody reuses them across programmes |
| Humans sit inside the selection | Transient scanning; lens grading (graders disagree regardless of seniority); 32,814 TESS signals vetted by eye by about 40 volunteers; 91 of 185 high-redshift candidates removed by eye in one survey | Kepler statistics, asteroid linking and dust mapping are automated |
| Data with few epochs are dropped | The APOGEE binary catalogue rejects sources with fewer than three visits; changing-look quasar searches give lists, not rates | |
| Mixed-instrument data are avoided | Quasar variability over decades; small-body searches | Eroding: nine spectroscopic surveys were homogenised in one catalogue this month |
| Archives go unread | Crowded-field Hubble photometry, by its own authors' account | X-ray archives are heavily used (about 60% of XMM papers are archival) |
| Follow-up is the bottleneck | About 90% of reported transients never get a spectrum | That is telescope time, not labour |
| Allocation by proposal | JWST accepted 1 proposal in 11.2 this cycle | Swift grants about 99% of urgent requests |

**The critics found no strong idea among forty.** Of the eight ranked proposals in each of five areas, none was judged
"strong: nobody has done it". About a third were already done, often within the last eighteen months. About a third
were naive: the convention being inverted exists because of the measurement, not because labour was scarce. The
machinery critic said it best: completeness does not transfer because it belongs to a reduction, not to a sky; table
coordinates mostly come from the same databases one would check them against; a deeper catalogue is not truth where
the limits matter.

So the honest answer to "is there a dogma to overturn?" is no. Astrophysics is not asleep. Anything a clever outsider
thinks of in an afternoon has usually been done by a graduate student, and the things that have not been done are
mostly not done for a reason.

## What survived

The proposals the critics called worth a pilot have one shape in common. Not a new trick: **a rate, with a selection
function measured by injection, and a forecast sealed before the data that grade it.**

| area | pilot | what the critic required |
|---|---|---|
| Galaxies | The rate of changing-look quasars from SDSS against DESI, where the literature gives incidences from 0.02% to 9.6% | Read the DESI team's own paper first; model the chance a quasar got a second spectrum; seal a forecast for the next release |
| Galaxies | One shared injection-recovery completeness for public JWST mosaics, starting with a single field and a single published selection | Reproduce the published curve first; then predict which candidates spectroscopy confirmed |
| Transients | Precursor outbursts before nearby supernovae across several surveys | Restrict to within about 40 Mpc; the product is a rate with its efficiency, not a list |
| Transients | Take the human out of one selection function | Only if the result is an occurrence rate |
| Planets | Radial-velocity spectra that sit public and unpublished for unconfirmed TESS candidates | About 15 candidates, not the 162 first counted |
| Stars | Completeness predicted from public artificial stars | Naive within one observing setup; a real test must cross instrument and reduction (hunt H-0027 is testing this) |
| Machinery | Do published Gaia-based numbers survive the next release? | Only as a registered forecast with a retrodiction first |

Two things are time-limited by Gaia DR4 on 2 December: anything sealed about DR3 must be sealed before it. Oddsky has
six forecasts sealed already; the critics' warning about a seventh made in three days ("a rushed seal that scores near
a trivial baseline is a public negative") is right, and none was added.

## Where more analysis changes nothing

Each survey was required to say this, and it is the part most worth keeping in view. The distance ladder, kilonova
counterparts, faint-transient spectra, isolated black-hole masses, the number of Earth-like planets, biosignatures,
stellar opacities and convection, baryon feedback, and the oversubscription of telescopes are limited by photons,
instruments or theory. So is trust: preprint servers and journals are tightening intake against AI-written work, and
the measured failure of astronomy agents is a plausible wrong answer with no error signal. More output of that kind
subtracts value.

## What this changes for Oddsky

1. **Stop looking for the idea nobody had.** Forty proposals, ten agents, no strong one. The same was true of Oddsky's
   own hunts: every novelty claim in the first twenty was cut back.
2. **The scarce thing is the unglamorous half.** In every area the surviving pilots are the ones that turn a list into
   a rate. That needs injection, a selection function and patience, which is the work people underfund and agents do
   not tire of. Oddsky has never finished one (hunt H-0025, in progress, is its first with injection) and should make it the default.
3. **Completeness may not be a shareable utility after all.** The founder's adviser asked for it; two critics say it
   cannot transfer between reductions. H-0027 is the test. If the critics are right, the service to offer is running
   the tests, not predicting them.
4. **Sealed forecasts are the one thing an outsider can bring that the field cannot dismiss.** The critics, who
   dismissed most things, kept recommending them.
5. **A person who knows the field, one hour a week, is worth more than ten more agents.** The critics here caught
   factual errors in the surveys (a "validation set" that is four stars; a blinding citation that is wrong) of the
   kind a specialist catches in a glance and an agent writes with confidence.
