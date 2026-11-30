"""Positive control of the vetting (amendment A1): OS-0014 through the same fetch and grading, per survey.

    uv run python hunts/H-0025/scripts/06_vet_control_os0014.py   ->  work/vet_control_os0014.json

Uses the event row of OS-0014 from work/candidates.csv (or, before the run finished, from a local pixel run).
"""
import importlib.util
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("vet", os.path.join(HERE, "04_vet.py"))
vet = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vet)
CNTR = 2779036401351050434


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "work", "candidates.csv")
    c = pd.read_parquet(src) if src.endswith(".parquet") else pd.read_csv(src)
    e = c[c.cntr == CNTR].iloc[0].copy()
    e["role"] = "candidate"
    out = {"cntr": str(CNTR), "t_first": float(e.t_first), "t_prev": float(e.t_prev), "t_next": float(e.t_next)}
    by = {}
    for survey, name in (("ztf", "ZTF"), ("asassn", "ASAS-SN"), ("atlas", "ATLAS")):
        if survey == "atlas":
            vet.fetch_atlas(pd.DataFrame([e]), max_wait_s=3 * 3600)
            base = f"{vet.CACHE}/atlas/{CNTR}"
            status = json.load(open(base + ".json"))["status"]
            df = pd.read_parquet(base + ".parquet") if status == "ok" else pd.DataFrame()
        else:
            df, status = vet.fetch_one(survey, float(e.ra), float(e.dec))
        counts = vet.grade_series(df, name, e) if status == "ok" else {}
        by[survey] = vet.verdict(counts) if status == "ok" else "untested"
        out[survey] = {"status": status, "rows": int(len(df)), "verdict": by[survey],
                       "bracket": vet.bracket(counts) if status == "ok" else "untested", **counts}
        print(survey, out[survey], flush=True)
    out["verdict"] = vet.combine(by)
    with open(os.path.join(HERE, "..", "work", "vet_control_os0014.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(out["verdict"])


if __name__ == "__main__":
    main()
