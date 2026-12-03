# Submission record

**Not submitted.** Ready as of 2026-12-02; the submission itself is Alan's to make.

- Text: `../RNAAS_OS-0014_draft.md` at sha256 `4b11cda4f23f005cef115389118ce62ccb0f5b1f6114389eb7fa4892a945b5da` (its first
  line reads "DRAFT v3, not submitted"; the line is part of the hashed text the referee signed, so leave it as it is).
- Checks: `uv run oddsky paper-check docs/papers/rnaas_os0014/claims.py --final` (107 statements recomputed, 8 external,
  0 failures) and the referee's SUBMIT verdict bound to that hash (`reviews/referee.md`, "Re-check of v3").
- Words by the journal's rule (https://journals.aas.org/research-note-preparation-guidelines: 1,500 including title,
  headers, caption, acknowledgments and references, 150 of them reserved for the abstract): abstract 147; the rest 1,334.
- Files to upload: `Shortz_OS-0014_occultation_RNAAS.docx`, `figure1.pdf`, `dbf_figure1.csv` (data behind Figure 1).
- Form answers, as for AAS83275: ethics statement; AI use Yes (the wording in the Acknowledgments); IPAC data Yes (DOIs
  in the Acknowledgments); MAST data No (the TESS sentence was cut for length); data behind the figure Yes; funded No.

## Before pressing submit

1. Read the note. The Acknowledgments say "I reviewed the analysis and the text"; only the author can make that true.
2. Look for the Gaia DR4 release paper (Gaia Collaboration, Brown, Vallenari et al. 2026) on ADS or arXiv. On
   2 December ESA listed it as "submitted" with no journal reference; update the reference if one exists. Changing the
   text changes the hash: re-run the referee step.
3. The referee's open limits: the 12 km/s bound has had no check outside this project; the Gaia DR4 variability tables
   were not queried (the archive refused queries on release day); the cause of the Sky Patrol V2.0 disagreement is
   unknown. If Kenworthy or anyone at ASAS-SN answers first, their reply may change the note.
4. Recommended by the referee, not applied because they change the signed text: "that speed" in Interpretation could
   read "12 km s⁻¹"; "and" before "the Gaia DR4 epoch radial velocities"; a double space after "30 yr".
