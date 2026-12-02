"""Fetch DR4 epoch photometry for the sealed targets one star per request, into the grader's cache.

Written on release day: the archive's light-curve service answered a one-star request in about a minute and dropped
every 50-star request. This does not change the grader; it only fills `dr4/epochs/` and `dr4/asked.txt`, which the
grader reads. Arms are interleaved (by source id within each), so a partial fetch is the same fraction of every arm.

    uv run python hunts/H-0021/predictions/dr4_fetch_one_by_one.py WORKER OF
"""

import io
import sys
import time
from pathlib import Path

import httpx
import pandas as pd

from oddsky.data import gaia_epoch

HERE = Path(__file__).resolve().parent
URL = "https://gea.esac.esa.int/data-server/data"
UA = "oddsky/0.3 (+https://github.com/AlanShortz/oddsky; open-source astronomy)"


def main() -> None:
    worker, of = int(sys.argv[1]), int(sys.argv[2])
    t = pd.read_csv(HERE / "dr4_targets.csv", dtype={"source_id": "int64"})
    t["rank"] = t.groupby("arm").source_id.rank(method="first")
    t = t.sort_values(["rank", "arm"]).reset_index(drop=True)
    cache, raw = HERE / "dr4" / "epochs", HERE / "dr4" / "raw"
    cache.mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    for k, sid in enumerate(t.source_id):
        if k % of != worker or (raw / f"{sid}.csv").exists() or (raw / f"{sid}.empty").exists():
            continue
        try:
            r = httpx.post(URL, timeout=240, headers={"User-Agent": UA}, data=dict(
                RETRIEVAL_TYPE="EPOCH_PHOTOMETRY", ID=str(sid), FORMAT="csv", DATA_STRUCTURE="DATAMODEL_STANDARD",
                RELEASE="Gaia DR4", VALID_DATA="false"))
            if r.status_code != 200 or r.text.lstrip().startswith("<"):
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:80]!r}")
        except Exception as e:  # noqa: BLE001  not stored: an outage is retried on the next run, never read as "no data"
            print(k, sid, "unavailable", type(e).__name__, str(e)[:80], flush=True)
            time.sleep(20)
            continue
        if not r.text.strip():
            (raw / f"{sid}.empty").write_text("")          # the archive answered: no epoch photometry for this id
            print(k, sid, "empty", flush=True)
            continue
        df = pd.read_csv(io.StringIO(r.text), comment="#", dtype={"source_id": "int64"})
        if "source_id" not in df.columns or int(df.source_id.iloc[0]) != int(sid):
            print(k, sid, "not a table for this id", flush=True)
            continue
        (raw / f"{sid}.csv").write_text(r.text)
        gaia_epoch.to_series(df).to_parquet(cache / f"{sid}.parquet", index=False)
        print(k, sid, len(df), flush=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
