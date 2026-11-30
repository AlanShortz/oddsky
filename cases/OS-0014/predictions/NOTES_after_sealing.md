# Notes written after `dr4_occultation.md` was sealed

The sealed file is not edited. Corrections and things learned later go here, dated.

## 2026-11-29, evening

1. **A sentence in the sealed forecast rests on a test that is now known to be void.** It says that of thirty other stars
   with the same catalogue signature, "ASAS-SN shows no deep dimming for any of the 28 it covers". The ASAS-SN service
   used for that check (the current Sky Patrol) shows OS-0014 itself at a steady V = 12.53 through its occultation
   (`hunts/H-0024/README.md`). Those 28 stars are untested, not cleared. The forecast's outcomes and probabilities do not
   depend on that sentence.
2. **Two ASAS-SN products disagree about this star.** The case's ASAS-SN data (older service, camera bf, fetched 27
   October 2026) record 17 non-detections during the event. The current service (camera bh) reports the star at normal
   brightness at the same exposure times. ATLAS, SkyMapper, NEOWISE and Gaia's transit counts support the event. The
   cause of the disagreement is not known. Anyone checking this star on Sky Patrol today will see a flat line.
3. **The cross-match failure looks unusual, not general.** 5,283 long-period variables with G ranges above 3 mag are not
   short of transits, and 143 deep variables kept their deep transits in DR3 light curves (hunts H-0024 and H-0026). So
   outcome B, if it happens, would show that Gaia lost this star, not that Gaia loses stars that fade.
4. **Graded with** `scripts/dr4_absence.py` (hunt H-0026), which writes a draft grade and never this directory's sealed file.
