# H-0027 cost

Cap: $100 in Google Cloud project `oddsky-sky-br3c3`.

**Estimate, written 2026-11-29 before any job: $0.** Nothing in this hunt runs photometry on images. The work is
table arithmetic on published artificial-star catalogues (about half a million rows), neighbour counts on star
catalogues of ten fields (a few million rows), 76 small completeness cubes, and maximum-likelihood fits with a handful
of parameters: minutes of plain Python on a laptop. Downloads are free (VizieR, MAST): about 9 GB of PHAT brick
catalogues pass through the disk one at a time and are deleted after a box is cut out; about 1.6 GB stays in
`~/oddsky-runs/h0027`.

A paid job would be justified only for the thing this hunt cannot do locally: running new artificial stars (DOLPHOT on
Hubble images) to test a prediction on a field that has none. That is not planned here. If it were, one ACS field with
50,000 artificial stars is of order 200 core-hours, about $10 on spot instances; it would be estimated here before it
was started.

**Spent: $0.** No cloud resource was created and no gcloud command was run (checked at the end of the hunt, 2026-11-29).
Downloads in the end: about 9 GB of PHAT brick catalogues (five files, deleted after the boxes were cut), 0.7 GB kept.
