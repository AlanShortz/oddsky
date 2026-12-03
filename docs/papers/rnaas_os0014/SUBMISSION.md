# Submission record

- **Submitted to Research Notes of the AAS on 2026-12-02** (23:45 site time), manuscript number **AAS84426**
  (aas.msubmit.net, account Alan Shortz, corridor "Stars and Stellar Physics"), on Alan's instruction, through his
  signed-in browser session. The merged PDF the journal built is `AAS84426_merged_as_submitted.pdf`.
- Form answers: ethics statement agreed; AI use Yes ("Claude AI models (Anthropic; Claude Fable 5.2), operated through
  the open-source Oddsky tooling ... under my direction, were used for data retrieval and analysis, figure preparation
  and a first draft of the text. The analysis was then checked in a separate AI review step (Claude Fable 5.2) and,
  for one calculation, independently with OpenAI GPT-6.2. I reviewed the analysis and the text and take full
  responsibility for the content."); MAST data No; IPAC data Yes; data behind the figure Yes; funded No; UAT concepts
  Occultation, Circumstellar dust, Circumstellar disks, Variable stars, Time domain astronomy, G dwarf stars.
- `dbf_figure1.csv` as uploaded labels the ASAS-SN series "Photometry Database" (it said "first Sky Patrol" until the
  day of submission); the server's copy was downloaded and matches the file here.

- Text as submitted: `../RNAAS_OS-0014_draft.md` at commit `03c7090`, sha256 `d9020bfc1e95b5fc0a2c8723bb00af51d6cf7bee1966e41cb051d6be1b148ce1`.
  On 3 December the file gained a header saying it was submitted and an embedded copy of Figure 1, so that the page
  shows the light curve on GitHub; the abstract, body, caption, acknowledgments and references are unchanged The
  figure and its caption were then moved up to follow the abstract, where a reader on GitHub sees them first; in the
  submitted manuscript they come after the text (now sha256
  `4b34df22efe4c3d6828d7ef4e9146db7ec69b1aff239ee7d61153ce3e503275b`, referee's "Re-check after submission" entries).
  The Word file here is the one uploaded and is not rebuilt from the reordered page.
- Text at submission: `../RNAAS_OS-0014_draft.md` at sha256 `d9020bfc1e95b5fc0a2c8723bb00af51d6cf7bee1966e41cb051d6be1b148ce1` (its first
  line reads "DRAFT v8, not submitted"; the line is part of the hashed text the referee signed, so leave it as it is).
- Checks: `uv run oddsky paper-check docs/papers/rnaas_os0014/claims.py --final` (114 statements recomputed, 7 external,
  0 failures) and the referee's SUBMIT verdict bound to that hash (`reviews/referee.md`, "Re-check of v8").
- Words by the journal's rule (https://journals.aas.org/research-note-preparation-guidelines: 1,500 including title,
  headers, caption, acknowledgments and references, 150 of them reserved for the abstract): abstract 147; the rest 1,334.
- Files to upload: `Shortz_OS-0014_occultation_RNAAS.docx`, `figure1.pdf`, `dbf_figure1.csv` (data behind Figure 1).
- Form answers, as for AAS83275: ethics statement; AI use Yes (the wording in the Acknowledgments); IPAC data Yes (DOIs
  in the Acknowledgments); MAST data No (the TESS sentence was cut for length); data behind the figure Yes; funded No.

## Notes made before submission (kept for the record)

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
