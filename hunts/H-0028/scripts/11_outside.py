"""H-0028 step 11: one verdict per event from the surveys outside Gaia (prediction document, section 7).

    python hunts/H-0028/scripts/11_outside.py VET_DIR [PLANTED_IDS]

Reads every batch in VET_DIR: <batch>_G_pos.csv and <batch>_W_pos.csv (the events with positions), their
<batch>_*_gaia.csv (catalogue context), <batch>_*_ztf.csv and <batch>_*_atlas.csv. Planted stars are dropped if the
list is given. Per event:

  confirmed  ZTF or ATLAS confirms it, or ATLAS sees it by the bracket test (H-0025 A3) with a run of at least 10
             faint points; `confirmed_by` says which, `confirmed_how` whether by detections of the faint star
             (at least 3 faint ZTF points, or ATLAS forced photometry) or only by nights on which ZTF did not detect it
  refuted    ZTF or ATLAS refutes it and neither confirms; only where the Gaia neighbours inside the survey's beam
             (2 arcsec for ZTF, 5 for ATLAS) add up to under 30% of the star's flux, when the neighbours are known
  conflict   one survey confirms and the other refutes: looked at by hand
  untested   neither

Writes VET_DIR/events_outside.csv (every event) and prints the counts by grade and tier.
"""

from __future__ import annotations

import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KEY = ["source_id", "t_first_deep"]
BRACKET_MIN_RUN = 10


def batches(vet: Path, kind: str) -> pd.DataFrame:
    parts = []
    for pos in sorted(glob.glob(str(vet / f"*_{kind}_pos.csv"))):
        stem = pos[: -len("_pos.csv")]
        d = pd.read_csv(pos)
        ctx = Path(stem + "_gaia.csv")
        if ctx.exists():
            d = d.merge(pd.read_csv(ctx).drop(columns=["ra", "dec"]), on="source_id", how="left")
        f = Path(f"{stem}_ztf.csv")
        if f.exists() and f.stat().st_size > 10:
            s = pd.read_csv(f)
            d = d.merge(s.rename(columns={c: f"ztf_{c}" for c in s.columns if c not in KEY}), on=KEY, how="left")
        parts.append(d)
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def atlas(vet: Path) -> pd.DataFrame:
    """Every ATLAS verdict in the directory (the requests were made in their own batches); a decided one wins."""
    parts = [pd.read_csv(f) for f in sorted(glob.glob(str(vet / "*_atlas.csv"))) if Path(f).stat().st_size > 10]
    a = pd.concat(parts, ignore_index=True)
    a = a[a.verdict != "unavailable"].drop_duplicates(KEY)
    return a.rename(columns={c: f"atlas_{c}" for c in a.columns if c not in KEY})


def main(vet_dir: str, planted: str | None = None) -> None:
    vet = Path(vet_dir)
    ev = pd.concat([batches(vet, "G"), batches(vet, "W")], ignore_index=True)
    ev = ev.drop_duplicates(KEY)
    ev["t_first_deep"] = ev.t_first_deep.round(6)
    recheck = vet / "ztf_recheck.csv"      # events first confirmed by non-detections only, graded again with the A9 rule
    if recheck.exists():
        rc = pd.read_csv(recheck)
        rc["t_first_deep"] = rc.t_first_deep.round(6)
        rc = rc.rename(columns={c: f"ztf_{c}" for c in rc.columns if c not in KEY}).set_index(KEY)
        idx = pd.MultiIndex.from_frame(ev[KEY])
        hit = idx.isin(rc.index)
        for c in rc.columns:
            if c not in ev:
                ev[c] = np.nan
            ev.loc[hit, c] = rc.loc[idx[hit], c].to_numpy()
        ev["ztf_rechecked"] = hit
    at = atlas(vet)
    at["t_first_deep"] = at.t_first_deep.round(6)
    ev = ev.merge(at, on=KEY, how="left")
    if planted:
        ids = {int(x) for x in Path(planted).read_text().split()}
        ev = ev[~ev.source_id.isin(ids)]
    # amendment A9: grade G may not lean on absences of a star that fails the 8% loss rule
    ev.loc[(ev.grade == "G") & ~((ev.loss <= 0.08) | (ev.n_absent == 0)), "grade"] = "W"
    for c in ("ztf_verdict", "atlas_verdict"):
        if c not in ev:
            ev[c] = np.nan
    # amendment A9: the bracket test confirms only with a run of at least 10 faint points. Among 46 planted stars
    # (which cannot be dark) the longest run was 5; the real events it confirmed have 15 or more.
    seen = (ev.atlas_bracket_run.fillna(0) >= BRACKET_MIN_RUN) if "atlas_bracket_run" in ev else False
    z_conf, a_conf = ev.ztf_verdict == "confirmed", (ev.atlas_verdict == "confirmed") | seen
    blend2 = ev.flux_within_2.fillna(0) if "flux_within_2" in ev else 0.0
    blend5 = ev.flux_within_5.fillna(0) if "flux_within_5" in ev else 0.0
    z_ref = (ev.ztf_verdict == "refuted") & (blend2 < 0.3)
    a_ref = (ev.atlas_verdict == "refuted") & (blend5 < 0.3) & ~seen
    ev["outside"] = np.select([(z_conf & a_ref) | (a_conf & z_ref), z_conf | a_conf, z_ref | a_ref],
                              ["conflict", "confirmed", "refuted"], "untested")
    ev["confirmed_by"] = np.select([z_conf & a_conf, z_conf, a_conf], ["ZTF+ATLAS", "ZTF", "ATLAS"], "")
    measured = a_conf | (z_conf & (ev.ztf_n_faint.fillna(0) >= 3))
    ev["confirmed_how"] = np.select([measured, z_conf], ["faint detections", "ZTF non-detections only"], "")
    ev.to_csv(vet / "events_outside.csv", index=False)
    print(len(ev), "events")
    print(pd.crosstab([ev.grade, ev.tier], ev.outside).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
