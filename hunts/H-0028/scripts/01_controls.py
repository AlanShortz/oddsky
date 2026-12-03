"""H-0028 step 1: the named controls of section 5.4, built before the 1% slice is searched. Reads no DR4 light curve.

(a) Gaia Science Alerts (http://gsaweb.ast.cam.ac.uk/alerts/alerts.csv, public) published before 20 January 2020 whose
    alert magnitude is at least 1.5 mag fainter than the historic magnitude. Gaia's own alert stream saw these fade in
    its first-look photometry; DR4 is the reprocessed version of the same transits, so they test this search against
    the alert pipeline, not against an independent telescope.
(b) The stars named from memory in the prediction document, with no coordinates added here: they are resolved and
    judged testable or not (an outside light curve at 25% or less for 7 days inside the DR4 window) at gate (b).

    python hunts/H-0028/scripts/01_controls.py /path/to/alerts.csv
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
LAST = "2020-01-20"
MIN_FADE = 1.5
MEMORY = {
    "occultation or dipper": ["Gaia17bpp", "TYC 2505-672-1", "KH 15D", "RW Aur", "AA Tau", "V409 Tau",
                              "ASASSN-V J213939.3-702817.4", "ASASSN-V J060000.76-310027.83", "EPIC 204376071", "V1400 Cen",
                              "PDS 110", "KIC 8462852", "VVV-WIT-08", "ASASSN-21qj"],
    "R CrB": ["V854 Cen", "RY Sgr", "S Aps", "U Aqr", "Z UMi", "ES Aql", "SV Sge", "UW Cen", "V CrA", "WX CrA"],
    "cataclysmic variable": ["AM Her", "MV Lyr", "KR Aur", "TT Ari", "V794 Aql", "BZ Cam", "DW UMa", "LX Ser", "VY Scl"],
}


def main(path: str) -> None:
    raw = Path(path).read_bytes()
    df = pd.read_csv(path, skipinitialspace=True)
    df.columns = [c.strip().lstrip("#") for c in df.columns]
    df["fade"] = df.AlertMag - df.HistoricMag
    sel = df[(df.Published < LAST) & (df.fade >= MIN_FADE)].copy()
    sel = sel.sort_values("Date")[["Name", "Date", "RaDeg", "DecDeg", "AlertMag", "HistoricMag", "fade", "Class", "Published", "Comment"]]
    sel.to_csv(HUNT / "work" / "controls_gsa.csv", index=False)
    rows = [dict(name=n, kind=k) for k, names in MEMORY.items() for n in names]
    pd.DataFrame(rows).to_csv(HUNT / "work" / "controls_memory.csv", index=False)
    print(f"alerts in file: {len(df)}; published before {LAST}: {(df.Published < LAST).sum()}; "
          f"of those with a historic magnitude: {(df.Published < LAST)[df.HistoricMag.notna()].sum()}; "
          f"fainter by {MIN_FADE} mag or more: {len(sel)}")
    print("by class:", sel.Class.value_counts().head(8).to_dict())
    print("sha256 of alerts.csv as fetched:", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main(sys.argv[1])
