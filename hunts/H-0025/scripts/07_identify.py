"""Who the candidates are: Gaia DR3 (nearest star, blends, HR diagram), VSX, and the Librarian for confirmed events.

    uv run python hunts/H-0025/scripts/07_identify.py gaia        # every candidate and control -> work/gaia.csv
    uv run python hunts/H-0025/scripts/07_identify.py librarian   # confirmed and conflict events -> work/librarian.csv

A query that fails is written as `unavailable`; it is never read as "no neighbour" or "not catalogued".
Gaia ids are kept as strings.
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")


def gaia():
    from oddsky.data import gaia as g

    t = pd.read_csv(os.path.join(WORK, "vet_targets.csv"))
    path = os.path.join(WORK, "gaia.csv")
    done = pd.read_csv(path, dtype={"cntr": "int64", "gaia_id": str}) if os.path.exists(path) else pd.DataFrame()
    rows = done.to_dict("records") if len(done) else []
    have = {int(r["cntr"]) for r in rows if r["gaia_status"] == "ok"}
    rows = [r for r in rows if int(r["cntr"]) in have]
    for i, r in t.iterrows():
        if int(r.cntr) in have:
            continue
        row = {"cntr": int(r.cntr), "role": r.role, "gaia_status": "unavailable"}
        try:
            df, prov = g.cone(float(r.ra), float(r.dec), 8.0)
            row["gaia_status"] = "ok"
            row["gaia_archive"] = prov.archive
            row["n_within_8"] = int(len(df))
            near = df[df.sep_arcsec < 3.0]
            if len(near):
                s = near.iloc[0]
                others = df[(df.source_id != s.source_id) & (df.sep_arcsec < 6.0)]
                plx, gmag = float(s.parallax), float(s.phot_g_mean_mag)
                row.update(gaia_id=str(int(s.source_id)), sep=round(float(s.sep_arcsec), 3), g=gmag, bp_rp=float(s.bp_rp),
                           parallax=plx, parallax_over_error=float(s.parallax_over_error), ruwe=float(s.ruwe),
                           teff=float(s.teff_gspphot), var_flag=str(s.phot_variable_flag), nss=int(s.non_single_star),
                           abs_g=round(gmag + 5 * np.log10(plx / 100.0), 2) if plx > 0 and s.parallax_over_error > 5 else np.nan,
                           blend=bool((others.phot_g_mean_mag < gmag + 3.0).any()),
                           brightest_other_dg=round(float(others.phot_g_mean_mag.min() - gmag), 2) if len(others) else np.nan)
        except Exception as e:  # noqa: BLE001
            row["note"] = f"{type(e).__name__}: {str(e)[:100]}"
        rows.append(row)
        if i % 20 == 0:
            print(i, len(t), row.get("gaia_status"), row.get("gaia_id"), flush=True)
            pd.DataFrame(rows).to_csv(path, index=False)
        time.sleep(0.2)
    out = pd.DataFrame(rows)
    out.to_csv(path, index=False)
    print(out.groupby("role").gaia_status.value_counts().to_string())


def librarian():
    v = pd.read_csv(os.path.join(WORK, "vetting.csv"))
    v = v[(v.role == "candidate") & (v.verdict.isin(["confirmed_long", "confirmed_brief", "conflict"]) | (v.bracket == "seen"))]
    rows = []
    for _, r in v.iterrows():
        if os.path.exists(os.path.join(WORK, "librarian", f"{int(r.cntr)}.txt")):
            text = open(os.path.join(WORK, "librarian", f"{int(r.cntr)}.txt")).read()
            if text.strip():      # kept even when "Not final": SIMBAD was down on 2026-11-29; delete the file to ask again
                rows.append({"cntr": int(r.cntr), "returncode": 0, "first_line": text.splitlines()[0][:300]})
                continue
        p = subprocess.run(["uv", "run", "oddsky", "librarian", f"{r.ra:.6f}", f"{r.dec:.6f}", "--epoch", "2010.5"],
                           capture_output=True, text=True, timeout=600)
        text = (p.stdout or "").strip()
        with open(os.path.join(WORK, "librarian", f"{int(r.cntr)}.txt"), "w") as fh:
            fh.write(text + ("\n--- stderr ---\n" + p.stderr[-2000:] if p.returncode else ""))
        first = text.splitlines()[0] if text else ""
        rows.append({"cntr": int(r.cntr), "returncode": p.returncode, "first_line": first[:300]})
        print(int(r.cntr), first[:200], flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(WORK, "librarian.csv"), index=False)


if __name__ == "__main__":
    os.makedirs(os.path.join(WORK, "librarian"), exist_ok=True)
    {"gaia": gaia, "librarian": librarian}[sys.argv[1]]()
    json.dumps({})
