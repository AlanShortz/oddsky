"""Collect run sky5fade into tables: candidates, sign-flip events, census, run summary.

    gcloud storage rsync -r gs://oddsky-sky-br3c3-data/runs/sky5fade ~/oddsky-runs/h0025/sky5fade --project=oddsky-sky-br3c3
    uv run python hunts/H-0025/scripts/02_collect.py

Ids are written as integers (AllWISE cntr is 19 digits). The sample's frames stay in ~/oddsky-runs (too large for
the repository); `work/sample_stars.parquet` lists the sample.
"""
import glob
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
RUN = os.path.expanduser("~/oddsky-runs/h0025/sky5fade")
T_YEARS = (60523.0 - 56640.0) / 365.25


def cat(name):
    parts = [pd.read_parquet(f) for f in sorted(glob.glob(f"{RUN}/{name}/*.parquet"))]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True)


def main():
    want = [int(x) for x in open(os.path.join(HERE, "..", "..", "..", "infra", "gcp", "pixels_sky1.txt")).read().split()]
    reps = pd.DataFrame([json.load(open(f)) for f in glob.glob(f"{RUN}/reports/*.json")])
    ok = reps[reps.status == "ok"]
    missing = sorted(set(want) - set(reps.pixel))
    ev = cat("events")
    ev["cntr"] = ev["cntr"].astype("int64")
    fades, mirror = ev[ev.kind == "fade"].copy(), ev[ev.kind == "mirror"].copy()
    fades["channel"] = np.where(fades.n_down == 0, "dark", np.where(fades.n_dark == 0, "down", "both"))
    fades = fades.sort_values(["pixel", "cntr"]).reset_index(drop=True)
    fades.to_csv(os.path.join(WORK, "candidates.csv"), index=False)
    mirror.sort_values(["pixel", "cntr"]).to_csv(os.path.join(WORK, "mirror.csv"), index=False)
    census = cat("census").groupby("w1bin").n.sum().reset_index()
    census.to_csv(os.path.join(WORK, "census.csv"), index=False)
    stars = cat("stars")
    samp = stars[stars["sample"]]
    samp.drop(columns=["expected"]).to_parquet(os.path.join(WORK, "sample_stars.parquet"), index=False)
    n_parent = int(ok.parent.sum())
    summary = {
        "pixels_wanted": len(want), "pixels_ok": int(len(ok)), "pixels_empty": int((reps.status == "empty").sum()),
        "pixels_missing": missing, "frames_read": int(ok.frames.sum()), "sources_read": int(ok.stars_read.sum()),
        "parent_stars": n_parent, "census_total": int(census.n.sum()), "years": round(T_YEARS, 3),
        "star_years": round(n_parent * T_YEARS), "fades": int(len(fades)),
        "fades_by_channel": fades.channel.value_counts().to_dict(), "mirror_events": int(len(mirror)),
        "mirror_in_parent_and_fade": int(mirror.cntr.isin(fades.cntr).sum()),
        "sample_stars": int(len(samp)), "sample_fraction": round(len(samp) / n_parent, 6),
        "sample_with_event": int(samp.event.sum()),
        "expected_frac_median": float(ok.expected_frac.median()),
        "n_epochs_median": float(ok.n_epochs.median()),
        "pixels_with_under_12_epochs": int((ok.n_epochs < 12).sum()),
        "os0014_returned": bool((fades.cntr == 2779036401351050434).any()),
        "compute_seconds": float(ok.s.sum()),
    }
    with open(os.path.join(WORK, "run_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "pixels_missing"}, indent=1), "missing", len(missing))


if __name__ == "__main__":
    main()
