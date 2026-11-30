"""Fetch the public artificial-star products this hunt uses. Nothing here needs an account.

    uv run python hunts/H-0027/scripts/01_fetch.py ast        # PHAT (M31) and PHATTER (M33) artificial-star tables, VizieR
    uv run python hunts/H-0027/scripts/01_fetch.py boxes      # the survey photometry around each artificial-star field
    uv run python hunts/H-0027/scripts/01_fetch.py ghosts     # GHOSTS completeness cubes and star catalogues, MAST

Everything goes to ~/oddsky-runs/h0027 (about 1.6 GB; not committed). The main CDS VizieR site answered "page
unavailable" on 2026-11-29, so the tables come from the CfA mirror; set VIZIER to use another.

Sources
- PHAT artificial stars: Williams et al. 2014, ApJS 215, 9, VizieR J/ApJS/215/9/table6 (299,998 rows, six fields).
- PHAT photometry: same catalogue, table5 (117 million rows; only boxes around the six fields are asked for).
- PHATTER artificial stars: Williams et al. 2021, ApJS 253, 53, VizieR J/ApJS/253/53/table3 (187,116 rows, four regions);
  photometry table6 (22 million rows; boxes).
- GHOSTS: Radburn-Smith et al. 2011, ApJS 195, 18, MAST archive.stsci.edu/pub/hlsp/ghosts/data/<galaxy>/
  <galaxy>-fieldNN_artificial.fits.gz (completeness in bins of sky, F606W magnitude and colour) and _stars.fits.gz.
"""

from __future__ import annotations

import io
import os
import pathlib
import re
import sys
import time

import httpx
import numpy as np
import pandas as pd

RUN = pathlib.Path.home() / "oddsky-runs/h0027"
VIZIER = os.environ.get("VIZIER", "https://vizier.cfa.harvard.edu")
MAST = "https://archive.stsci.edu/pub/hlsp/ghosts/data"
UA = {"User-Agent": "Mozilla/5.0 (research client)"}
MARGIN = 8.0 / 3600.0     # degrees of catalogue kept around each artificial-star field, for neighbour counts at its edge


def get(url: str, params: dict | None = None, tries: int = 4, timeout: float = 1800.0) -> httpx.Response:
    for k in range(tries):
        try:
            r = httpx.get(url, params=params, headers=UA, timeout=timeout, follow_redirects=True)
            if r.status_code == 200:
                return r
            err: object = r.status_code
        except httpx.HTTPError as e:
            err = repr(e)
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"unavailable after {tries} tries: {url} ({err})")     # a failed fetch is not an empty table


def download(url: str, dst: pathlib.Path, chunk: int = 32 << 20, tries: int = 6) -> None:
    """A large file to disk in Range requests of `chunk` bytes. MAST serves one long stream at a fraction of a megabyte
    per second and drops it mid-file; the same file in 32 MB ranges arrives at about 15 MB per second."""
    size = int(httpx.head(url, headers=UA, timeout=120.0, follow_redirects=True).headers["content-length"])
    with open(dst, "wb") as fh:
        for a in range(0, size, chunk):
            b = min(a + chunk, size) - 1
            for k in range(tries):
                try:
                    r = httpx.get(url, headers={**UA, "Range": f"bytes={a}-{b}"}, timeout=600.0, follow_redirects=True)
                    if r.status_code == 206 and len(r.content) == b - a + 1:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(5 * (k + 1))
            else:
                raise RuntimeError(f"unavailable: {url} bytes {a}-{b}")
            fh.write(r.content)


def vizier_tsv(source: str, extra: dict) -> pd.DataFrame:
    r = get(f"{VIZIER}/viz-bin/asu-tsv", {"-source": source, "-out.max": "unlimited", **extra})
    lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 4:
        raise RuntimeError(f"{source}: reply holds no table ({len(r.text)} bytes)")
    df = pd.read_csv(io.StringIO("\n".join([lines[0], *lines[3:]])), sep="\t", dtype=str)
    df.columns = [c.strip() for c in df.columns]
    for c in df.columns:
        s = df[c].str.strip()
        df[c] = (s == "T") if set(s.dropna().unique()) <= {"T", "F"} else pd.to_numeric(s, errors="coerce")
    return df


def ast() -> None:
    out = RUN / "phat"
    out.mkdir(parents=True, exist_ok=True)
    a = vizier_tsv("J/ApJS/215/9/table6", {"-out.all": ""})
    # six fields of 50,000 in record order (the first holds 49,998): checked against position, see work/fields.csv
    a["field"] = np.minimum((a.recno.values + 1) // 50000, 5)
    a.to_parquet(out / "phat_ast.parquet")
    b = vizier_tsv("J/ApJS/253/53/table3", {"-out.all": ""})
    b.to_parquet(out / "phatter_ast.parquet")
    print(len(a), "PHAT artificial stars;", len(b), "PHATTER artificial stars")


def boxes() -> None:
    """The survey's own photometry around each artificial-star field (for local stellar density).

    M33 comes from VizieR by box. M31 cannot: the 117-million-row table has no positional index on the mirror (every
    cone returns no rows, with no error), so the brick files are taken from MAST (0.9 to 2.2 GB each), the box cut
    out, and the brick deleted.
    """
    out = RUN / "phat"
    a, b = pd.read_parquet(out / "phat_ast.parquet"), pd.read_parquet(out / "phatter_ast.parquet")
    a["field"], b["field"] = np.minimum((a.recno.values + 1) // 50000, 5), phatter_fields(b)
    cols = "RAJ2000,DEJ2000,F475W,F475Wsnr,F475Wgst,F814W,F814Wsnr,F814Wgst,F160W,F160Wsnr,F160Wgst"
    for f, g in b.groupby("field"):
        dst = out / f"phatter_box{f}.parquet"
        if dst.exists():
            continue
        ra0, ra1, d0, d1 = g.RAJ2000.min(), g.RAJ2000.max(), g.DEJ2000.min(), g.DEJ2000.max()
        cosd = np.cos(np.radians((d0 + d1) / 2))
        w, h = (ra1 - ra0) * cosd * 3600 + 16, (d1 - d0) * 3600 + 16
        df = vizier_tsv("J/ApJS/253/53/table6", {"-out": cols, "-c": f"{(ra0 + ra1) / 2:.6f} {(d0 + d1) / 2:+.6f}", "-c.bs": f"{w:.1f}x{h:.1f}"})
        df.to_parquet(dst)
        print("phatter", f, len(df), "catalogue rows", flush=True)
    mast = "https://archive.stsci.edu/hlsps/phat/v2/"
    names = sorted(set(re.findall(r'href="(hlsp[^"]+_st\.fits)"', get(mast).text)))
    todo = {f: g for f, g in a.groupby("field") if not (out / f"phat_box{f}.parquet").exists()}
    for n in names:
        if not todo:
            break
        brick = re.search(r"-m31-(b\d\d)_", n).group(1)
        if brick not in BRICKS.values():
            continue
        from astropy.io import fits
        tmp = out / "brick.fits"
        download(mast + n, tmp)
        with fits.open(tmp, memmap=True) as hd:
            t = hd[1].data
            name = {c.lower(): c for c in t.columns.names}
            ra, dec = np.asarray(t[name["ra"]], float), np.asarray(t[name["dec"]], float)
            for f, g in list(todo.items()):
                if BRICKS[f] != brick:
                    continue
                mra = MARGIN / np.cos(np.radians(g.DEJ2000.mean()))
                k = np.where((ra > g.RAJ2000.min() - mra) & (ra < g.RAJ2000.max() + mra) & (dec > g.DEJ2000.min() - MARGIN) & (dec < g.DEJ2000.max() + MARGIN))[0]
                df = pd.DataFrame({"RAJ2000": ra[k], "DEJ2000": dec[k]})
                for band in ("f475w", "f814w", "f160w"):
                    for col in ("vega", "snr", "sharp", "crowd", "flag", "gst"):
                        if f"{band}_{col}" in name:
                            v = np.asarray(t[name[f"{band}_{col}"]][k])
                            df[f"{band}_{col}"] = v.astype(v.dtype.newbyteorder("="))      # FITS is big-endian; parquet refuses it
                df.to_parquet(out / f"phat_box{f}.parquet")
                print("phat", f, brick, len(df), "catalogue rows of", len(ra), flush=True)
                del todo[f]
        tmp.unlink()
    if todo:
        raise RuntimeError(f"no brick held fields {sorted(todo)}")


# which brick holds each of the six artificial-star fields (from the brick mosaics' footprints, work/fields.csv)
BRICKS: dict[int, str] = {0: "b21", 1: "b09", 2: "b05", 3: "b03", 4: "b01", 5: "b01"}


def phatter_fields(b: pd.DataFrame) -> np.ndarray:
    """The four PHATTER regions are separate squares along the major axis; label each star by the nearest square's
    centre, south to north (the two southern squares touch at a corner, so declination alone does not separate them)."""
    centres = np.array([[23.4530, 30.6598], [23.4855, 30.6921], [23.5069, 30.7634], [23.5438, 30.8162]])
    d = (b.RAJ2000.values[:, None] - centres[:, 0]) ** 2 * np.cos(np.radians(30.7)) ** 2 + (b.DEJ2000.values[:, None] - centres[:, 1]) ** 2
    return d.argmin(1)


def ghosts() -> None:
    out = RUN / "ghosts"
    out.mkdir(parents=True, exist_ok=True)
    gals = sorted(set(re.findall(r'href="([a-z0-9]+)/"', get(MAST + "/").text)))
    for gal in gals:
        names = sorted(set(re.findall(r'href="([^"]+_(?:artificial|stars)\.fits\.gz)"', get(f"{MAST}/{gal}/").text)))
        for n in names:
            dst = out / n
            if not dst.exists():
                dst.write_bytes(get(f"{MAST}/{gal}/{n}").content)
        print(gal, len(names), "files", flush=True)


if __name__ == "__main__":
    {"ast": ast, "boxes": boxes, "ghosts": ghosts}[sys.argv[1]]()
