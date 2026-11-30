"""Absence photometry against the Gaia DR4 archive: the queries, and nothing else. The measurement itself is
`oddsky.analysis.absence` (pure functions); the runner is `scripts/dr4_absence.py`.

For one star this module asks the archive for
  1. its DR4 id (`dr3_neighbourhood`; a DR3 id is not a DR4 id);
  2. every source around it in `all_source_astrometry` joined to `all_source_photometry` (in DR4 `gaia_source` is a
     high-quality subset: a discarded duplicate is only in the all-source tables);
  3. epoch photometry (DataLink) of the star, of every source within `r_arcsec` of it, and of comparison stars;
  4. epoch astrometry (DataLink) of the sources within `r_arcsec` (a second source may have transits and no photometry);
  5. the on-board detections around it (`onboard_detection_af_xp`, TAP).

Every table and column name it relies on is in `NAMES`, with where the name was seen and a status:
  VERIFIED        on an official ESA page fetched on 2026-11-29 (the DR4 content page or the DataLink products page)
  VERIFIED-DRAFT  in ESA's draft DR4 data model of 2026-06-26 (official, but a draft: it may differ in the release)
  ASSUMED         not seen anywhere official; a guess from DR3's behaviour
Nothing has been checked against the release: the archive is closed until 2026-12-02. `probe` checks them against the
archive's own TAP_SCHEMA and says which are wrong and what the nearest existing name is. Override any of them without
touching code: `--set abs.<key>=<value>` (e.g. `--set abs.onboard.g_mag=g_mag_onboard`).

An archive that does not answer has said nothing: a failed request makes the star `unavailable`, never "no detections".
"""

from __future__ import annotations

import difflib
import io
import re
import zipfile
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..analysis import absence as A
from ..data.http import ArchiveUnavailable
from .archive import Archive, ArchiveError

DRAFT = "draft DR4 data model 2026-06-26 (hunts/H-0026/work/dr4_draft_columns.json)"
PAGE = "https://www.cosmos.esa.int/web/gaia/dr4 (table list, fetched 2026-11-29)"
DLPAGE = "https://www.cosmos.esa.int/web/gaia-users/archive/datalink-products (fetched 2026-11-29)"


@dataclass(frozen=True)
class Name:
    value: str
    status: str      # VERIFIED | VERIFIED-DRAFT | ASSUMED
    source: str


def _t(v: str, sec: str) -> Name:
    return Name(v, "VERIFIED", f"{PAGE}; {DRAFT} section {sec}")


def _c(v: str, sec: str) -> Name:
    return Name(v, "VERIFIED-DRAFT", f"{DRAFT} section {sec}")


NAMES: dict[str, Name] = {
    "schema": Name("gaiadr4", "VERIFIED-DRAFT", f"{DRAFT}: an example query reads 'from gaiadr4.gaia_source'"),
    # tables (TAP)
    "table.onboard": _t("onboard_detection_af_xp", "5.5"),
    "table.astrometry": _t("all_source_astrometry", "2.1"),
    "table.photometry": _t("all_source_photometry", "2.4"),
    "table.flags": _t("all_source_flags", "2.2"),
    "table.neighbourhood": _t("dr3_neighbourhood", "7.3"),
    "table.scan_law": _t("commanded_scan_law", "5.2"),
    "table.gaps": _t("gaia_gap", "5.3"),
    # onboard_detection_af_xp: no source_id and no time column; the time, field of view and CCD row are in transit_id
    "onboard.transit_id": _c("transit_id", "5.5"),
    "onboard.g_mag": _c("g_mag", "5.5 (coded: G = 21 - g_mag/64)"),
    "onboard.ra": _c("ra_low_precision", "5.5"),
    "onboard.dec": _c("dec_low_precision", "5.5"),
    "onboard.virtual": _c("virtual_object_flag", "5.5"),
    "onboard.sp_variant": _c("sp_variant", "5.5"),
    "onboard.cone": Name("adql", "ASSUMED", "that the table can be asked by position with ADQL CONTAINS on the two "
                                            "low-precision columns in reasonable time; 'box' uses BETWEEN on both instead"),
    # all_source_astrometry
    "astrometry.source_id": _c("source_id", "2.1"),
    "astrometry.ra": _c("ra", "2.1"),
    "astrometry.dec": _c("dec", "2.1"),
    "astrometry.duplicated_source": _c("duplicated_source", "2.1"),
    "astrometry.duplicate_id": _c("astrometric_duplicate_source_id", "2.1"),
    "astrometry.quality_flag": _c("quality_flag", "2.1 (bit 3: loser of a duplication)"),
    "astrometry.matched_transits": _c("matched_transits", "2.1"),
    "astrometry.raw_g": _c("raw_g_mean_mag", "2.1"),
    # all_source_photometry
    "photometry.source_id": _c("source_id", "2.4"),
    "photometry.g": _c("phot_g_mean_mag", "2.4"),
    # dr3_neighbourhood
    "neighbourhood.dr3_id": _c("dr3_source_id", "7.3"),
    "neighbourhood.dr4_id": _c("source_id", "7.3"),
    "neighbourhood.distance": _c("angular_distance", "7.3"),
    # epoch_photometry (DataLink), DPAC layout
    "epoch.transit_id": _c("transit_id", "11.1"),
    "epoch.time": _c("g_obs_time", "11.1"),
    "epoch.mag": _c("g_mag", "11.1"),
    "epoch.flux": _c("g_flux", "11.1"),
    "epoch.flux_error": _c("g_flux_error", "11.1"),
    "epoch.n_obs": _c("g_n_obs", "11.1"),
    # DataLink
    "datalink.epoch_photometry": _c("EPOCH_PHOTOMETRY", "11.1 (retrieval type)"),
    "datalink.epoch_astrometry": _c("EPOCH_ASTROMETRY", "3.1 (retrieval type)"),
    "datalink.structure": Name("DATAMODEL_GAIA", "VERIFIED", f"{DLPAGE}: the structure whose columns the data model "
                               "describes; DATAMODEL_STANDARD puts source_id in the file metadata, not in a column"),
    "datalink.release": Name("", "ASSUMED", "RELEASE label; empty means the dr4day release preset's name ('Gaia DR4'), "
                                            "by analogy with 'Gaia DR3'"),
}


def names(overrides: dict[str, str] | None = None) -> dict[str, str]:
    """The working names: defaults with `overrides` (keys as in NAMES) applied. Unknown keys raise."""
    out = {k: v.value for k, v in NAMES.items()}
    for k, v in (overrides or {}).items():
        if k not in out:
            raise ValueError(f"unknown absence setting {k!r}; choose from {sorted(out)}")
        out[k] = v
    return out


def split_overrides(items: dict[str, str]) -> tuple[dict[str, str], dict[str, str]]:
    """`--set` items into (release overrides, absence overrides): the latter are the keys starting with `abs.`."""
    return ({k: v for k, v in items.items() if not k.startswith("abs.")},
            {k[4:]: v for k, v in items.items() if k.startswith("abs.")})


def names_table(n: dict[str, str] | None = None) -> pd.DataFrame:
    n = n or names()
    return pd.DataFrame([{"key": k, "name": n[k], "default": v.value, "status": v.status if n[k] == v.value else "OVERRIDDEN",
                          "source": v.source} for k, v in NAMES.items()])


def _tab(n: dict, logical: str) -> str:
    v = n[f"table.{logical}"]
    return v if "." in v else f"{n['schema']}.{v}"


# ---- probe ------------------------------------------------------------------------------------------------------------

PROBE_POSITION = (278.27585, -36.12034)     # OS-0014


def probe(arc: Archive, n: dict[str, str]) -> dict:
    """Which names are wrong? Reads TAP_SCHEMA for the schema's tables and for the columns of each table used here,
    proposes the nearest existing name for each one missing, and tries the on-board table by position (1 row).
    Raises ArchiveError / ArchiveUnavailable if the archive does not answer at all: that is not "all names wrong"."""
    out: dict = {"schema": n["schema"], "wrong": [], "fixes": [], "tables": {}, "ok": True}
    t = arc.tap(f"SELECT table_name FROM tap_schema.tables WHERE schema_name = '{n['schema']}'", sync=True)
    have_t = sorted(str(x).split(".")[-1] for x in t.table_name) if len(t) else []
    if not have_t:
        out.update(ok=False)
        out["wrong"].append({"key": "schema", "name": n["schema"], "nearest": []})
        out["fixes"].append(f"schema {n['schema']!r} has no tables: --set abs.schema=<schema> (and --set schema=<schema>)")
        return out
    cols_of = {"onboard": "onboard", "astrometry": "astrometry", "photometry": "photometry", "neighbourhood": "neighbourhood"}
    for logical in ("onboard", "astrometry", "photometry", "flags", "neighbourhood", "scan_law", "gaps"):
        name = n[f"table.{logical}"].split(".")[-1]
        rec = {"name": name, "present": name in have_t, "missing_columns": []}
        if not rec["present"]:
            near = difflib.get_close_matches(name, have_t, 3, 0.5)
            out["wrong"].append({"key": f"table.{logical}", "name": name, "nearest": near})
            out["fixes"].append(f"table {name!r} not in {n['schema']}: --set abs.table.{logical}=<name>; nearest {near}")
        elif logical in cols_of:
            c = arc.tap(f"SELECT column_name FROM tap_schema.columns WHERE table_name = '{n['schema']}.{name}'", sync=True)
            if not len(c):
                c = arc.tap(f"SELECT column_name FROM tap_schema.columns WHERE table_name = '{name}'", sync=True)
            have_c = sorted(str(x) for x in c.column_name) if len(c) else []
            rec["n_columns"] = len(have_c)
            for k, v in n.items():
                if k.startswith(f"{logical}.") and k != "onboard.cone" and v not in have_c:
                    near = difflib.get_close_matches(v, have_c, 3, 0.5)
                    rec["missing_columns"].append(v)
                    out["wrong"].append({"key": k, "name": v, "nearest": near})
                    out["fixes"].append(f"{name} has no column {v!r}: --set abs.{k}=<name>; nearest {near}")
        out["tables"][logical] = rec
    need = ("onboard", "astrometry", "photometry", "neighbourhood")
    if all(out["tables"][k]["present"] and not out["tables"][k]["missing_columns"] for k in ("onboard",)):
        try:
            d = onboard(arc, n, *PROBE_POSITION, radius_arcsec=5.0, top=1)
            out["onboard_by_position"] = {"ok": True, "rows": int(len(d))}
        except (ArchiveError, ArchiveUnavailable) as e:
            out["onboard_by_position"] = {"ok": False, "error": str(e)[:300]}
            out["fixes"].append(f"on-board table not answerable by position ({str(e)[:120]}): try --set abs.onboard.cone=box; "
                                "if that fails too the third OS-0014 forecast is void")
    critical = {"schema", *(f"table.{k}" for k in need)}
    out["ok"] = not any(w["key"] in critical or w["key"].split(".")[0] in need for w in out["wrong"])
    return out


# ---- queries ----------------------------------------------------------------------------------------------------------

def resolve(arc: Archive, n: dict[str, str], dr3_ids: list[str]) -> pd.DataFrame:
    """DR3 ids to DR4 ids: [dr3_source_id, source_id, angular_distance, n_matches], the nearest match per DR3 id. A DR3
    id with no row has no DR4 counterpart in the table (that is an answer; it is reported, not guessed)."""
    c3, c4, cd = n["neighbourhood.dr3_id"], n["neighbourhood.dr4_id"], n["neighbourhood.distance"]
    q = (f"SELECT {c3} AS dr3_source_id, {c4} AS source_id, {cd} AS angular_distance FROM {_tab(n, 'neighbourhood')} "
         f"WHERE {c3} IN ({{ids}})")
    d = arc.tap_in(q, [str(i) for i in dr3_ids], per=200)
    if not len(d):
        return pd.DataFrame(columns=["dr3_source_id", "source_id", "angular_distance", "n_matches"])
    d = d.assign(dr3_source_id=d.dr3_source_id.astype(str), source_id=d.source_id.astype(str))
    d["n_matches"] = d.groupby("dr3_source_id").source_id.transform("size")
    return d.sort_values("angular_distance").drop_duplicates("dr3_source_id").reset_index(drop=True)


def _circle(ra_col: str, dec_col: str, ra: float, dec: float, radius_arcsec: float, how: str = "adql") -> str:
    r = radius_arcsec / 3600.0
    if how == "box":
        w = r / max(np.cos(np.radians(dec)), 1e-6)
        return f"{ra_col} BETWEEN {ra - w:.7f} AND {ra + w:.7f} AND {dec_col} BETWEEN {dec - r:.7f} AND {dec + r:.7f}"
    return f"1 = CONTAINS(POINT('ICRS', {ra_col}, {dec_col}), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {r:.7f}))"


def field(arc: Archive, n: dict[str, str], ra: float, dec: float, radius_arcsec: float = 60.0) -> pd.DataFrame:
    """Every source of `all_source_astrometry` within the radius, with its G from `all_source_photometry` (left join:
    a source without photometry keeps its row). Columns: source_id (str), ra, dec, sep_arcsec, mag (photometric G, else
    the raw G), duplicated_source, astrometric_duplicate_source_id (str), quality_flag, matched_transits."""
    a = {k.split(".", 1)[1]: v for k, v in n.items() if k.startswith("astrometry.")}
    q = (f"SELECT a.{a['source_id']} AS source_id, a.{a['ra']} AS ra, a.{a['dec']} AS dec, a.{a['duplicated_source']} AS duplicated_source, "
         f"a.{a['duplicate_id']} AS astrometric_duplicate_source_id, a.{a['quality_flag']} AS quality_flag, "
         f"a.{a['matched_transits']} AS matched_transits, a.{a['raw_g']} AS raw_g_mean_mag, p.{n['photometry.g']} AS phot_g_mean_mag "
         f"FROM {_tab(n, 'astrometry')} AS a LEFT JOIN {_tab(n, 'photometry')} AS p ON p.{n['photometry.source_id']} = a.{a['source_id']} "
         f"WHERE {_circle('a.' + a['ra'], 'a.' + a['dec'], ra, dec, radius_arcsec)}")
    d = arc.tap(q)
    if not len(d):
        return pd.DataFrame(columns=["source_id", "ra", "dec", "sep_arcsec", "mag", "duplicated_source",
                                     "astrometric_duplicate_source_id", "quality_flag", "matched_transits",
                                     "raw_g_mean_mag", "phot_g_mean_mag"])
    d["source_id"] = d.source_id.astype(str)
    dup = d.astrometric_duplicate_source_id
    d["astrometric_duplicate_source_id"] = [("" if pd.isna(x) or str(x) in ("", "nan") else str(x).split(".")[0]) for x in dup]
    d["sep_arcsec"] = A.sep_arcsec(d.ra, d.dec, ra, dec)
    d["mag"] = pd.to_numeric(d.phot_g_mean_mag, errors="coerce").fillna(pd.to_numeric(d.raw_g_mean_mag, errors="coerce"))
    return d.sort_values("sep_arcsec").reset_index(drop=True)


def onboard(arc: Archive, n: dict[str, str], ra: float, dec: float, radius_arcsec: float = 60.0,
            t0_mjd: float | None = None, t1_mjd: float | None = None, top: int | None = None) -> pd.DataFrame:
    """Raw rows of the on-board detection table within the radius (and, if given, between two times, through the range
    of transit ids those times encode). Columns as in the data model; transit_id is read as an integer."""
    o = {k.split(".", 1)[1]: v for k, v in n.items() if k.startswith("onboard.")}
    cols = ", ".join(f"{o[k]}" for k in ("transit_id", "g_mag", "ra", "dec", "virtual", "sp_variant"))
    where = _circle(o["ra"], o["dec"], ra, dec, radius_arcsec, o["cone"])
    if t0_mjd is not None and t1_mjd is not None:
        where += (f" AND {o['transit_id']} BETWEEN {A.encode_transit_id(t0_mjd, 1, 0, 0)} "
                  f"AND {A.encode_transit_id(t1_mjd, 4, 7, 0xFFF)}")
    d = arc.tap(f"SELECT {'TOP ' + str(top) + ' ' if top else ''}{cols} FROM {_tab(n, 'onboard')} WHERE {where}")
    if len(d):
        d[o["transit_id"]] = pd.to_numeric(d[o["transit_id"]]).astype("int64")
    return d


_ID_IN_NAME = re.compile(r"(\d{6,19})")


def datalink(arc: Archive, n: dict[str, str], ids: list[str], retrieval: str) -> dict[str, pd.DataFrame]:
    """One DataLink request; raw tables by source id (str). A source that is not in the reply has no such product. A
    reply that is a web page, or a table without a transit id, raises: it is not "no data"."""
    if not ids:
        return {}
    r = arc._send("POST", arc.rel.datalink, data=dict(  # noqa: SLF001  the client's transport, with its pauses and retries
        RETRIEVAL_TYPE=retrieval, ID=",".join(str(i) for i in ids), FORMAT="csv", DATA_STRUCTURE=n["datalink.structure"],
        RELEASE=n["datalink.release"] or arc.rel.name, VALID_DATA="false"))
    content = r.content
    if not content:
        return {}
    files: list[tuple[str, str]] = []
    if zipfile.is_zipfile(io.BytesIO(content)):
        with zipfile.ZipFile(io.BytesIO(content)) as z:
            files = [(name, z.read(name).decode()) for name in z.namelist()]
    else:
        files = [("", content.decode(errors="replace"))]
    out: dict[str, pd.DataFrame] = {}
    for name, txt in files:
        if txt.lstrip()[:1] == "<":
            raise ArchiveUnavailable(f"DataLink {retrieval} answered with markup, not a table: {txt.strip()[:160]!r}")
        raw = pd.read_csv(io.StringIO(txt), comment="#", dtype={"source_id": str})
        if not len(raw):
            continue
        if n["epoch.transit_id"] not in raw.columns:
            raise ArchiveUnavailable(f"DataLink {retrieval} table has no {n['epoch.transit_id']!r}: columns {list(raw.columns)[:12]}")
        if "source_id" in raw.columns:
            for sid, g in raw.groupby("source_id"):
                out[str(sid)] = pd.concat([out[str(sid)], g]) if str(sid) in out else g.reset_index(drop=True)
        else:   # the id is in the file's name or metadata, not in a column
            m = _ID_IN_NAME.findall(name) or re.findall(r"#.*source_id\D+(\d{6,19})", txt[:4000])
            if not m:
                raise ArchiveUnavailable(f"DataLink {retrieval}: cannot tell which source {name or 'the reply'} is")
            out[m[-1]] = raw
    return out


def datalink_all(arc: Archive, n: dict[str, str], ids: list[str], retrieval: str) -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {}
    ids = list(dict.fromkeys(str(i) for i in ids))
    for i in range(0, len(ids), arc.chunk):
        out.update(datalink(arc, n, ids[i:i + arc.chunk], retrieval))
    return out


# ---- one star ---------------------------------------------------------------------------------------------------------

@dataclass
class Settings:
    n_comparison: int = 12          # nearest stars within `max_dmag` of the target: the field clock
    n_faint: int = 12               # nearest stars of G 17-20.7: they set the limiting magnitude of a scan
    max_dmag: float = 2.5
    radius_arcsec: float = 60.0     # first cone; widened once to `wide_arcsec` if it holds too few comparison stars
    wide_arcsec: float = 180.0
    onboard_arcsec: float = 30.0
    extra_dr3_ids: tuple = ()       # sources that must be fetched whatever their distance (OS-0014's three neighbours)


def star(arc: Archive, n: dict[str, str], *, dr3_id: str, ra: float, dec: float, gost: pd.DataFrame | None,
         interval: tuple[float, float], settings: Settings | None = None, params: A.Params | None = None) -> dict:
    """Everything for one star: the raw tables, its absence light curve, the events, and what went wrong.

    Returns a dict with `status`:
      ok           every table answered
      partial      the star's own epoch photometry answered but something else did not (named in `problems`): the
                   light curve is built from what there is and says what it lacks
      unavailable  the archive did not answer for the star itself, or the star could not be identified in DR4
    and, unless unavailable: `lightcurve`, `expected`, `reconcile`, `events`, `summary`, `tables` (simulator layout),
    `field`, `dr4_id`, `second_sources`."""
    st = settings or Settings()
    params = params or A.Params()
    out: dict = {"dr3_id": str(dr3_id), "ra": ra, "dec": dec, "status": "unavailable", "problems": []}

    def fail(where: str, e: Exception) -> dict:
        out["problems"].append(f"{where}: {type(e).__name__}: {str(e)[:300]}")
        return out

    want = [str(dr3_id), *map(str, st.extra_dr3_ids)]
    try:
        ids = resolve(arc, n, want)
    except (ArchiveError, ArchiveUnavailable) as e:
        return fail("dr3_neighbourhood", e)
    idmap = dict(zip(ids.dr3_source_id, ids.source_id, strict=True))
    out["idmap"] = ids
    if str(dr3_id) not in idmap:
        out["problems"].append(f"dr3_neighbourhood has no DR4 source for Gaia DR3 {dr3_id}: not identified, nothing classified")
        return out
    dr4_id = idmap[str(dr3_id)]
    out["dr4_id"] = dr4_id
    try:
        fld = field(arc, n, ra, dec, st.radius_arcsec)
        tm = fld.loc[fld.source_id == dr4_id, "mag"]
        tmag = float(tm.iloc[0]) if len(tm) else np.nan
        if ((fld.source_id != dr4_id) & (fld.sep_arcsec > params.r_arcsec) & ((fld.mag - tmag).abs() <= st.max_dmag)).sum() < st.n_comparison:
            fld = field(arc, n, ra, dec, st.wide_arcsec)
    except (ArchiveError, ArchiveUnavailable) as e:
        return fail("all_source_astrometry", e)
    if dr4_id not in set(fld.source_id):
        out["problems"].append(f"DR4 source {dr4_id} is not within {st.wide_arcsec} arcsec of the given position")
        return out
    out["field"] = fld
    tmag = float(fld.loc[fld.source_id == dr4_id, "mag"].iloc[0])
    others = fld[fld.source_id != dr4_id]
    close = others[others.sep_arcsec <= params.r_arcsec]
    far = others[others.sep_arcsec > params.r_arcsec]
    comp = A.nearest_comparison(far, tmag, st.n_comparison, st.max_dmag, min_sep_arcsec=params.r_arcsec)
    faint = far[far.mag.between(17, 20.7) & ~far.source_id.isin(set(comp.source_id))].head(st.n_faint)
    forced = [idmap[x] for x in map(str, st.extra_dr3_ids) if x in idmap]
    clock_ids = list(dict.fromkeys([*comp.source_id, *faint.source_id, *forced]))
    out["second_sources"] = close
    out["comparison_ids"] = clock_ids
    try:
        ep = datalink_all(arc, n, [dr4_id, *close.source_id, *clock_ids], n["datalink.epoch_photometry"])
    except (ArchiveError, ArchiveUnavailable) as e:
        return fail("epoch_photometry", e)
    out["status"] = "ok"
    ea: dict = {}
    if len(close):
        try:
            ea = datalink_all(arc, n, list(close.source_id), n["datalink.epoch_astrometry"])
        except (ArchiveError, ArchiveUnavailable) as e:
            out["status"] = "partial"
            fail("epoch_astrometry of the sources at the star's position", e)
    raw_onb = None
    try:
        raw_onb = onboard(arc, n, ra, dec, st.onboard_arcsec, interval[0] - 1, interval[1] + 1)
        raw_onb = raw_onb.rename(columns={n[f"onboard.{k}"]: v for k, v in A.ONBOARD_NAMES.items()})
    except (ArchiveError, ArchiveUnavailable) as e:
        out["status"] = "partial"
        fail("onboard_detection_af_xp (no transit can be classed unmatched_detection)", e)
    layout = {"transit_id": n["epoch.transit_id"], "time": n["epoch.time"], "mag": n["epoch.mag"], "flux": n["epoch.flux"],
              "flux_error": n["epoch.flux_error"], "n_obs": n["epoch.n_obs"]}
    std = {s: _standard(raw, layout) for s, raw in ep.items()}
    tables = {
        "epoch_photometry": {int(s): v for s, v in std.items()},
        "epoch_astrometry": {int(s): v.assign(transit_id=pd.to_numeric(v[n["epoch.transit_id"]]).astype("int64")) for s, v in ea.items()},
        "onboard_detection_af_xp": raw_onb,
        "all_source_astrometry": fld.assign(source_id=fld.source_id.astype("int64")),
        "all_source_photometry": pd.DataFrame({"source_id": fld.source_id.astype("int64"), "phot_g_mean_mag": fld.mag}),
    }
    out["tables"] = tables
    out["raw_epoch_photometry"] = ep
    if dr4_id not in ep:
        out["problems"].append("the star has no epoch photometry in this release (the request answered; the product is absent)")
    lc, exp, rec = A.lightcurve_from_tables(tables, int(dr4_id), ra, dec, gost, interval,
                                            comparison_ids=[int(s) for s in clock_ids], params=params)
    ev = A.events(lc, model=A.DR3_LOSS)
    out.update(lightcurve=lc, expected=exp, reconcile=rec, events=ev, summary=A.summarise(lc, ev), target_mag=tmag)
    if gost is None or not len(gost):
        out["problems"].append("no scanning-law forecast: expected transits come from the comparison stars alone")
        out["status"] = "partial" if out["status"] == "ok" else out["status"]
    return out


def _standard(raw: pd.DataFrame, layout: dict) -> pd.DataFrame:
    """Raw epoch photometry with the columns renamed to the draft data model's, so `analysis.absence` reads one layout."""
    ren = {layout["transit_id"]: "transit_id", layout["time"]: "g_obs_time", layout["mag"]: "g_mag", layout["flux"]: "g_flux",
           layout["flux_error"]: "g_flux_error", layout["n_obs"]: "g_n_obs"}
    missing = [k for k in (layout["transit_id"], layout["time"]) if k not in raw.columns]
    if missing:
        raise ArchiveUnavailable(f"epoch photometry lacks {missing} (columns {list(raw.columns)[:12]}): "
                                 "--set abs.epoch.<key>=<name>")
    d = raw.rename(columns=ren)
    d["transit_id"] = pd.to_numeric(d.transit_id).astype("int64")
    return d


# ---- the sealed OS-0014 forecast: quantities, not a verdict on the file ---------------------------------------------------

OS0014 = {"dr3_id": "6733428488637673984", "ra": 278.2758502728178, "dec": -36.120335530794904,
          "neighbours": ("6733428488629240064", "6733428488632680576", "6733428488629262208"),
          "window": (57866.5, 57883.9), "baseline_before": 57800.0,
          "deep": (57867.03, 57867.10, 57883.11, 57883.28, 57883.36), "ingress": (57832.87, 57833.04)}


def os0014_quantities(res: dict) -> dict:
    """Exactly what `cases/OS-0014/predictions/dr4_occultation.md` grades, computed from one `star` result (or from the
    same structure built on simulated tables). Definitions are the sealed file's, quoted in comments. Pure."""
    w0, w1 = OS0014["window"]
    tables = res["tables"]
    ep = {int(k): A.normalise_epoch(v) for k, v in tables["epoch_photometry"].items()}
    sid = int(res["dr4_id"])
    star_ep = ep.get(sid, A.normalise_epoch(None))
    # "A G transit is a row of a source's DR4 epoch_photometry with a finite G flux, whatever its rejection flags."
    gt = star_ep[np.isfinite(star_ep.flux)]
    # "Baseline G is the median of the star's G transits before MJD 57800."
    base = float(gt[gt.t_mjd < OS0014["baseline_before"]].mag.median()) if (gt.t_mjd < OS0014["baseline_before"]).any() else float("nan")
    inw = gt[(gt.t_mjd >= w0) & (gt.t_mjd <= w1)]
    no_flux = star_ep[(star_ep.t_mjd >= w0) & (star_ep.t_mjd <= w1) & ~np.isfinite(star_ep.flux)]
    d = (inw.mag - base).to_numpy(float)
    q: dict = {"baseline_g": base, "n_baseline_transits": int((gt.t_mjd < OS0014["baseline_before"]).sum()),
               "star_g_transits_in_window": int(len(inw)), "star_window_delta_mag": [round(float(x), 3) for x in d],
               "star_rows_in_window_without_flux": int(len(no_flux)),
               "n_within_0.3_of_baseline": int((np.abs(d) <= 0.3).sum()), "n_more_than_4.0_fainter": int((d > 4.0).sum())}
    # "A second source is a source within 1.0 arcsec of the star in all_source_astrometry, other than the star, with G
    #  fainter than 16.5 in all_source_photometry or in its own transits."
    fld = res["field"]
    seconds = []
    for r in fld[(fld.source_id != str(sid)) & (fld.sep_arcsec <= 1.0)].itertuples():
        e = ep.get(int(r.source_id), A.normalise_epoch(None))
        g_tr = e[np.isfinite(e.flux)]
        faint = bool((np.isfinite(r.mag) and r.mag > 16.5) or (len(g_tr) and float(g_tr.mag.median()) > 16.5))
        ea = tables.get("epoch_astrometry", {}).get(int(r.source_id))
        n_ea = 0
        if ea is not None and len(ea):
            t = A.decode_transit_id(ea.transit_id.astype("int64")).t_gaia_mjd
            n_ea = int(((t >= w0 - 0.01) & (t <= w1 + 0.01)).sum())
        seconds.append({"source_id": r.source_id, "sep_arcsec": round(float(r.sep_arcsec), 3), "g": None if not np.isfinite(r.mag) else round(float(r.mag), 3),
                        "fainter_than_16.5": faint, "quality_flag": None if pd.isna(r.quality_flag) else int(r.quality_flag),
                        "g_transits_in_window": int(((g_tr.t_mjd >= w0) & (g_tr.t_mjd <= w1)).sum()),
                        "epoch_astrometry_transits_in_window": n_ea})
    q["second_sources"] = seconds
    a_second = any(s["fainter_than_16.5"] and s["g_transits_in_window"] >= 2 for s in seconds)
    # "A neighbour is one of Gaia DR3 ...240064, ...680576, ...262208, or its DR4 successor."
    idmap = dict(zip(res["idmap"].dr3_source_id, res["idmap"].source_id, strict=True)) if len(res.get("idmap", [])) else {}
    neigh = {}
    for x in OS0014["neighbours"]:
        s4 = idmap.get(x)
        e = ep.get(int(s4), A.normalise_epoch(None)) if s4 else None
        neigh[x] = {"dr4_id": s4, "g_transits_in_window": None if e is None else int((np.isfinite(e.flux) & (e.t_mjd >= w0) & (e.t_mjd <= w1)).sum())}
    q["neighbours"] = neigh
    n_neigh_3 = sum(1 for v in neigh.values() if (v["g_transits_in_window"] or 0) >= 3)
    q["neighbours_with_3_or_more"] = n_neigh_3
    q["neighbours_unidentified"] = [k for k, v in neigh.items() if v["dr4_id"] is None]
    # "Test C, then A, then B. The first that holds is the outcome; otherwise D."
    c = q["n_within_0.3_of_baseline"] >= 2
    a = q["n_more_than_4.0_fainter"] >= 2 or a_second
    b = len(inw) <= 1 and n_neigh_3 >= 2
    q["tests"] = {"C": bool(c), "A": bool(a), "A_by_second_source": bool(a_second), "B": bool(b)}
    q["outcome_by_test_order"] = "C" if c else "A" if a else "B" if b else "D"
    notes = []
    if len(no_flux):
        notes.append(f"{len(no_flux)} row(s) of the star in the window have no G flux. The sealed text lists that under D "
                     f"('rows in the window are listed without a flux'); by the test order the outcome is "
                     f"{q['outcome_by_test_order']}. A person decides which reading holds; both are recorded.")
    if not np.isfinite(base):
        notes.append("no G transit before MJD 57800: baseline undefined, C and the first route of A cannot be tested")
    if q["neighbours_unidentified"]:
        notes.append(f"neighbour(s) without a DR4 successor in dr3_neighbourhood: {q['neighbours_unidentified']}")
    # Second forecast: "a G transit within 0.2 d of MJD 57832.87 or 57833.04 ... less than 0.15 mag fainter; 0.15 to 1.2;
    # more than 1.2. If neither transit is listed, this forecast is void."
    ing = []
    for t0 in OS0014["ingress"]:
        m = gt[(gt.t_mjd - t0).abs() <= 0.2]
        for r in m.itertuples():
            dm = float(r.mag - base)
            ing.append({"t_mjd": round(float(r.t_mjd), 4), "delta_mag": round(dm, 3),
                        "band": "less than 0.15" if dm < 0.15 else "0.15 to 1.2" if dm <= 1.2 else "more than 1.2"})
    ing = [dict(t) for t in {tuple(sorted(x.items())) for x in ing}]
    ing.sort(key=lambda x: x["t_mjd"])
    bands = sorted({x["band"] for x in ing})
    q["ingress"] = {"transits": ing, "band": "void" if not ing else bands[0] if len(bands) == 1 else "split: " + " / ".join(bands)}
    if len(bands) > 1:
        notes.append("the ingress transits fall in different bands; the sealed text does not say which one counts")
    # Third forecast: "for at least three of the five window transits (within 0.02 d of ...) a detection within 1.5 arcsec
    # of the star with on-board G fainter than 16.5 ... A detection brighter than G = 14 at two or more of them.
    # Void if the table is absent from the release or cannot be asked by position."
    raw = tables.get("onboard_detection_af_xp")
    if raw is None:
        q["onboard"] = {"result": "void", "reason": "the on-board detection table did not answer or is absent (see problems)"}
    else:
        onb = A.normalise_onboard(raw, res["ra"], res["dec"])
        onb = onb[~onb.virtual & (onb.sep_arcsec <= 1.5)]
        per = []
        for t0 in OS0014["deep"]:
            # the sealed times are barycentric and the table's are at Gaia: the two differ by up to 0.006 d, inside 0.02 d
            m = onb[(onb.t_mjd - t0).abs() <= 0.02]
            per.append({"t_mjd": t0, "n_detections": int(len(m)), "onboard_g": [round(float(x), 3) for x in m.g_onboard],
                        "sep_arcsec": [round(float(x), 2) for x in m.sep_arcsec],
                        "fainter_than_16.5": bool((m.g_onboard > 16.5).any()), "brighter_than_14": bool((m.g_onboard < 14).any())})
        n_f, n_b = sum(p["fainter_than_16.5"] for p in per), sum(p["brighter_than_14"] for p in per)
        q["onboard"] = {"per_transit": per, "n_with_faint_detection": n_f, "n_with_bright_detection": n_b,
                        "faint_at_3_or_more": bool(n_f >= 3), "bright_at_2_or_more": bool(n_b >= 2),
                        "result": "pass" if n_f >= 3 else "fail"}
    q["second_source_has_epoch_astrometry_in_window"] = any(s["epoch_astrometry_transits_in_window"] > 0 for s in seconds)
    q["notes"] = notes
    return q


def os0014_grade_draft(q: dict, res: dict, *, release: str, when: str, simulated: bool = False) -> str:
    """The draft grade as Markdown. It marks nothing as final: `dr4_occultation_grade.md` is written by a person."""
    t = q["tests"]
    lines = [
        "# OS-0014 in Gaia DR4: DRAFT grade of the sealed forecast (machine-made, not the grade)", "",
        ("**SIMULATED TABLES. This is a rehearsal of the grader, not a result.**\n\n" if simulated else "")
        + f"Made by `scripts/dr4_absence.py` at {when} from release `{release}`. The sealed forecast "
        "(`dr4_occultation.md`) is not edited by this file or by the script. A person checks the raw tables beside this "
        "file and writes `dr4_occultation_grade.md`.", "",
        f"Archive status for the star: **{res['status']}**" + ("" if not res["problems"] else "; problems: " + "; ".join(res["problems"])),
        f"DR4 source id: {res.get('dr4_id')}", "",
        "## First forecast (test C, then A, then B; otherwise D)", "",
        f"- Baseline G (median of {q['n_baseline_transits']} G transits before MJD 57800): {q['baseline_g']:.3f}",
        f"- G transits of the star in the window MJD 57866.5-57883.9: {q['star_g_transits_in_window']}; "
        f"magnitudes below baseline: {q['star_window_delta_mag']}",
        f"- Rows of the star in the window without a G flux: {q['star_rows_in_window_without_flux']}",
        f"- C (at least two within 0.3 mag of baseline): {q['n_within_0.3_of_baseline']} -> **{t['C']}**",
        f"- A (at least two more than 4.0 mag fainter: {q['n_more_than_4.0_fainter']}; or a second source with at least two "
        f"G transits in the window: {t['A_by_second_source']}) -> **{t['A']}**",
        f"- Second sources within 1.0 arcsec in all_source_astrometry: {q['second_sources'] or 'none'}",
        f"- B (star has at most one G transit in the window, and at least two neighbours have three or more: "
        f"{q['neighbours_with_3_or_more']} do; {q['neighbours']}) -> **{t['B']}**",
        f"- **Outcome by the test order: {q['outcome_by_test_order']}**", "",
        "## Second forecast (the ingress)", "",
        f"- G transits within 0.2 d of MJD 57832.87 or 57833.04: {q['ingress']['transits'] or 'none'}",
        f"- **Band: {q['ingress']['band']}**", "",
        "## Third forecast (the on-board record)", ""]
    o = q["onboard"]
    if o["result"] == "void":
        lines += [f"- **void**: {o['reason']}"]
    else:
        lines += [f"- {p['t_mjd']}: {p['n_detections']} detection(s) within 1.5 arcsec, on-board G {p['onboard_g']}" for p in o["per_transit"]]
        lines += [f"- Transits with a detection fainter than 16.5: {o['n_with_faint_detection']} of 5 -> at least three: **{o['faint_at_3_or_more']}**",
                  f"- Transits with a detection brighter than 14: {o['n_with_bright_detection']} of 5 -> two or more: **{o['bright_at_2_or_more']}**"]
    lines += ["", f"Recorded without a probability: a second source has epoch-astrometry transits in the window: "
              f"**{q['second_source_has_epoch_astrometry_in_window']}**", ""]
    if q["notes"]:
        lines += ["## For the person grading", ""] + [f"- {x}" for x in q["notes"]] + [""]
    lines += ["## The absence light curve around the event", "", "| MJD | class | G | below baseline | on-board G | limit | witnesses |", "|---|---|---|---|---|---|---|"]
    lc = res.get("lightcurve")
    if lc is not None:
        f = lambda x: "" if not np.isfinite(x) else f"{x:.2f}"  # noqa: E731
        for r in lc[(lc.t_mjd > 57650) & (lc.t_mjd < 57990)].itertuples():
            lines.append(f"| {r.t_mjd:.3f} | {r.cls} | {f(r.mag)} | {f(r.delta_mag)} | {f(r.onboard_mag)} | {f(r.limit_mag)} | {r.source}, {int(r.n_seen)}/{int(r.n_stars)} |")
    return "\n".join(lines) + "\n"
