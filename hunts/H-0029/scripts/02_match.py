"""H-0029 step 2: choose the Gaia DR4 source for each VSX entry, from the 5-arcsec pairs written by pass 1.

Rules (PREREGISTRATION.md section 3):
  - candidates are the DR4 sources within 2.0 arcsec of the VSX position (DR4 positions carried back to J2000);
  - if VSX gives an optical magnitude, the candidate with the smallest |G - m_mid| + 0.5 * separation is taken, and
    the entry is unmatched when that |G - m_mid| exceeds 3 mag; otherwise the nearest candidate is taken;
  - neighbours are the other DR4 sources within 5 arcsec of the VSX position and less than 4 mag fainter than the
    match: the catalogued period is tested on them when the matched source does not show it.
The catalogued amplitude used for NOT_SEEN is half the VSX amplitude in an optical band (a deliberate under-estimate:
the band differs from Gaia's G and an amplitude in VSX is often the full range of a light curve with narrow features).

    python hunts/H-0029/scripts/02_match.py PAIRS_DIR VSX_PARQUET OUT_PARQUET
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

R_MATCH = 2.0
R_NEIGH = 5.0
DMAG_MAX = 3.0
NEIGH_FAINTER = 4.0
OPTICAL = {"V", "G", "g", "r", "R", "Rc", "CV", "CR", "o", "c", "B", "i", "I", "Ic", "Hp", "TESS", "T", "Kp", "p",
           "clear", "R1", "Vj", "pg", "zg", "zr", "w", "BP", "RP", "N", "U", "u", "z"}
FAMILIES = [("gaia_dr3", r"^Gaia DR"), ("ogle", r"^OGLE"), ("ztf", r"^ZTF"), ("asassn", r"^ASASSN-V"),
            ("catalina", r"^(CSS|SSS|MLS)_"), ("asas", r"^ASAS J"), ("kepler", r"^(KIC|KID|Kepler)"),
            ("k2", r"^EPIC"), ("atlas", r"^ATO J"), ("ps1", r"^PS1"), ("wise", r"^WISE J"), ("nsvs", r"^NSVS"),
            ("tess", r"^TIC"), ("linear", r"^LINEAR"), ("macho", r"^MACHO"), ("corot", r"^CoRoT"),
            ("hat", r"^HAT"), ("eros", r"^EROS")]


# Types whose period is a clock: eclipses, orbits, radial pulsation, oblique rotators. Their catalogued period must hold
# over Gaia's 66 months. Miras ("M") drift by a few per cent and are kept apart; spotted rotators, semi-regulars and
# unclassified variables are not expected to stay coherent and are never counted as contradicted in the headline.
COHERENT = {"E", "EA", "EB", "EW", "EC", "ED", "ESD", "ELL", "HB", "R", "RRAB", "RRC", "RRD", "RR", "RRAB/BL",
            "DCEP", "DCEPS", "DCEP(B)", "DCEPS(B)", "CEP", "CEP(B)", "CW", "CWA", "CWB", "ACEP", "BLAP", "DSCT",
            "DSCTC", "HADS", "HADS(B)", "SXPHE", "SXPHE(B)", "BCEP", "BCEPS", "ROAP", "ROAM", "ZZ", "ZZA", "ZZB",
            "ZZO", "ACV", "SPB", "V361HYA", "V1093HER", "EA/DM", "EB/DM", "EW/DM", "EA/SD", "EB/SD", "EA/WD",
            "EA/GS", "EB/GS", "EW/KE", "EB/KE", "EA/KE"}
# Amendment A2: a type is coherent only if every part of it is ("E+ROT", "EA/RS": spots can dominate what Gaia sees),
# and planetary transits (EP) are not (1% dips that Gaia's sparse sampling cannot be expected to show).
SEMI = {"M", "RV", "RVA", "RVB"}


def type_class(types: pd.Series) -> pd.Series:
    first = types.fillna("").str.split("|").str[0].str.strip().str.upper()
    parts = first.str.split("+")

    def cls(ps: list[str]) -> str:
        ps = [x.rstrip(":").strip() for x in ps]
        if ps and all(x in COHERENT for x in ps):
            return "coherent"
        if ps and ps[0] in SEMI and len(ps) == 1:
            return "semi"
        return "incoherent"

    return pd.Series([cls(ps) for ps in parts], index=types.index)


def family(names: pd.Series) -> pd.Series:
    out = pd.Series("other", index=names.index)
    for fam, pat in reversed(FAMILIES):
        out[names.str.match(pat.lstrip("^"))] = fam
    return out


def amplitude(v: pd.DataFrame) -> pd.Series:
    band_ok = v["n_max"].isin(OPTICAL)
    is_amp = v["f_min"] == "Y"   # VSX flags a minimum that is an amplitude with Y
    same = (v["n_min"] == v["n_max"]) & (v["l_min"] == "") & (v["l_max"] == "")
    amp = np.where(is_amp & band_ok, v["min"], np.where(same & band_ok, v["min"] - v["max"], np.nan))
    amp = np.where(np.asarray(amp, float) > 0, amp, np.nan)
    return pd.Series(0.5 * np.asarray(amp, float), index=v.index)


def mid_mag(v: pd.DataFrame) -> pd.Series:
    band_ok = v["n_max"].isin(OPTICAL) & (v["l_max"] == "")
    full = 2 * v["amp"]
    m = np.where(np.isfinite(full), v["max"] + full / 2, v["max"])
    return pd.Series(np.where(band_ok, m, np.nan), index=v.index)


def main(pairs_dir: str, vsx_path: str, out_path: str) -> None:
    cols = ["OID", "source_id", "sep_arcsec", "phot_g_mean_mag", "bp_rp", "ruwe", "ipd_frac_multi_peak", "phot_g_n_obs",
            "phot_variable_flag", "phot_variable_score", "phot_variable_best_class", "region"]
    import pyarrow as pa
    import pyarrow.parquet as pq

    tables = [pq.read_table(p, columns=cols) for p in sorted(Path(pairs_dir).glob("region=*.parquet"))]
    tables = [t.cast(pa.schema([f if f.name != "region" else pa.field("region", pa.string()) for f in t.schema]))
              for t in tables]
    pairs = pa.concat_tables(tables).to_pandas(strings_to_categorical=True)
    del tables
    pairs = pairs.drop_duplicates(["OID", "source_id"])
    v = pd.read_parquet(vsx_path)
    v = v[(v["l_Period"] == "") & v["Period"].gt(0)].copy()
    v["family"] = family(v["Name"])
    v["type_class"] = type_class(v["Type"])
    v["amp"] = amplitude(v)
    v["m_mid"] = mid_mag(v)
    p = pairs.merge(v[["OID", "m_mid"]], on="OID", how="inner")
    close = p[p["sep_arcsec"] <= R_MATCH].copy()
    close["dmag"] = (close["phot_g_mean_mag"] - close["m_mid"]).abs()
    close["score"] = np.where(close["m_mid"].notna(), close["dmag"] + 0.5 * close["sep_arcsec"], close["sep_arcsec"])
    close = close.sort_values(["OID", "score"])
    best = close.drop_duplicates("OID").copy()
    bad_mag = best["m_mid"].notna() & ~(best["dmag"] <= DMAG_MAX)
    best = best[~bad_mag | best["phot_g_mean_mag"].isna()]
    # neighbours
    nb = p.merge(best[["OID", "source_id", "phot_g_mean_mag"]].rename(columns={"source_id": "match_id", "phot_g_mean_mag": "g_match"}),
                 on="OID")
    nb = nb[(nb["source_id"] != nb["match_id"]) & (nb["phot_g_mean_mag"] < nb["g_match"] + NEIGH_FAINTER)]
    neigh = nb.groupby("OID")["source_id"].agg(list)
    n_close = nb[(nb["sep_arcsec"] <= R_MATCH) & (nb["phot_g_mean_mag"] < nb["g_match"] + 2.5)].groupby("OID").size()
    keep = ["OID", "source_id", "region", "sep_arcsec", "phot_g_mean_mag", "bp_rp", "ruwe", "ipd_frac_multi_peak",
            "phot_g_n_obs", "phot_variable_flag", "phot_variable_score", "phot_variable_best_class", "dmag"]
    m = best[keep].merge(v[["OID", "Name", "Type", "Period", "Period_text", "u_Period", "amp", "m_mid", "family", "type_class"]], on="OID")
    m["neigh_ids"] = m["OID"].map(neigh).apply(lambda x: x if isinstance(x, list) else [])
    m["n_close"] = m["OID"].map(n_close).fillna(0).astype(int)
    m.to_parquet(out_path, index=False)
    n_v = len(v)
    print(f"VSX entries with a period (no limit flag): {n_v}; with a DR4 source within 5\": {pairs['OID'].nunique()}; "
          f"within 2\": {close['OID'].nunique()}; rejected on magnitude: {int(bad_mag.sum())}; matched: {len(m)}")
    print(m.groupby(["family", "type_class"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:4])
