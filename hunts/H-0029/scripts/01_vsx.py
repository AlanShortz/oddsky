"""H-0029 step 1: every VSX entry with a period, from the VizieR copy of VSX (B/vsx/vsx, version 2026-10-18).

CDS itself (cdsarc, tapvizier) was not answering on 2026-12-06 and AAVSO's own site sits behind a browser challenge,
so this reads the CfA VizieR mirror, in 72 declination strips of 2.5 degrees, one request at a time. Raw replies are
kept (they carry the VizieR header with the catalogue version); the combined table is written as Parquet.

    python hunts/H-0029/scripts/01_vsx.py ~/oddsky-runs/h0029/vsx
"""

from __future__ import annotations

import hashlib
import io
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

MIRROR = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
COLS = "OID,Name,V,RAJ2000,DEJ2000,Type,l_max,max,n_max,f_min,l_min,min,n_min,Epoch,l_Period,Period,u_Period"
AGENT = "oddsky-h0029/1 (research; https://oddsky.ai)"


def strip(lo: float, hi: float, dest: Path) -> Path:
    if dest.exists() and "#Table\tB_vsx_vsx" in dest.read_text():
        return dest
    q = {"-source": "B/vsx/vsx", "-out.max": "unlimited", "-oc.form": "dec", "-out": COLS, "Period": ">0",
         "DEJ2000": f"{lo}..{hi}"}
    url = MIRROR + "?" + urllib.parse.urlencode(q)
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=600) as r:
                body = r.read()
            if b"#Table\tB_vsx_vsx" not in body:
                raise OSError("reply is not a VSX table")
            dest.write_bytes(body)
            return dest
        except Exception as err:  # noqa: BLE001
            wait = 30 * 2**attempt
            print(f"  strip {lo}..{hi}: {err}; waiting {wait} s", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"strip {lo}..{hi} failed")


def parse(path: Path) -> pd.DataFrame:
    lines = [ln for ln in path.read_text().splitlines() if ln and not ln.startswith("#")]
    head, body = lines[0], lines[3:]   # header, units, dashes
    return pd.read_csv(io.StringIO("\n".join([head] + body)), sep="\t", dtype=str, keep_default_na=False)


def main(out: str) -> None:
    d = Path(out)
    (d / "raw").mkdir(parents=True, exist_ok=True)
    parts = []
    edges = [-90 + 2.5 * i for i in range(73)]
    for lo, hi in zip(edges[:-1], edges[1:], strict=False):
        # VizieR ranges are inclusive at both ends: the upper edge is nudged down so no star is read twice
        p = strip(lo, round(hi - 1e-6, 6), d / "raw" / f"dec_{lo:+06.1f}.tsv")
        df = parse(p)
        parts.append(df)
        print(f"{lo:+6.1f}..{hi:+6.1f}: {len(df):>7} rows", flush=True)
        time.sleep(2)
    vsx = pd.concat(parts, ignore_index=True)
    vsx.columns = [c.strip() for c in vsx.columns]
    vsx = vsx.apply(lambda s: s.str.strip())
    vsx["Period_text"] = vsx["Period"]          # as printed: its last non-zero digit is the precision used
    for c in ("OID", "V"):
        vsx[c] = pd.to_numeric(vsx[c], errors="coerce").astype("Int64")
    for c in ("RAJ2000", "DEJ2000", "max", "min", "Epoch", "Period"):
        vsx[c] = pd.to_numeric(vsx[c], errors="coerce")
    n0 = len(vsx)
    vsx = vsx.drop_duplicates("OID")
    vsx.to_parquet(d / "vsx_periodic.parquet", index=False)
    h = hashlib.sha256((d / "vsx_periodic.parquet").read_bytes()).hexdigest()
    print(f"total {n0} rows, {len(vsx)} unique OIDs; sha256 {h}")


if __name__ == "__main__":
    main(sys.argv[1])
