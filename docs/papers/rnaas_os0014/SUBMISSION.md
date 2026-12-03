# Submission record

**Not submitted.** Ready as of 2026-12-02; the submission itself is Alan's to make.

- Text: `../RNAAS_OS-0014_draft.md` at sha256 `d9020bfc1e95b5fc0a2c8723bb00af51d6cf7bee1966e41cb051d6be1b148ce1` (its first
  line reads "DRAFT v8, not submitted"; the line is part of the hashed text the referee signed, so leave it as it is).
- Checks: `uv run oddsky paper-check docs/papers/rnaas_os0014/claims.py --final` (114 statements recomputed, 7 external,
  0 failures) and the referee's SUBMIT verdict bound to that hash (`reviews/referee.md`, "Re-check of v8").
- Words by the journal's rule (https://journals.aas.org/research-note-preparation-guidelines: 1,500 including title,
  headers, caption, acknowledgments and references, 150 of them reserved for the abstract): abstract 147; the rest 1,334.
- Files to upload: `Shortz_OS-0014_occultation_RNAAS.docx`, `figure1.pdf`, `dbf_figure1.csv` (data behind Figure 1).
- Form answers, as for AAS83275: ethics statement; AI use Yes (the wording in the Acknowledgments); IPAC data Yes (DOIs
  in the Acknowledgments); MAST data No (the TESS sentence was cut for length); data behind the figure Yes; funded No.

## Before pressing submit

1. Read the note. The Acknowledgments say "I reviewed the analysis and the text"; only the author can make that true.
2. The Gaia DR4 release paper (Gaia Collaboration, Brown, Vallenari et al. 2026, "Gaia Data Release 4: content and
   properties") had no ADS or arXiv record on the evening of 2 December: ESA's DR4 papers page links it only to a
   SharePoint folder. Look again on the day of submission and update the reference if one exists. Changing the text
   changes the hash: re-run the referee step.
3. What was checked after the first sign-off, and what is still open. The speed limit from the two Gaia ingress
   transits was re-derived for any shape of occulter (`checks/speed_bound.py`) and derived blind by a model from another
   lab (`reviews/outside_check_gpt-6.2.md`): both agree on 12 to 13 km/s, and both point out it is a relative speed.
   Gaia DR4 epoch radial velocities (`checks/epoch_rv.py`) then showed the star is probably a close binary, so the note
   no longer gives the occulter a minimum speed or size unless the star is single. Gaia DR4's own tables were then queried
   (`cases/OS-0014/predictions/dr4/TABLES_2026-12-02.md`): it flags the star as an eclipsing variable and lists no
   orbital solution, and the note says so. Still open: no person has checked any of it; the cause of the Sky Patrol V2.0 disagreement is unknown. A reply from Kenworthy or from ASAS-SN could
   change the note.
4. RNAAS changed its policy on 29 October 2026 against notes describing single candidates found non-systematically.
   This one came from a systematic search and says so in its first paragraph; an editor may still ask.
