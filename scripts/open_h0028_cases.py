"""Open cases for four events of hunt H-0028 (every star that went dark in Gaia DR4): the three confirmed events that
no catalogue explains and the published main-sequence dipper the search recovered without being told of it.

Gaia context, NEOWISE and ZTF come from the archives. The Gaia DR4 per-transit G photometry is written from the
hunt's own copy of the bulk file rows (ESA's DataLink did not answer on the day): G only, magnitudes from the flux
with the zero point measured in that sky region's file.

    python scripts/open_h0028_cases.py LIGHTCURVE_DIR [ATLAS_DIR]   # region=<R>.parquet files of the whole-sky run;
                                                                     # ATLAS_DIR holds the hunt's raw ATLAS replies
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from oddsky import skeptic
from oddsky.data import atlas
from oddsky.data.provenance import Provenance
from oddsky.fetch import fetch, open_case

ZP = 25.6237   # G zero point of the DR4 bulk files (median of g_mag + 2.5 log10 g_flux; the same in every region read)
TARGETS = [
    dict(gaia="420785642573832576", region="02322", ra=2.62979665, dec=56.29510554,
         title="An M dwarf in Cassiopeia fell to 6% of its light in autumn 2019: found by Josh, recovered blind by H-0028",
         hook="Found on 2 December 2026 by Josh (x.com/joshuawolk) in Gaia DR4, the day the data came out. Gaia has the star at "
              "14-23% on MJD 58760, 6-13% on MJD 58777 and back to 75% by the last DR4 transit; ZTF saw it 3 mag down. No "
              "catalogue has a class for it. Oddsky's whole-sky search (H-0028) recovered it without being given its position."),
    dict(gaia="4510405299420128128", region=None, ra=None, dec=None,
         title="A faint blue star in Hercules that drops by 3.5 mag for months, catalogued as an RR Lyrae star it cannot be",
         hook="Hunt H-0028: Gaia DR4 has it at 3% of normal from August 2019 with no return before the data end; ZTF follows the "
              "fade down. Its parallax makes it a dwarf of absolute G about 7, bluer than the main sequence: it looks like a "
              "cataclysmic variable with deep low states that no catalogue lists as one."),
    dict(gaia="2082534881979041280", region=None, ra=None, dec=None,
         title="A K dwarf in Cygnus that lost 98% of its light for about 100 days in 2018: a published dipper, recovered blind",
         hook="Hunt H-0028 found it in Gaia DR4 (2% of normal at five transits, early 2018) and ZTF confirms it. It is in "
              "Tzanidakis et al. 2025 (ApJ 991, 118), a ZTF search for main-sequence dippers; Gaia's classifier calls it an "
              "eclipsing binary and VSX an uncertain R CrB star. For Oddsky it is an unplanned third control."),
    dict(gaia="1833311158287283584", atlas="1833311158287283584_2737.955.txt",
         title="An A-type star in Vulpecula lost 97% of its light for four to seven months in 2017 and came back: apparently unreported",
         hook="Hunt H-0028: steady to a few per cent in 85 Gaia DR4 transits, missing from Gaia's scans from February 2017, at "
              "2.7% of normal on 1 July 2017, then a slow climb (56%, 65%) to normal by March 2018. ATLAS saw the same in both of its "
              "filters. No infrared excess; nothing in SIMBAD, VSX, the Gaia alerts or ADS. The critic's reading: one passage of "
              "something large and dusty in front of a distant A or F star."),
]


def main(lc_dir: str, atlas_dir: str | None = None) -> None:
    cat = pd.read_csv("hunts/H-0028/work/catalogue.csv").set_index("source_id")
    for t in TARGETS:
        sid = int(t["gaia"])
        row = cat.loc[sid]
        ra, dec, region = float(row.ra), float(row.dec), str(row.region)
        store = open_case(f"Gaia DR4 {sid}", title=t["title"], hook=t["hook"], ra=ra, dec=dec, hunt="H-0028")
        print(sid, store.path.name, flush=True)
        if (store.data / "gaia_epoch.parquet").exists():      # opened on an earlier run
            continue
        print(fetch(store, ["gaia", "neowise", "ztf"]), flush=True)
        lc = pd.read_parquet(Path(lc_dir) / f"region={region}.parquet")
        a = lc[(lc.source_id == sid) & np.isfinite(lc.g_flux) & (lc.g_flux > 0)].sort_values("g_obs_time")
        df = pd.DataFrame(dict(t_mjd=a.g_obs_time + 55197.0, mag=ZP - 2.5 * np.log10(a.g_flux), err=1.0857 * a.g_flux_error / a.g_flux,
                               band="G", survey="GAIA", flag="", camera=a.transit_id.astype(str)))
        store.write_series("gaia_epoch", df)
        prov = store.provenance()
        p = Provenance(archive="Gaia DR4 epoch photometry, bulk files (cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry)",
                       query={"source_id": str(sid), "region": region, "via": "hunts/H-0028 whole-sky run"})
        p.rows_raw = p.rows_kept = int(len(df))
        p.notes += ["G band only; magnitude = 25.6237 - 2.5 log10(g_flux)", "times are g_obs_time + 55197.0 (BJD TCB as MJD)"]
        prov["gaia_epoch"] = p.model_dump()
        if t.get("atlas") and atlas_dir:      # the hunt's ATLAS forced photometry, as the server sent it
            txt = Path(atlas_dir) / t["atlas"]
            raw = atlas.parse(txt.read_text())
            adf = atlas.to_series(raw, chi_max=10.0)
            store.write_series("atlas", adf)
            p = Provenance(archive="ATLAS forced photometry (fallingstar-data.com), reduced images", query={"ra": ra, "dec": dec, "use_reduced": True})
            p.rows_raw, p.rows_kept = len(raw), int((adf.flag == "").sum())
            p.notes += ["reused the reply fetched for hunt H-0028", "a G = 18.2 star 1.25 arcsec away is inside the ATLAS beam: the "
                        "flux never falls below about 10% of normal"]
            prov["atlas"] = p.model_dump()
        store.write_provenance(prov)
        print(skeptic.run(store)["summary"], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
