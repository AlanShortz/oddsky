"""A completeness card for a star catalogue of a crowded field, predicted from the catalogue itself.

    uv run python scripts/completeness_card.py CATALOGUE --band F814W [--out DIR]
        [--ra ra --dec dec --mag mag] [--params hunts/H-0027/work/m0_params.json] [--classes 3]

CATALOGUE is a CSV, parquet or FITS table with one row per star: position in degrees and a Vega magnitude in the band.
It should be the catalogue as it would be used (after its quality cuts): the card is about that list.

Writes DIR/card.md (what to read), card.csv (completeness, offset and scatter against magnitude, for the whole field
and for thirds of local crowding), card_limits.csv (50% and 90% magnitudes) and card.png.

What the numbers are. The formula of `oddsky.analysis.completeness`, with constants fitted to the published artificial
stars of PHAT (M31; Williams et al. 2014): ACS/WFC F475W and F814W and WFC3/IR F160W, about two orbits per pointing,
DOLPHOT with the PHAT parameters and good-star cuts. They belong to that reduction. For another camera, exposure,
photometry code or set of cuts the card is an extrapolation and says so; hunts/H-0027 measured how wrong it then is.
Every row is flagged `extrapolated` where the field's crowding or the magnitude lies outside what the training stars
covered. A flagged number is printed so that it can be seen, not so that it can be used.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np
import pandas as pd

from oddsky.analysis import completeness as cp

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "hunts/H-0027/work/m0_params.json"
# what hunts/H-0027 measured for these constants on fields they were not fitted to (work/test_b_summary.csv)
MEASURED = ROOT / "hunts/H-0027/work/test_b_summary.csv"


def read(path: pathlib.Path) -> pd.DataFrame:
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    if path.suffix in (".fits", ".fit", ".gz") and ".fit" in path.name:
        from astropy.table import Table
        return Table.read(path).to_pandas()
    return pd.read_csv(path)


def build(cat: pd.DataFrame, band: str, params: dict, classes: int = 3, exposure_note: str = "") -> tuple[dict, list[str]]:
    """The card and the list of warnings that must be printed with it. Pure: no files."""
    if band not in params:
        raise SystemExit(f"no fitted constants for band {band}; available: {', '.join(k for k in params if ' ' not in k)}")
    p = cp.Formula.from_json(json.dumps(params[band]))
    ra0, dec0 = float(cat.ra.median()), float(cat.dec.median())
    x = (cat.ra.values - ra0) * np.cos(np.radians(dec0)) * 3600.0
    y = (cat.dec.values - dec0) * 3600.0
    card = cp.card(p, x, y, cat.mag.values, classes=classes)
    warn = ["These constants FAILED their preregistered tests (hunts/H-0027): on fields they were not fitted to, the 50% magnitude was wrong by "
            "0.3 mag (same galaxy) to 0.6 mag (M33) in the median, usually too bright. Read the limits below as rough, and not at all where flagged.",
            f"Constants trained on: {p.trained_on}. Valid only for that camera, band, exposure and reduction."]
    if exposure_note:
        warn.append(exposure_note)
    lim = card["limits"]
    if card["any_extrapolated"]:
        bad = card["table"][card["table"].extrapolated]
        warn.append(f"EXTRAPOLATED: do not trust {len(bad)} of {len(card['table'])} rows (crowding or magnitude outside the training stars' range); "
                    "limits flagged: " + (", ".join(str(r["class"]) + " m50" for _, r in lim.iterrows() if r.m50_extrapolated) or "none") + ".")
    faint = float(np.nanmax(cat.mag.values))
    if (lim.m50 > faint + 0.5).any():
        warn.append(f"A predicted 50% limit lies more than 0.5 mag beyond the catalogue's faintest star ({faint:.2f}): the catalogue was cut brighter than "
                    "the formula thinks it could reach, or its depth differs from the training survey's. The limit is then not this catalogue's.")
    if len(cat) < 2000:
        warn.append(f"Only {len(cat)} stars: local crowding is poorly measured; treat the per-class rows as indicative.")
    warn.append("Not validated for CMD fitting: the offset and scatter rows are medians, not the full error distribution, and bands are treated one at a time.")
    return card, warn


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("catalogue", type=pathlib.Path)
    ap.add_argument("--band", required=True)
    ap.add_argument("--ra", default="ra")
    ap.add_argument("--dec", default="dec")
    ap.add_argument("--mag", default="mag")
    ap.add_argument("--params", type=pathlib.Path, default=DEFAULT)
    ap.add_argument("--classes", type=int, default=3)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("completeness_card"))
    a = ap.parse_args(argv)
    raw = read(a.catalogue)
    cat = pd.DataFrame({"ra": raw[a.ra].astype(float), "dec": raw[a.dec].astype(float), "mag": raw[a.mag].astype(float)}).dropna()
    cat = cat[cat.mag < 40]
    card, warn = build(cat, a.band, json.loads(a.params.read_text()), a.classes)
    a.out.mkdir(parents=True, exist_ok=True)
    card["table"].to_csv(a.out / "card.csv", index=False)
    card["limits"].to_csv(a.out / "card_limits.csv", index=False)
    lines = [f"# Completeness card: {a.catalogue.name}, {a.band}", "",
             f"{len(cat):,} stars. Predicted, not measured: no artificial stars were run on this field.", "", "## Read this first", ""]
    lines += [f"- {w}" for w in warn]
    if MEASURED.exists():
        s = pd.read_csv(MEASURED)
        s = s[s.cells == a.band] if (s.cells == a.band).any() else s[s.cells == "all"]
        lines += ["", "## How wrong these constants were on fields they were not fitted to (hunts/H-0027)", "",
                  "| test | cells | median error in the 50% magnitude | 90th percentile |", "|---|---|---|---|"]
        lines += [f"| {r.test} | {r.n_cells} | {r.m0_median_abs:.2f} mag | {r.m0_p90:.2f} mag |" for r in s.itertuples()]
    lines += ["", "## Limits", "", "| class | stars per arcsec² brighter than the median star | 50% | 90% | extrapolated |", "|---|---|---|---|---|"]
    for r in card["limits"].itertuples():
        m50, m90 = (f"{v:.2f}" if np.isfinite(v) else "not reached" for v in (r.m50, r.m90))
        lines.append(f"| {r[1]} | {r.n_ref_per_arcsec2:.3f} | {m50} | {m90} | {'yes: do not trust' if r.m50_extrapolated else 'no'} |")
    t = card["table"]
    lines += ["", f"Validity: magnitudes {card['valid_mag'][0]:.1f} to {card['valid_mag'][1]:.1f} were covered by the training stars.", "",
              "## Curve, whole field", "", "| mag | completeness | median offset | scatter | extrapolated |", "|---|---|---|---|---|"]
    for r in t[(t["class"] == "all") & (t.completeness > 0.02)].iloc[::2].itertuples():
        lines.append(f"| {r.mag:.2f} | {r.completeness:.2f} | {r.offset:+.3f} | {r.scatter:.3f} | {'yes' if r.extrapolated else ''} |")
    (a.out / "card.md").write_text("\n".join(lines) + "\n")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        for cls, g in t.groupby("class", sort=False):
            ok = ~g.extrapolated
            line, = ax.plot(g.mag, g.completeness, lw=2.2 if cls == "all" else 1.2, label=cls, color="black" if cls == "all" else None)
            ax.plot(g.mag[~ok], g.completeness[~ok], "x", ms=4, color=line.get_color())
        ax.axhline(0.5, color="0.7", lw=0.8)
        ax.set_xlabel(f"{a.band} (Vega mag)")
        ax.set_ylabel("predicted completeness")
        ax.set_title("crosses: extrapolated, do not trust", fontsize=9)
        ax.legend(frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(a.out / "card.png", dpi=140)
    except ImportError:
        pass
    print("\n".join(lines[:6 + len(warn)]))
    print(card["limits"].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
