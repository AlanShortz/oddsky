# Acknowledgment texts requested by the projects whose data the OS-0014 note uses

The Research Note has a word limit that counts acknowledgments, so it names the projects and points here. These are
the texts each project asks for, copied from its own page on 2026-12-02.

## Gaia (ESA)

> This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia),
> processed by the Gaia Data Processing and Analysis Consortium (DPAC,
> https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national
> institutions, in particular the institutions participating in the Gaia Multilateral Agreement.

Also: "The Gaia data are open and free to use, provided credit is given to 'ESA/Gaia/DPAC'."

### ATLAS forced photometry — https://fallingstar-data.com/forcedphot/

The page says to cite Tonry et al. (2018); for transient science also Smith et al. (2020); for variable-object
science Heinze et al. (2018); "This web service can be cited as Shingles et al. (2021)." Then, verbatim:

> This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project. The Asteroid
> Terrestrial-impact Last Alert System (ATLAS) project is primarily funded to search for near earth asteroids through
> NASA grants NN12AR55G, 80NSSC18K0284, and 80NSSC18K1575; byproducts of the NEO search include images and catalogs
> from the survey area. This work was partially funded by Kepler/K2 grant J1944/80NSSC19K0112 and HST GO-15889, and
> STFC grants ST/T000198/1 and ST/S006109/1. The ATLAS science products have been made possible through the
> contributions of the University of Hawaii Institute for Astronomy, the Queen's University Belfast, the Space
> Telescope Science Institute, the South African Astronomical Observatory, and The Millennium Institute of
> Astrophysics (MAS), Chile.

Companion references, verified on ADS:
- Smith, K. W., Smartt, S. J., Young, D. R., et al. 2020, PASP, 132, 085002 (2020PASP..132h5002S)
- Heinze, A. N., Tonry, J. L., Denneau, L., et al. 2018, AJ, 156, 241 (2018AJ....156..241H) — the one that applies
  to a variable star

### SkyMapper DR4 — https://skymapper.anu.edu.au/how-to-cite/

"For DR4, we ask authors to cite the DR4 paper (Onken et al. 2024, PASA, 41, 61) and the DOI for the DR4 release:
10.25914/5M47-S621". Required paragraph, verbatim:

> The national facility capability for SkyMapper has been funded through ARC LIEF grant LE130100104 from the
> Australian Research Council, awarded to the University of Sydney, the Australian National University, Swinburne
> University of Technology, the University of Queensland, the University of Western Australia, the University of
> Melbourne, Curtin University of Technology, Monash University and the Australian Astronomical Observatory.
> SkyMapper is owned and operated by The Australian National University's Research School of Astronomy and
> Astrophysics. The survey data were processed and provided by the SkyMapper Team at ANU. The SkyMapper node of the
> All-Sky Virtual Observatory (ASVO) is hosted at the National Computational Infrastructure (NCI). Development and
> support of the SkyMapper node of the ASVO has been funded in part by Astronomy Australia Limited (AAL) and the
> Australian Government through the Commonwealth's Education Investment Fund (EIF) and National Collaborative
> Research Infrastructure Strategy (NCRIS), particularly the National eResearch Collaboration Tools and Resources
> (NeCTAR) and the Australian National Data Service Projects (ANDS).

### ASAS-SN — https://asas-sn.osu.edu/ (Sky Patrol v1)

The page asks for citations, not an acknowledgement sentence: "When using ASAS-SN light curves in publications cite
Shappee et al. (2014) and Kochanek et al. (2017). If using the machine learning saturated star photometry please
also cite Winecki and Kochanek (2024)." The footer of https://asas-sn.osu.edu/photometry names the funders ("Making
ASAS-SN light curves public is primarily funded by grants GBMF5490 and GBMF10501"; "ASAS-SN is funded in part by the
Alfred P. Sloan Foundation under grant G202114192") without asking for them to be quoted.
Sky Patrol V2 (http://asas-sn.ifa.hawaii.edu/documentation/additional.html): Citation section reads "Paper in
progress."; the web interface itself is JavaScript-only and could not be read. No further acknowledgement wording for V2 was found; the note cites Hart et al. 2023 for it.

### NEOWISE / IRSA

NEOWISE (https://irsa.ipac.caltech.edu/data/WISE/docs/release/NEOWISE/), verbatim:

> This publication makes use of data products from the Near-Earth Object Wide-field Infrared Survey Explorer
> (NEOWISE), which is a joint project of the Jet Propulsion Laboratory/California Institute of Technology and the
> University of California, Los Angeles. NEOWISE is funded by the National Aeronautics and Space Administration.

IRSA (https://irsa.ipac.caltech.edu/ack.html) asks for three things: the facility keyword "IRSA" (plus the mission,
e.g. `\facility{IRSA, NEOWISE}`) in AAS journals; the sentence

> This research has made use of the NASA/IPAC Infrared Science Archive, which is funded by the National Aeronautics
> and Space Administration and operated by the California Institute of Technology.

and the dataset DOI plus its canonical paper: "each data set has its own Digital Object Identifier (DOI) ... Please
include both of those things in your paper."

Dataset DOI verified: NEOWISE-R Single Exposure (L1b) Source Table, NEOWISE Team, IPAC, 2020,
doi:10.26131/IRSA144 (https://www.ipac.caltech.edu/doi/irsa/10.26131/IRSA144). That is the right DOI only if the
note's W1/W2 photometry came from the single-exposure source table; a different NEOWISE/unWISE product has a
different DOI. Canonical paper: Mainzer et al. 2014 (section 6); the WISE paper IRSA lists alongside is
Wright, E. L., Eisenhardt, P. R. M., Mainzer, A. K., et al. 2010, AJ, 140, 1868 (2010AJ....140.1868W, verified).

### TESS / MAST — https://archive.stsci.edu/publishing/mission-acknowledgements

"The acknowledgement text for the Transiting Exoplanet Survey Satellite should be similar to the following":

> This paper includes data collected with the TESS mission, obtained from the MAST data archive at the Space
> Telescope Science Institute (STScI). Funding for US Institutions for the TESS mission is provided by the NASA
> Explorer Program. STScI is operated by the Association of Universities for Research in Astronomy, Inc., under NASA
> contract NAS5–26555.

MAST also asks for a dataset DOI for the specific observations (https://archive.stsci.edu/publishing/doi), in the
form `\dataset[https://doi.org/10.17909/######]{https://doi.org/10.17909/######}`. That DOI is generated per
dataset from the MAST portal, so it has to be created for the sectors/products the note used; none was looked up.

### DASCH — https://dasch.cfa.harvard.edu/citing/

Suggested text, verbatim:

> This work has made use of data provided by Digital Access to a Sky Century @ Harvard (DASCH), which has been
> partially supported by NSF grants AST-0407380, AST-0909073, and AST-1313370. Work on DASCH Data Release 7 received
> support from the Smithsonian American Women's History Initiative Pool.

"The principal DASCH citation is Grindlay et al. (2012)" (2012IAUS..285...29G). The page lists Simcoe et al. 2006
(2006SPIE.6312E..17S), Laycock et al. 2010 (2010AJ....140.1062L) and Tang et al. 2013 (2013PASP..125..857T) as
optional additional citations; Grindlay et al. 2009 is not on the page's list. "There is not yet a publication
describing Data Release 7." If `daschlab` was used, cite its version DOI from `daschlab.get_version_doi()`.

### ASAS-SN Photometry Database — https://asas-sn.osu.edu/photometry

"When using ASAS-SN light curves in publications cite: Shappee et al. (2014) and The ASAS-SN Catalog of Variable Stars
III: Jayasinghe et al. (2019b)". This is the product the note's light curve comes from.
