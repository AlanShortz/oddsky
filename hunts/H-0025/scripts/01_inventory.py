"""Inventory of every existing table of infrared fade candidates, and what each selection kept.

Reads the per-pixel event and census tables of run sky3lens (H-0008) and sky4long (H-0009) from the local copies in
~/oddsky-runs, the H-0007 and H-0016 work tables, and writes hunts/H-0025/work/inventory.json.
"""
import glob
import json
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RUNS = os.path.expanduser("~/oddsky-runs")


def cat(pattern):
    fs = sorted(glob.glob(pattern))
    parts = [pd.read_parquet(f) for f in fs]
    parts = [p for p in parts if len(p)]
    return (pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()), len(fs)


def main():
    out = {}
    ev, nf = cat(f"{RUNS}/h0008/events/*.parquet")
    cs, _ = cat(f"{RUNS}/h0008/census/*.parquet")
    fade = ev[ev.kind == "fade"]
    out["sky3lens"] = {
        "pixels": nf, "stars_searched": int(cs.n.sum()), "events": int(len(ev)), "fades": int(len(fade)),
        "fades_not_edge": int((~fade.edge).sum()), "fades_edge": int(fade.edge.sum()),
        "fades_nhit": {str(k): int(v) for k, v in fade.nhit.value_counts().sort_index().items()},
        "fade_dw1_quantiles_0_50_90_99_100": [round(float(x), 3) for x in fade.dw1.quantile([0, 0.5, 0.9, 0.99, 1])],
        "fades_dw1_ge_0.5": int((fade.dw1 >= 0.5).sum()), "fades_dw1_ge_1.0": int((fade.dw1 >= 1.0).sum()),
        "stars_w1_8_13.5": int(cs[(cs.w1bin > 8) & (cs.w1bin <= 13.5)].n.sum()),
        "light_curves_stored": "event stars only",
    }
    ev4, nf4 = cat(f"{RUNS}/h0009/events/*.parquet")
    cs4, _ = cat(f"{RUNS}/h0009/census/*.parquet")
    out["sky4long"] = {"pixels": nf4, "stars_searched": int(cs4.n.sum()), "events": int(len(ev4)), "fades": 0,
                       "note": "detect_long records brightenings only; it has no fade branch",
                       "dw1_min": float(ev4.dw1.min()), "dw1_max": float(ev4.dw1.max())}
    for name, path in (("h0007_pass2_lens_events", "hunts/H-0007/work/lens_events.csv"),
                       ("h0007_pass1_novsx", "hunts/H-0007/work/novsx.csv"),
                       ("h0007_pass3_faint_events", "hunts/H-0007/work/faint_events.csv")):
        p = os.path.join(REPO, path)
        if os.path.exists(p):
            d = pd.read_csv(p, dtype=str)
            out[name] = {"rows": len(d)}
            for c in ("kind", "sign", "type"):
                if c in d:
                    out[name][c] = d[c].value_counts().to_dict()
            for c in ("dw1", "d1"):
                if c in d:
                    out[name]["fainter_rows"] = int((d[c].astype(float) > 0).sum())
    for f in ("fades_all", "fades_clean", "fades_classified", "fades_unclassified", "fades_frames", "fades_ztf"):
        p = f"{RUNS}/h0016/{f}.csv"
        if os.path.exists(p):
            out[f"h0016_{f}"] = {"rows": len(pd.read_csv(p, dtype=str))}
    with open(os.path.join(HERE, "..", "work", "inventory.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
