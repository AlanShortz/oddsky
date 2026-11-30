"""A stand-in Gaia DR4 archive built from `oddsky.analysis.absence.simulate` tables, speaking just enough TAP and
DataLink for `oddsky.dr4day.absence` and `scripts/dr4_absence.py` to run end to end offline. It exists because the real
archive is closed until the release: the queries, the parsing of the replies and the unavailable paths are exercised
against it (tests/test_absence_dr4day.py; `scripts/dr4_absence.py --simulate`).

It is not evidence about DR4. It answers the names of the draft data model, so a wrong name in the draft passes here and
fails on the day; `rename` makes it serve different names, to show what the probe says then.
"""

from __future__ import annotations

import io
import re
import zipfile
from types import SimpleNamespace

import numpy as np
import pandas as pd

from ..analysis import absence as A
from .archive import ArchiveError

ONBOARD_COLUMNS = ["solution_id", "transit_id", "res_ref_time", "g_class", "xp_offset", "g_priority", "sp_variant", "g_mag",
                   "ra_low_precision", "dec_low_precision", "virtual_object_flag"]
ASTROMETRY_COLUMNS = ["source_id", "ra", "dec", "quality_flag", "duplicated_source", "astrometric_duplicate_source_id",
                      "matched_transits", "raw_g_mean_mag", "in_gaia_source"]
SCHEMA = {
    "onboard_detection_af_xp": ONBOARD_COLUMNS, "all_source_astrometry": ASTROMETRY_COLUMNS,
    "all_source_photometry": ["source_id", "phot_g_mean_mag", "phot_g_n_obs"], "all_source_flags": ["source_id", "has_epoch_photometry"],
    "dr3_neighbourhood": ["source_id", "dr3_source_id", "angular_distance", "magnitude_difference"],
    "commanded_scan_law": ["jd_time", "obmt_time"], "gaia_gap": ["start_time", "end_time"], "gaia_source": ["source_id"],
}
CLOSED = "expected CSV, got markup: Gaia Science Archive Preparing for Gaia DR4"


class SimArchive:
    """`sims` are `simulate` outputs. `closed`: every request fails the way the closed archive does. `fail`: substrings
    of table or retrieval names whose requests fail. `rename`: {served name: draft name} for tables or columns."""

    def __init__(self, sims: list[dict], *, schema: str = "gaiadr4", closed: bool = False, fail: tuple = (),
                 rename: dict[str, str] | None = None, idmap: dict[str, str] | None = None):
        self.rel = SimpleNamespace(name="Gaia DR4 (simulated)", datalink="sim://datalink", key="sim", schema=schema, stand_in=True)
        self.chunk = 50
        self.logged_in = False
        self.errors: list[dict] = []
        self.queries: list[str] = []
        self.schema, self.closed, self.fail = schema, closed, tuple(fail)
        self.rename = rename or {}
        self.asa = pd.concat([s["all_source_astrometry"] for s in sims], ignore_index=True) if sims else pd.DataFrame(columns=ASTROMETRY_COLUMNS)
        self.aph = pd.concat([s["all_source_photometry"] for s in sims], ignore_index=True) if sims else pd.DataFrame()
        onb = [s["onboard_detection_af_xp"] for s in sims if s["onboard_detection_af_xp"] is not None]
        self.onb = pd.concat(onb, ignore_index=True) if onb else None
        self.products = {"EPOCH_PHOTOMETRY": {}, "EPOCH_ASTROMETRY": {}}
        for s in sims:
            self.products["EPOCH_PHOTOMETRY"].update({str(k): v for k, v in s["epoch_photometry"].items()})
            self.products["EPOCH_ASTROMETRY"].update({str(k): v for k, v in s["epoch_astrometry"].items()})
        self.idmap = idmap or {}

    # ---- helpers
    def _served(self, name: str) -> str:
        inv = {v: k for k, v in self.rename.items()}
        return inv.get(name, name)

    def _check(self, what: str) -> None:
        if self.closed:
            raise ArchiveError(CLOSED)
        if any(f in what for f in self.fail):
            raise ArchiveError(f"HTTP 500: simulated failure of {what}")

    def _out(self, d: pd.DataFrame) -> pd.DataFrame:
        """Round-trip through CSV as the real client does, ids of any `*source_id` column read as strings."""
        if d is None or not len(d):
            return pd.DataFrame()
        txt = d.to_csv(index=False)
        head = txt.split("\n", 1)[0].split(",")
        return pd.read_csv(io.StringIO(txt), dtype={c: str for c in head if c.endswith("source_id")})

    # ---- TAP
    def tap(self, query: str, *, sync: bool = False, max_wait_s: float = 0) -> pd.DataFrame:  # noqa: ARG002
        self.queries.append(query)
        self._check(query)
        q = " ".join(query.split())
        if "tap_schema.tables" in q:
            m = re.search(r"schema_name = '([^']+)'", q)
            if m.group(1) != self.schema:
                return pd.DataFrame()
            return pd.DataFrame({"table_name": [f"{self.schema}.{self._served(t)}" for t in SCHEMA]})
        if "tap_schema.columns" in q:
            t = re.search(r"table_name = '([^']+)'", q).group(1).split(".")[-1]
            draft = self.rename.get(t, t)
            if draft not in SCHEMA or t != self._served(draft):
                return pd.DataFrame()
            return pd.DataFrame({"column_name": [self._served(c) for c in SCHEMA[draft]]})
        table = re.search(r"FROM (\S+)", q).group(1).split(".")[-1]
        draft = self.rename.get(table, table)
        if draft not in SCHEMA or table != self._served(draft):
            raise ArchiveError(f"HTTP 400: Cannot parse query: unknown table {table}")
        for c in SCHEMA[draft]:
            if self._served(c) != c and re.search(rf"\b{c}\b", q):
                raise ArchiveError(f"HTTP 400: Cannot parse query: unknown column {c}")
        if draft == "dr3_neighbourhood":
            ids = re.search(r"IN \(([^)]*)\)", q).group(1).split(",")
            have = set(self.asa.source_id.astype(str))
            rows = [(i.strip(), self.idmap.get(i.strip(), i.strip()), 0.4) for i in ids if self.idmap.get(i.strip(), i.strip()) in have]
            return self._out(pd.DataFrame(rows, columns=["dr3_source_id", "source_id", "angular_distance"]))
        cone = re.search(r"CIRCLE\('ICRS', ([-\d.]+), ([-\d.]+), ([-\d.]+)\)", q)
        box = re.search(r"BETWEEN ([-\d.]+) AND ([-\d.]+) AND \S+ BETWEEN ([-\d.]+) AND ([-\d.]+)", q)
        if draft == "all_source_astrometry":
            ra, dec, r = map(float, cone.groups())
            d = self.asa[A.sep_arcsec(self.asa.ra, self.asa.dec, ra, dec) <= 3600 * r]
            d = d.merge(self.aph[["source_id", "phot_g_mean_mag"]], on="source_id", how="left")
            return self._out(d[["source_id", "ra", "dec", "duplicated_source", "astrometric_duplicate_source_id", "quality_flag",
                                "matched_transits", "raw_g_mean_mag", "phot_g_mean_mag"]])
        if draft == "onboard_detection_af_xp":
            if self.onb is None:
                raise ArchiveError("HTTP 400: Cannot parse query: unknown table onboard_detection_af_xp")
            o = self.onb
            if cone:
                ra, dec, r = map(float, cone.groups())
                o = o[A.sep_arcsec(o.ra_low_precision, o.dec_low_precision, ra, dec) <= 3600 * r]
            elif box:
                a0, a1, d0, d1 = map(float, box.groups())
                o = o[o.ra_low_precision.between(a0, a1) & o.dec_low_precision.between(d0, d1)]
            m = re.search(r"transit_id BETWEEN (\d+) AND (\d+)", q)
            if m:
                o = o[o.transit_id.between(int(m.group(1)), int(m.group(2)))]
            top = re.search(r"SELECT TOP (\d+)", q)
            o = o.head(int(top.group(1))) if top else o
            return o[["transit_id", "g_mag", "ra_low_precision", "dec_low_precision", "virtual_object_flag", "sp_variant"]].reset_index(drop=True)
        raise ArchiveError(f"HTTP 400: the stand-in does not answer {table}")

    def tap_in(self, template: str, ids: list[str], per: int = 500, **kw) -> pd.DataFrame:
        parts = [self.tap(template.format(ids=",".join(ids[i:i + per])), **kw) for i in range(0, len(ids), per)]
        parts = [p for p in parts if not p.empty]
        return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()

    # ---- DataLink
    def _send(self, method: str, url: str, data: dict | None = None, **kw):  # noqa: ARG002
        kind = data["RETRIEVAL_TYPE"]
        self.queries.append(f"DATALINK {kind} {data['ID']}")
        if self.closed:
            return SimpleNamespace(content=b"<!DOCTYPE html><html><title>Gaia Science Archive</title>Preparing for Gaia DR4</html>",
                                   text="", status_code=200)
        self._check(kind)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            for sid in data["ID"].split(","):
                t = self.products.get(kind, {}).get(sid)
                if t is not None and len(t):
                    z.writestr(f"{kind}-Gaia DR4 {sid}.csv", t.to_csv(index=False))
        return SimpleNamespace(content=buf.getvalue(), text="", status_code=200)


def os0014(xm_mode: str = "unmatched", *, onboard: bool = True, second_has_photometry: bool = False, seed: int = 14,
           gost: pd.DataFrame | None = None) -> dict:
    """The OS-0014 geometry as simulated tables: the real GOST pattern, the star at G 12.46 about 0.45 mag down at the
    ingress pair and 6 mag down in the deep phase, its three faint neighbours, and sixteen comparison stars."""
    from pathlib import Path
    if gost is None:
        gost = A.parse_gost(Path("cases/OS-0014/data/external/gost_2014_2020.csv").read_text())
    rng = np.random.default_rng(3)
    comp = [A.SimStar(6733428488629240064, 4.4, 157, 19.0), A.SimStar(6733428488632680576, 5.3, 245, 20.1),
            A.SimStar(6733428488629262208, 5.7, 299, 19.1)]
    comp += [A.SimStar(6733400000000000000 + 1024 * i, float(rng.uniform(8, 55)), float(rng.uniform(0, 360)),
                       float(rng.uniform(11.5, 14))) for i in range(8)]
    comp += [A.SimStar(6733500000000000000 + 1024 * i, float(rng.uniform(8, 55)), float(rng.uniform(0, 360)), m)
             for i, m in enumerate((16.2, 17.1, 17.8, 18.3, 18.7, 19.4, 19.8, 20.3))]
    cfg = A.SimConfig(dimming=((57832.5, 57833.5, 0.45), (57850.0, 57900.0, 6.0)), xm_mode=xm_mode, onboard=onboard,
                      second_has_photometry=second_has_photometry, comparison=comp, seed=seed)
    return A.simulate(gost, A.SimStar(6733428488637673984, 0, 0, 12.455), 278.2758502728178, -36.120335530794904, cfg)
