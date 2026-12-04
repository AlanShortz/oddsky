"""H-0028 step 7: what Gaia DR4's own tables say about each candidate star, and the candidate-level checks that need
positions (prediction document, section 4: K5, K6, K8, K9). Potsdam mirror, anonymous.

    python hunts/H-0028/scripts/07_gaia_context.py CANDIDATES.csv OUT.csv

CANDIDATES.csv needs source_id, bright (the star's bright flux, e-/s), depth and gmag. Adds per star: position, G,
colour, parallax, proper motion, RUWE, image flags, Gaia's variability flag and best class, the general classifier's
class, membership of the eclipsing-binary, long-period, young-star, AGN, quasar-candidate and galaxy-candidate tables,
a Gaia Science Alert name, the DR3 sources matched to it, and from the neighbours within 10 arcsec:

  k5  fail if a source within 2 arcsec has G within 0.3 mag of the candidate's brightness at its deep transits
      (flagged here; whether that neighbour lacked its own transits is settled from its light curve)
  k6  flag if the DR3 neighbourhood gives more than one DR3 source, or none
  k8  flag if a source at least 5 mag brighter lies within 10 arcsec, or G < 8 within 30, G < 6 within 90, G < 3 within 300
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from tap import query  # noqa: E402

COLS = ("source_id, ra, dec, l, b, phot_g_mean_mag, bp_rp, parallax, parallax_error, pmra, pmdec, ruwe, ipd_frac_multi_peak, "
        "ipd_frac_odd_win, phot_g_n_obs, phot_variable_flag, phot_variable_best_class, classprob_dsc_combmod_quasar, "
        "classprob_dsc_combmod_galaxy, classprob_dsc_combmod_star, teff, distance_gspphot")
MEMBER = {"in_vari_eb": "vari_eclipsing_binary", "in_vari_lpv": "vari_long_period_variable", "in_vari_yso": "vari_yso",
          "in_vari_agn": "vari_agn", "in_qso_candidates": "qso_candidates", "in_galaxy_candidates": "galaxy_candidates",
          "in_vari_summary": "vari_summary"}


def table(adql: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(query(adql)))


def by_ids(ids: list[int], adql: str, chunk: int = 400) -> pd.DataFrame:
    parts = [table(adql.format(ids=",".join(str(i) for i in ids[k:k + chunk]))) for k in range(0, len(ids), chunk)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def cones(pos: pd.DataFrame, radius: float, where: str = "", chunk: int = 12) -> pd.DataFrame:
    """Sources within `radius` arcsec of each position, several cones per query."""
    parts = []
    for k in range(0, len(pos), chunk):
        p = pos.iloc[k:k + chunk]
        circles = " OR ".join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra:.7f}, {r.dec:.7f}, {radius / 3600:.6f}))"
                              for r in p.itertuples())
        got = table(f"SELECT source_id AS nb_id, ra AS nb_ra, dec AS nb_dec, phot_g_mean_mag AS nb_g FROM gaiadr4.gaia_source "
                    f"WHERE ({circles}) {where}")
        for r in p.itertuples():
            sep = 3600 * np.hypot((got.nb_ra - r.ra) * np.cos(np.radians(r.dec)), got.nb_dec - r.dec)
            x = got[(sep <= radius) & (got.nb_id != r.source_id)].assign(source_id=r.source_id, sep=sep)
            parts.append(x)
        print("  cones", k + len(p), "of", len(pos), flush=True)
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["source_id", "nb_id", "nb_g", "sep"])


def main(path: str, out: str) -> None:
    cand = pd.read_csv(path)
    stars = cand.sort_values("depth").drop_duplicates("source_id")
    ids = [int(i) for i in stars.source_id]
    src = by_ids(ids, "SELECT " + COLS + " FROM gaiadr4.gaia_source WHERE source_id IN ({ids})")
    cls = by_ids(ids, "SELECT source_id, classifier_best_class_name AS vari_class, classifier_best_class_prob AS vari_class_prob "
                      "FROM gaiadr4.vari_classifier_result WHERE source_id IN ({ids})")
    src = src.merge(cls.drop_duplicates("source_id"), on="source_id", how="left")
    for col, name in MEMBER.items():
        got = by_ids(ids, f"SELECT source_id FROM gaiadr4.{name} WHERE source_id IN ({{ids}})")
        src[col] = src.source_id.isin(set(got.source_id)) if len(got) else False
    alerts = by_ids(ids, "SELECT source_id, name AS alert FROM gaiadr4.science_alerts WHERE source_id IN ({ids})")
    src = src.merge(alerts.drop_duplicates("source_id"), on="source_id", how="left")
    dr3 = by_ids(ids, "SELECT source_id, dr3_source_id FROM gaiadr4.dr3_neighbourhood WHERE source_id IN ({ids})")
    n3 = dr3.groupby("source_id").size() if len(dr3) else pd.Series(dtype=int)
    src["n_dr3"] = src.source_id.map(n3).fillna(0).astype(int)
    src["k6"] = np.where(src.n_dr3 == 1, "pass", "flag")

    if "--light" in sys.argv:        # positions, classes and memberships only; no neighbour cones
        src.to_csv(out, index=False)
        print(len(src), "stars (light)")
        return
    near = cones(src, 10.0)
    bright = cones(src, 300.0, "AND phot_g_mean_mag < 8")
    info = stars.set_index("source_id")
    rows = []
    for r in src.itertuples():
        nb = near[near.source_id == r.source_id]
        g_dark = r.phot_g_mean_mag - 2.5 * np.log10(max(float(info.depth.get(r.source_id, np.nan)), 1e-4))
        close = nb[nb.sep <= 2.0]
        k5 = bool(len(close) and (np.abs(close.nb_g - g_dark) <= 0.3).any())
        br = bright[bright.source_id == r.source_id]
        k8 = bool((len(nb) and (nb.nb_g <= r.phot_g_mean_mag - 5).any()) or ((br.nb_g < 8) & (br.sep <= 30)).any()
                  or ((br.nb_g < 6) & (br.sep <= 90)).any() or ((br.nb_g < 3) & (br.sep <= 300)).any())
        rows.append(dict(source_id=r.source_id, n_within_2=int(len(close)), n_within_10=int(len(nb)),
                         nearest_sep=float(nb.sep.min()) if len(nb) else np.nan,
                         nearest_g=float(nb.nb_g[nb.sep.idxmin()]) if len(nb) else np.nan,
                         flux_within_5=float((10 ** (-0.4 * (nb.nb_g[nb.sep <= 5] - r.phot_g_mean_mag))).sum()),
                         flux_within_2=float((10 ** (-0.4 * (close.nb_g - r.phot_g_mean_mag))).sum()),
                         k5="flag" if k5 else "pass", k8="flag" if k8 else "pass"))
    out_df = src.merge(pd.DataFrame(rows), on="source_id", how="left")
    out_df["abs_g"] = out_df.phot_g_mean_mag + 5 * np.log10(np.clip(out_df.parallax, 1e-3, None) / 100)
    out_df.loc[~(out_df.parallax / out_df.parallax_error > 5), "abs_g"] = np.nan
    out_df.to_csv(out, index=False)
    print(len(out_df), "stars;", "k5 flag", int((out_df.k5 == "flag").sum()), "k6 flag", int((out_df.k6 == "flag").sum()),
          "k8 flag", int((out_df.k8 == "flag").sum()))
    print(out_df.vari_class.fillna("none").value_counts().head(12).to_dict())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
