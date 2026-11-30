"""The named positive controls of the preregistration: where they are, whether the run could see them, what it said.

    uv run --with astropy-healpix python hunts/H-0025/scripts/05_controls.py resolve   # SIMBAD -> work/controls_targets.csv
    (run infra/gcp/neowise_fade_job.py on the listed pixels with --keep-near; see the README)
    uv run python hunts/H-0025/scripts/05_controls.py report RUN_DIR                    # -> work/controls.csv

A name Sesame does not resolve is recorded as unresolved; nothing is assumed about it.
"""
import glob
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
NAMES = {
    "occultation": ["Gaia DR3 6733428488637673984", "ASASSN-21co", "ASASSN-V J060000.76-310027.83",
                    "ASASSN-V J213939.3-702817.4", "ASASSN-V J192114.84+624950.8", "ASASSN-21js", "ASASSN-21qj",
                    "ASASSN-24fw", "Gaia21bcv", "Gaia17bpp", "Gaia20cdd", "Gaia20fgk", "TYC 2505-672-1", "EE Cep",
                    "VVV-WIT-08", "EPIC 204376071", "PDS 110", "V1400 Cen", "KIC 8462852", "eps Aur"],
    "rcb": ["R CrB", "Z UMi", "U Aqr", "S Aps", "V854 Cen", "RY Sgr", "W Men", "HV 5637", "HV 12842", "ES Aql", "SV Sge"],
}


# Names Sesame does not know. The ASAS-SN names carry their own coordinates; the Gaia alerts are looked up under the
# Gaia DR3 ids given in docs/mandate/digests/hunts_01_09.md (hunt H-0005).
ALIAS = {"Gaia20cdd": "Gaia DR3 1624711296862985472", "Gaia20fgk": "Gaia DR3 523457286761045120"}
FROM_NAME = {"ASASSN-V J060000.76-310027.83": "06h00m00.76s -31d00m27.83s",
             "ASASSN-V J213939.3-702817.4": "21h39m39.3s -70d28m17.4s"}


def resolve():
    import urllib.parse

    import astropy.units as u
    import httpx
    from astropy.coordinates import SkyCoord
    from astropy_healpix import HEALPix

    def sesame(name):
        """CDS Sesame at the CfA mirror (SIMBAD's own TAP was down at both sites on 2026-11-29)."""
        url = "https://vizier.cfa.harvard.edu/viz-bin/nph-sesame/-oI/SNV?" + urllib.parse.quote(name)
        r = httpx.get(url, timeout=60, headers={"User-Agent": "astro-research-script"})
        r.raise_for_status()
        if "#=" not in r.text:
            raise RuntimeError("Sesame did not answer in its own format")
        pos = [ln for ln in r.text.splitlines() if ln.startswith("%J ")]
        if not pos:
            return None
        ra, dec = pos[0].split()[1:3]
        typ = [ln.split(None, 1)[1].strip() for ln in r.text.splitlines() if ln.startswith("%C.0")]
        return {"ra": float(ra), "dec": float(dec), "otype": typ[0] if typ else "", "main_id": name}

    hp = HEALPix(nside=32, order="nested")
    rows = []
    for kind, names in NAMES.items():
        for name in names:
            try:
                if name in FROM_NAME:
                    c0 = SkyCoord(FROM_NAME[name])
                    obj, status = {"ra": c0.ra.deg, "dec": c0.dec.deg, "otype": "", "main_id": name}, "from_name"
                else:
                    obj = sesame(ALIAS.get(name, name))
                    status = "ok" if obj else "unresolved"
            except Exception as e:  # noqa: BLE001
                obj, status = None, f"unavailable: {type(e).__name__}"
            row = {"name": name, "kind": kind, "simbad": status}
            if obj:
                c = SkyCoord(float(obj["ra"]) * u.deg, float(obj["dec"]) * u.deg)
                row.update(ra=c.ra.deg, dec=c.dec.deg, b=round(float(c.galactic.b.deg), 2),
                           pixel=int(hp.lonlat_to_healpix(c.ra, c.dec)), main_id=obj.get("main_id"), otype=obj.get("otype"))
            rows.append(row)
            print(row, flush=True)
    t = pd.DataFrame(rows)
    t["pixel"] = t["pixel"].astype("Int64")
    sky = set(int(x) for x in open(os.path.join(HERE, "..", "..", "..", "infra", "gcp", "pixels_sky1.txt")).read().split())
    t["in_footprint"] = [bool(pd.notna(p) and int(p) in sky) for p in t.pixel]
    t.to_csv(os.path.join(WORK, "controls_targets.csv"), index=False)
    t[t.in_footprint][["name", "ra", "dec"]].to_csv(os.path.join(WORK, "controls_near.csv"), index=False)
    with open(os.path.join(WORK, "controls_pixels.txt"), "w") as fh:
        fh.write("\n".join(str(int(p)) for p in sorted(set(t[t.in_footprint].pixel))))
    print(t.simbad.value_counts().to_dict(), "in footprint:", int(t.in_footprint.sum()))


def report(run):
    t = pd.read_csv(os.path.join(WORK, "controls_targets.csv"))
    named = []
    for f in glob.glob(f"{run}/reports/*.json"):
        named += json.load(open(f)).get("named", [])
    n = pd.DataFrame(named)
    keep = ["name", "cntr", "w1_aw", "parent", "event", "mirror_event", "base1", "base2", "q1", "q2", "n_measured",
            "n_quiet", "n_down", "n_dark", "n_other", "n_unmeasured", "typical_frames", "depth1", "depth2", "expected"]
    out = t.merge(n[keep] if len(n) else pd.DataFrame(columns=keep), on="name", how="left")
    out["read_by_run"] = out.cntr.notna()
    out.to_csv(os.path.join(WORK, "controls.csv"), index=False)
    print(out[["name", "b", "in_footprint", "read_by_run", "parent", "event", "base1", "n_measured", "n_quiet", "n_down",
               "n_dark", "n_other"]].to_string())


if __name__ == "__main__":
    if sys.argv[1] == "resolve":
        resolve()
    else:
        report(sys.argv[2])
