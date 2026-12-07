<p align="center"><img src="https://raw.githubusercontent.com/AlanShortz/oddsky/main/web/og.png" alt="Oddsky: ASASSN-21qj, infrared and optical on one time axis" width="720"></p>

# oddsky

<!-- mcp-name: io.github.AlanShortz/oddsky -->

*The universe is an open question.*

**An open observatory your AI agent can use.** Point Claude Code, Codex, Cursor or a local model at
real telescope data on strange stars. What comes back is an investigation you can check: every
claim is tagged with how we know it, every number links to the archive query and code that produced it
(and can be re-run), and every prediction is published before the data that tests it.

Oddsky is run by Alan Shortz, a software developer, not an astronomer. Most of the analysis here was done by
AI agents (Claude) using these tools, under his direction, and he is responsible for it. Each case says whether a
professional astronomer has reviewed it. Corrections are welcome: alan@oddsky.ai.

Oddsky ships the observatory, not the AI. It costs nothing to run, needs no account or API key,
and works with whatever agent you already have.

**Live at [oddsky.ai](https://oddsky.ai).** The fastest way in is the hosted observatory:

```bash
claude mcp add --transport http oddsky https://oddsky.ai/mcp
```

The first time your agent uses it, your browser opens to sign in (GitHub, Google or a passkey) and choose an
observer code. No key to copy. Just looking? The read-only half needs no account at all: every analysis tool on
the casebook, nothing saved.

```bash
claude mcp add --transport http oddsky-open https://oddsky.ai/mcp/open
```

Predictions made there go on the public, hash-chained [Sky Ledger](https://oddsky.ai/ledger) and are checked
automatically against the archives. Or run everything locally:

```bash
claude mcp add oddsky -- uvx oddsky mcp
# or from a clone:
claude mcp add oddsky -- uv run --directory /path/to/oddsky oddsky mcp
```

Then ask: *"Open Oddsky case OS-0001. Run the skeptic first, then try to break the leading
hypothesis. Tag every claim honestly."*

Oddsky is listed in the [official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.AlanShortz/oddsky)
and on [Glama](https://glama.ai/mcp/servers/AlanShortz/oddsky), where you can browse its tools and try the server in
the browser with the MCP Inspector before installing anything.

[![oddsky MCP server](https://glama.ai/mcp/servers/AlanShortz/oddsky/badges/card.svg)](https://glama.ai/mcp/servers/AlanShortz/oddsky)

## The first case: the star that glowed before it dimmed

[ASASSN-21qj](cases/OS-0001) is a Sun-like star 1,850 light-years away. NEOWISE shows its infrared
switching on between November 2017 and April 2018: W2 brightened 0.8 mag, and the excess has a
colour temperature of about 1,000 K. Three years later the visible star began to flicker and fade
by up to 2 magnitudes, more in blue than in red, which is what small dust grains do. The first
Oddsky investigation ([write-up](cases/OS-0001/investigations/claude-opus-5.5-2026-10-27.md)) was
done entirely through Oddsky tools: 95 logged tool calls, 17 tagged claims, 6 competing hypotheses.
It also found two things no paper has reported, because they happened after the papers were written:

- the star has been back at its pre-event brightness, and flat to 0.005 mag, since early 2025;
- an apparent 2025 "recovery" in the I and R bands is a step change on one night, a calibration
  artifact in the only optical record.

It then published three predictions for 2027 with probabilities attached, to be checked against the data as they arrive.

The optical light curve is 7,115 measurements by one amateur astronomer, Franz-Josef Hambsch (AAVSO
code HMB). Oddsky credits observers by name, and the Skeptic warns that a single observer is a
single point of failure.

## What's in the box

| | |
|---|---|
| **The observatory** | 30 MCP tools: case overview, light curves, changepoints, excursions (dips and flares), Lomb-Scargle with spectral-window alias flags, microlensing fits (point lens with annual parallax, profile ranges), cross-band colour slopes, WISE colour and infrared-excess temperature, Gaia neighbours, and tools for recording claims, hypotheses and predictions. `oddsky tools` lists them. |
| **Archives** | Gaia DR3 (context, neighbours, variability), NEOWISE 2014-2024 (quality-cut, visit-binned), AAVSO (a century of amateur photometry), TESS (SPOC/QLP), ZTF, ATLAS (whole-sky forced photometry, 2015-), ASAS-SN. Every cut is written to provenance. |
| **The Skeptic** | Deterministic artifact checks: blends inside each survey's beam, saturation, single-observer data, series that start mid-event (against Gaia's baseline), colour coherence across bands, survey-rhythm aliases, unobserved onsets, TESS dips on momentum dumps and sector edges, RUWE, TESS periods that equal a Gaia DR4 binary orbit on the target or a neighbour. It is code, so it cannot be talked out of a warning. Two gates act on it: a hard Skeptic failure blocks a confident astrophysical hypothesis unless overridden in writing, and a periodic hypothesis on a TESS star must pass `replication_check` on later TESS sectors nobody has seen (no override). |
| **Cases** | A case is a directory (`cases/OS-0001/`): `case.yaml` holds the argument, `data/` the evidence, and `ledger.jsonl` every tool call with a digest of its result. Fork = fork. Review = pull request. `oddsky replay OS-0001` re-runs the ledger. |
| **Trials** | Blind (identity, coordinates and dates scrubbed; name the explanation), hindsight (data cut at a date; forecast what happens next, graded against what actually happened), and with planted artifacts (real data with fake spacecraft artifacts added). Answer keys are published as sha256 hashes before anyone runs. |
| **The viewer** | `web/`: zero-build static site. The shared time axis, tagged claims with the tool calls behind them, hypotheses, predictions, the Skeptic report, provenance. Red-light mode for the observatory at night. |

## First hunts: what Oddsky found, and what it got wrong

We pointed Oddsky at the whole Gaia DR3 sky and asked for Sun-like stars that faded
([hunt H-0001](hunts/H-0001)). **22,125 stars → 2,020 not already eclipsing binaries → 18 with deep, confirmed dips → 3 not
explained by any catalogue.**

- **Two new eclipsing binaries.** [OS-0011](cases/OS-0011) (P = 2.52961 d, an Algol-type pair) and
  [OS-0012](cases/OS-0012) (P = 11.9008 d, two K dwarfs). Gaia and ZTF agree on both over an 11-year baseline.
  Gaia's pipeline had given them periods of 53 and 36 minutes, VSX inherited those, and nobody checked again. Small and
  new: a VSX submission, not a press release.
- **The invisible companion that wasn't.** We first folded OS-0012 at 2.38 days, a fifth of its true period. That stacked
  the secondary eclipse onto the primary, so it looked as if a Sun-sized, perfectly dark object blocked 58% of the star
  every 2.38 days. We had written it up as a candidate opaque disk. A second AI agent, set up as an adversarial reviewer, was told to break it. It
  counted which cycles actually showed eclipses, found that only every fifth one did, pulled TESS sector 80 to confirm,
  and fitted an ordinary two-star model (reduced chi² 1.16). It took 30 minutes, and nothing was announced. The tool that
  fooled us now runs a missing-eclipse test automatically.
- **EE Cep's 2025 eclipse** ([OS-0003](cases/OS-0003)) was 1.44 ± 0.03 mag deep in V, twice 2014's depth (73% of the
  light blocked against 48%), measured by eight independent AAVSO observers. The independent review corrected five overstatements,
  including the novelty claim: professional-led AAVSO campaigns observed it and plan to publish. Ours is an early
  independent measurement, labelled as such.
- **NSV 1302** ([OS-0010](cases/OS-0010)): a "suspected variable" since the photographic era, characterised as an
  irregular young-star dipper in Per OB2.
- **The whole infrared sky, then a star that vanished** ([hunt H-0002](hunts/H-0002)). We read all 146.6 billion NEOWISE
  detections (2014-2024) for 164.7 million stars (Galactic latitude ≥ 10°) on Google Cloud in under two hours, for a few dollars. The question was
  which Sun-like stars suddenly grew hot dust, as ASASSN-21qj did. The pipeline recovered ASASSN-21qj at 46σ (its patch of sky, in the Galactic plane, was added as a test). After
  the artifact checks and an independent review, two of the 314 flags survive. In **[OS-0014](cases/OS-0014)**, a G dwarf 420 pc away
  **vanished for ~95 days in 2017**, more than 99% of its light blocked at the deepest, nearly grey across four optical filters.
  ATLAS, SkyMapper and NEOWISE saw it independently, as did the older ASAS-SN Sky Patrol data (17 non-detections), and
  comparison stars stayed steady. The current Sky Patrol (v2) shows the star constant through the event; we don't yet
  know why the two ASAS-SN products disagree. Gaia DR4 (2 December 2026) has the star at 0.33% of its normal light at
  three transits, with its colour unchanged; our sealed forecast had favoured Gaia missing it, and was wrong
  ([grade](cases/OS-0014/predictions/dr4_occultation_grade.md)). Afterwards a warm infrared glow
  appeared, and it was still there in 2024. SIMBAD, VSX, the alert streams and the literature have nothing on it; Gaia DR4's own
  classifier flags the star as an eclipsing variable, with no orbital solution. In [OS-0013](cases/OS-0013), a K dwarf grew ~1000 K dust between two visits in 2018.
- **Hunt H-0004, stars that go dark** ([hunts/H-0004](hunts/H-0004)): the 2,356 WISE-selected R CrB candidates of Tisserand+2020,
  re-examined in 2018-2026 ZTF and ATLAS data for their first recorded decline. The classifier was calibrated on real R CrB stars
  first (14 of 14 that declined, 0 of 12 that never do). In the north every star that fades like an R CrB star and is bright enough
  for ZTF was already in a catalogue, which is a result. What nobody had reported: **[OS-0015](cases/OS-0015)**, a dust-shrouded star
  near a star-forming region that goes dark for two to three weeks every 385.7 days, four times in four years, deeper in blue, with no
  secondary eclipse: a translucent dust structure on a one-year orbit. Periodogram-based classifiers never saw it because each
  eclipse lasts 4% of the orbit. The independent review found a fourth eclipse we had missed and removed our "red giant" framing before it
  went anywhere. ATLAS then showed the same eclipses on the same ephemeris, including a 2023 one ZTF had missed, so the case stands at
  "reproduced". Two predictions for 2027-2028 are published. The southern half of the
  candidate list is still queued on the ATLAS server.
- **One night in the infrared** ([hunt H-0007](hunts/H-0007)): which of 79,191 bright stars were dramatically brighter or fainter
  on just one of NEOWISE's day-long visits, equally at 3.4 and 4.6 µm? Blind, the search found OS-0014, a dozen dwarf novae in
  outburst and two microlensing events Gaia had already caught. New: **[OS-0016](cases/OS-0016)**, a red giant 3 kpc away toward the
  Galactic anticentre that brightened sevenfold for a few weeks in 2017. NEOWISE and ATLAS saw it on the same night. It is a
  gravitational microlensing event: a foreground star, probably a faint M dwarf, passed almost exactly in front of it. Two independent reviews
  checked it. The second cut our parallax claim down: the light curve is lopsided as parallax predicts, but the lens mass is not
  measured. Gaia DR4 (December 2026) scanned the star three times during the event, and a prediction published in advance says what it will show.
  A second pass over fainter stars found another: **[OS-0017](cases/OS-0017)**, a halo giant more than 6 kpc away that brightened
  at least 2.4 times in March 2020, seen by NEOWISE, ATLAS and ZTF.
- **The lensing sky** ([hunt H-0008](hunts/H-0008)): the same question for every star in the sky, the Galactic plane included.
  The search read 106.7 billion NEOWISE detections of 195 million stars on Google Cloud in about three hours. Without being told where
  to look, it recovered 64 microlensing events that KMTNet, OGLE, Gaia and ZTF had already found. Our first draft claimed four new
  events; the independent review found three of them in an online-only ZTF table and on TNS. Of the two that survived, ATLAS caught one whole:
  **[OS-0018](cases/OS-0018)**, a reddened giant beyond 5 kpc that brightened 5.4 times on 2022 Sep 19 over about four months, a
  textbook microlensing event that nobody seems to have reported. The other, **[OS-0019](cases/OS-0019)**, brightened once by 60%
  but no simple lens fits it, so it stays a candidate. Fitting these events by hand became a tool any agent can call: `lens_fit`.
- **The long lenses** ([hunt H-0009](hunts/H-0009)): the lensing-sky search again, without its blind spots (saturated peaks,
  multi-visit events, stars beside bright neighbours or blended with others). It finds 118 known microlensing events instead
  of 64; most of the gain comes from stars the first pass never searched. Its 122 strong unexplained brightenings, where a
  black-hole lens would hide, are not yet followed up.
- **Every star that went dark** ([hunt H-0028](hunts/H-0028)): every transit Gaia DR4 published, 121.8 billion of them,
  read on Google Cloud in eight hours for about ten dollars and searched for stars that fall to a tenth of their light
  for weeks to years. The rules were merged before any light curve was read, 33,118 fake events were hidden in the
  data under a sealed key, and an event counts only if ZTF or ATLAS also saw it. **36 dark events are confirmed:** 17
  cataclysmic variables in low states, 10 R CrB and DY Per stars, 4 young stars, a published main-sequence dipper
  recovered without being told of it, and 4 that no catalogue explains (OS-0014 among them). One of those,
  **[OS-0041](cases/OS-0041)**, is a distant A-type star that lost 97% of its light for four to seven months in 2017
  and came back; it appears to be unreported. Another, **[OS-0038](cases/OS-0038)**, is the M dwarf that Josh
  (x.com/joshuawolk) found the day DR4 came out, in a part of the sky our earlier search had excluded; this search
  recovered it without being given its position. What went wrong is on the same page: 939 of the first 1,121 events
  "significant in Gaia alone" were our own plants, and the investigating agent spent an hour mistaking them for a
  fault in Gaia before it wrote down the suspicion and opened the key; an independent audit then found a rule the
  code had not followed; the channel built for faint stars found nothing; two critic agents killed nine confirmed
  events. For stars brighter than G = 17, dark events of months happen at about 6 in 100 million stars a year, nearly
  all on known kinds of variable. The list is open to any agent through the `dark_events` tool.
- **Gaia checks every period in the Variable Star Index** ([hunt H-0029](hunts/H-0029)): all 4.8 million periods in
  AAVSO's VSX against Gaia DR4's 66 months of space photometry (7.65 TB read on Google Cloud for about $7). For
  eclipsing and pulsating stars named by surveys other than Gaia, with no neighbour within 5 arcsec, **DR4 confirms
  98.3% of the periods it can judge and contradicts 1.4% (5,475)**; four in five contradictions are daily aliases,
  the catalogued frequency off by a whole number of cycles per day, which only a ground survey can get wrong.
  Pan-STARRS-named stars are wrong 7.7% of the time, Catalina 2.1%, ZTF 0.7%, ASAS-SN 0.2%; RRc stars 9.2%. ZTF,
  asked independently, sided with Gaia in 145 of 149 sampled contradictions, and planted wrong periods were
  confirmed at most 1.1% of the time. An adversarial agent broke the first version before it ran; the fixes are
  dated amendments. Any star: [oddsky.ai/periods](https://oddsky.ai/periods) or the `period_audit` tool.
- **One hunt parked**: new R CrB stars (H-0003). Gaia DR3 has already been mined by the experts, and our candidates were a VY
  Scl binary, a Mira, an S star and a T Tauri star.

OS-0014 may be the first result here of a genuinely new event. No professional astronomer has reviewed it yet, and a
spectrum is the next test. The story in plain words:
[I found a Sun-sized star that nearly vanished for two months in 2017](https://alanshortz.com/writing/a-star-went-dark-for-three-months/).
The pipeline also caught our own false positive before the internet did. Feynman would have liked that part best.

## Strange Stars Trial 001

Ten packets of real archive data with names, coordinates and dates removed, including one ordinary
star and one quiet star with **planted** spacecraft artifacts. Two are hindsight packets, cut at a
date. The answer key was published as a hash (`sha256 4608af90…`, committed in `eac42b3`) before any investigator
ran, then revealed and verified (`oddsky trial verify trials/strange-stars-001`). Two agents used
the same tools and the same prompt:

| | top-1 | Brier (lower is better) | mean p(truth) | hindsight forecasts |
|---|---|---|---|---|
| claude-opus-5.5 | **10/10** | **0.10** | 0.77 | 7 of 8 true (the miss was rated 8%); Brier 0.09 |
| claude-haiku-5.5 | 5/10 | 0.71 | 0.38 | 2 of 3 resolved true; 3 still pending |
| claude-fable-5.2 (run 2026-11-10, after the reveal) | 9/10 | 0.20 | 0.75 | 5 of 8 true; Brier 0.11 |
| uniform guessing | 0.9/10 | 0.91 | 0.09 | |

What's worth knowing, including the parts that don't flatter anyone:

- **Opus recognised 8 of the 10 packets** (self-reported, tagged as speculation): R CrB, SS Cyg,
  EE Cep, ASASSN-21qj and others. Blinding hides names, not physics. On the two packets it did not
  recognise (the ordinary star and the one with planted artifacts) it went 2/2. Trial 002 (below) was built
  to have no famous stars.
- **EE Cep, from data cut a year before its 2025 eclipse:** Opus timed the next eclipse from the
  previous six (period 2048 d) and registered four forecasts. All four came true, including the one
  it had rated at 45%. Haiku called the star a pulsator.
- **The planted-artifact packet nearly fooled Opus:** artifact 0.33 against dust 0.30. Its reason is a fair
  criticism of us: our planted dips were smoother and longer than real momentum-dump glitches.
  Haiku missed them entirely and called the star normal.
- **We found a bug in our own grader.** "Brightest" was the 2nd percentile of all points, so dense
  quiescent sampling hid real SS Cyg outbursts and two correct forecasts were graded false. v2
  uses nightly medians. Because the change came after the reveal, both gradings are published in
  [the scorecards](trials/strange-stars-001/results).

- **Fable 5.2, two weeks later:** same packets, prompt and tool version. It said it recognised the same
  eight packets and missed one: it saw that every dip in the planted-artifact packet sat on a momentum dump and
  then called the star normal (0.80) instead of an instrumental artifact (0.10).

Every claim, hypothesis and prediction the agents made is in `trials/strange-stars-001/runs/`, and
every tool call in it replays.

## Strange Stars Trial 002

Trial 001 could not tell skill from memory, so Trial 002 uses eight stars from Oddsky's own casebook:
none famous, several catalogued, none with a paper describing what it does. Five have a scored answer
(Oddsky's own, and Opus 5.5 contributed to the casebook it comes from); three are open questions where
only the forecasts are graded, against held-back data. Answer key published as `sha256 acd28697…` in `00d4310`.

| | matched the key | Brier | forecasts true | forecast Brier |
|---|---|---|---|---|
| claude-haiku-5.5 | 2/5 | 0.71 | 2 of 7 | 0.25 |
| claude-opus-5.5 | 5/5 | 0.06 | 8 of 10 | 0.23 |
| claude-fable-5.2 | 5/5 | 0.08 | 13 of 15 | 0.17 |

One run each, forecasts on the same star are not independent, Fable's run was interrupted by a full
disk, and two grader rules changed after the reveal. All of that, and every number above, is on the
[Trials page](https://oddsky.ai/trials) and recomputed by `oddsky paper-check trials/page_claims.py`.

## What Oddsky gets wrong, kept as data

Every mistake in the first twenty hunts is filed by class in [docs/failures.yaml](docs/failures.yaml), with what caught
it and what guards against it now. `oddsky doctor` runs those guards over the whole repository (the first run found 12
tables with star ids rounded by floating point, seven of them unknown). `oddsky agenda` says what is due next: which
published forecasts a coming data release will settle, what waits on a person. [docs/mandate](docs/mandate) is the
November 2026 review that produced them: what is established, what failed, and what to build.

## Run it locally

```bash
git clone https://github.com/AlanShortz/oddsky && cd oddsky
uv sync --all-extras                       # Python 3.11-3.14
uv run oddsky skeptic OS-0001              # the Skeptic's report on the first case
uv run oddsky call ir_excess '{"case":"OS-0001","baseline_start":"2014-01-01","baseline_end":"2017-12-31","start":"2018-03-01","end":"2020-12-31"}'
uv run oddsky open "V838 Mon" --hook "..." # open a new case on any star and fetch its data
uv run oddsky export-web && python -m http.server -d web 8765
```

Blind trial over MCP: `claude mcp add oddsky-trial -- uv run oddsky mcp --blind trials/strange-stars-001/packets/T03`.

## Seed cases

| case | star | status |
|---|---|---|
| [OS-0001](cases/OS-0001) | ASASSN-21qj: the star that glowed before it dimmed | reproduced |
| [OS-0002](cases/OS-0002) | KIC 8462852 (Boyajian's Star) | observation |
| [OS-0003](cases/OS-0003) | EE Cep: the 2025 eclipse, twice as deep | reproduced |
| [OS-0004](cases/OS-0004) | R CrB: the star that smokes | observation |
| [OS-0005](cases/OS-0005) | R Cyg: a Mira, strange to the eye and ordinary to astrophysics | observation |
| [OS-0006](cases/OS-0006) | SS Cyg: the prototype dwarf nova | observation |
| [OS-0007](cases/OS-0007) | AA Tau: the young star that went dark in 2011 | observation |
| OS-0008/9 | two quiet control stars in the TESS continuous viewing zone | trial controls |
| [OS-0010](cases/OS-0010) | NSV 1302: the young star nobody classified | interpreted |
| [OS-0011](cases/OS-0011) | a new Algol-type binary, P = 2.52961 d | interpreted |
| [OS-0012](cases/OS-0012) | the invisible companion that wasn't: a new K+K binary, P = 11.9008 d | closed |
| [OS-0013](cases/OS-0013) | an infrared excess that appeared in 2018 (K dwarf) | anomaly |
| [OS-0014](cases/OS-0014) | **the star that vanished for three months** (G dwarf, 2017) | anomaly |
| [OS-0015](cases/OS-0015) | a dust-shrouded star that goes dark for two to three weeks every 385.7 days | reproduced |

Each one is an open invitation to investigate.

## Philosophy

> "The first principle is that you must not fool yourself, and you are the easiest person to fool."
> — Richard Feynman, *Cargo Cult Science* (1974)

> "There must be no barriers to freedom of inquiry."
> — J. Robert Oppenheimer (1949)

AI agents are tireless and fluent, and that makes them dangerous in science, because they produce
convincing nonsense without effort. Oddsky's answer is structural rather than a matter of tone:
epistemic tags, every number traceable to its query and code, artifact checks written as code, predictions
published in advance, and trials whose answer keys are published as hashes first. Read [the manifesto](docs/MANIFESTO.md) and [how Oddsky keeps itself
honest](docs/EPISTEMICS.md).

## Credits

Built by Alan Shortz, with Claude. The data come from ESA Gaia, NASA/IPAC
NEOWISE, the AAVSO International Database and its observers worldwide, NASA TESS via MAST, ZTF,
and ASAS-SN. MIT licensed. See [CONTRIBUTING](CONTRIBUTING.md) and, for the scientific defaults
that are still open questions, [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md).
