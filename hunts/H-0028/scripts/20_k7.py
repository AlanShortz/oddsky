"""H-0028 step 20: check K7, scan angle (prediction document, section 4; method of amendment A12).

    python hunts/H-0028/scripts/20_k7.py RUN_DIR VET_DIR SCANLAW_DIR

For every event of the catalogue (work/catalogue.csv) and of the Gaia-only list (work/gaia_only_untested.csv), and as
controls for every close-pair grade G event and every grade G event an outside survey refuted (VET_DIR/events_outside.csv):
the scan position angle of each of the star's transits (scripts/18_scanlaw.py), its quiet transits (section 2's
states, from `oddsky.sky.gaia_dark.star_table`), and for each deep transit of the event the number of quiet transits
within 15 degrees (mod 180) of its angle. K7 fails if any deep transit has fewer than 2. An event with no measured deep
transit (tier H) is untestable. Light curves are the whole-sky run's (RUN_DIR/lightcurves, fetched from the bucket
when missing).

Writes work/k7.csv (one row per event) and work/k7_summary.json, and adds `k7` to the catalogue and the Gaia-only list.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HUNT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUNT.parents[1] / "src"))
from oddsky.sky import gaia_dark as gd  # noqa: E402

spec = importlib.util.spec_from_file_location("sl", Path(__file__).parent / "18_scanlaw.py")
sl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sl)
BUCKET = "gs://oddsky-sky-br3c3-data/runs/h0028/sky/lightcurves"


def lightcurves(run: Path, region: str) -> pd.DataFrame:
    f = run / "lightcurves" / f"region={region}.parquet"
    if not f.exists():
        subprocess.run(["gcloud", "storage", "cp", f"{BUCKET}/region={region}.parquet", str(f), "--project=oddsky-sky-br3c3"],
                       check=True, capture_output=True)
    return pd.read_parquet(f, columns=["source_id", "transit_id", "g_obs_time", "g_flux", "g_flux_error"])


def k7(lc: pd.DataFrame, t_first: float, t_last: float, law) -> dict:
    lc = lc[np.isfinite(lc.g_obs_time)].sort_values("g_obs_time")
    t, f, e = lc.g_obs_time.to_numpy(float), lc.g_flux.to_numpy(float), lc.g_flux_error.to_numpy(float)
    tab = gd.star_table(np.zeros(len(t), np.int64), t, f, e, 1)
    ang = law.angle(t, sl.fov_of(lc.transit_id.to_numpy(np.int64))) % 180
    quiet = (tab["state"] == gd.QUIET) & np.isfinite(ang)
    deep = (tab["state"] == gd.DEEP) & (t >= t_first - 1e-6) & (t <= t_last + 1e-6) & np.isfinite(ang)
    if not deep.any():
        return dict(k7="untestable", n_deep_with_angle=0)
    d = np.abs(ang[deep][:, None] - ang[quiet][None, :])
    d = np.minimum(d, 180 - d)
    near = (d <= 15).sum(axis=1)
    return dict(k7="fail" if (near < 2).any() else "pass", n_deep_with_angle=int(deep.sum()), min_quiet_near=int(near.min()),
                deep_angles=",".join(f"{a:.0f}" for a in ang[deep]), n_quiet=int(quiet.sum()),
                angle_missing=int((~np.isfinite(ang)).sum()))


def main(run: str, vet: str, scan_dir: str) -> None:
    run = Path(run)
    law = sl.ScanLaw(Path(scan_dir) / "scanlaw.parquet")
    ev = pd.read_csv(Path(vet) / "events_outside.csv", low_memory=False)
    cat = pd.read_csv(HUNT / "work" / "catalogue.csv")
    g = ev[ev.grade == "G"]
    gonly = g[(g.outside == "untested") & (g.flux_within_5.fillna(0) < 0.5) & (g.n_quiet_before >= 3)]   # as 13_catalogue.py selects them
    sets = {"catalogue": set(cat.source_id), "gaia_only": set(gonly.source_id),
            "close_pair": set(g[g.flux_within_5.fillna(0) >= 0.5].source_id),
            "refuted": set(g[(g.outside == "refuted") & (g.flux_within_5.fillna(0) < 0.5)].source_id)}
    want = ev[ev.source_id.isin(set().union(*sets.values()))].drop_duplicates("source_id")
    want = want[want.source_id.isin(sets["catalogue"]) | want.grade.eq("G")]
    rows = []
    for region, grp in want.groupby(want.region.astype(str)):
        lc = lightcurves(run, region)
        for r in grp.itertuples():
            res = k7(lc[lc.source_id == r.source_id], r.t_first_deep, r.t_last_deep, law)
            group = next(k for k, v in sets.items() if r.source_id in v)
            rows.append(dict(source_id=r.source_id, group=group, tier=r.tier, gmag=r.gmag, outside=r.outside, **res))
    out = pd.DataFrame(rows)
    out.to_csv(HUNT / "work" / "k7.csv", index=False)
    summary = {grp: {k: int(v) for k, v in x.k7.value_counts().items()} for grp, x in out.groupby("group")}
    (HUNT / "work" / "k7_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    print(out[out.k7 == "fail"][["source_id", "group", "gmag", "outside", "n_deep_with_angle", "min_quiet_near", "deep_angles", "n_quiet"]].to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
