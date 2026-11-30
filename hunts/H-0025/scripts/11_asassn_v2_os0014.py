"""Why does ASAS-SN Sky Patrol v2 show OS-0014 steady through its 2017 occultation? A look at its neighbours.

    uv run python hunts/H-0025/scripts/11_asassn_v2_os0014.py   ->  work/asassn_v2_os0014.json

Pulls every Sky Patrol v2 source within 4 arcmin of OS-0014 and compares, on the images taken during the event
(MJD 57839-57911), the V magnitudes v2 gives for OS-0014 with those it gives for each neighbour. If v2's series for
OS-0014 is another star's photometry, a neighbour will carry the same numbers; if it is a constant plus noise, its
scatter will not follow the images' depth. Nothing here is assumed about the cause.
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RA, DEC = 278.27585, -36.12034
T0, T1 = 57839.0, 57912.0


def main():
    from pyasassn.client import SkyPatrolClient

    c = SkyPatrolClient()
    cat = c.cone_search(RA, DEC, 240, units="arcsec", download=False)
    cat["sep"] = np.hypot((cat.ra_deg - RA) * np.cos(np.radians(DEC)), cat.dec_deg - DEC) * 3600
    d = c.cone_search(RA, DEC, 240, units="arcsec", download=True, threads=2).data
    d["mjd"] = d.jd - 2400000.5
    v = d[(d.phot_filter == "V") & (d.quality == "G")]
    tid = int(cat.sort_values("sep").asas_sn_id.iloc[0])
    med = v.groupby("asas_sn_id").mag.median()
    ev = v[(v.mjd > T0) & (v.mjd < T1)]
    tgt = ev[ev.asas_sn_id == tid].set_index("image_id")
    rows = []
    for sid, g in ev.groupby("asas_sn_id"):
        g = g.set_index("image_id")
        j = tgt.join(g, rsuffix="_n", how="inner")
        if sid == tid or len(j) < 5:
            continue
        rows.append({"asas_sn_id": str(sid), "sep_arcsec": round(float(cat[cat.asas_sn_id == sid].sep.iloc[0]), 1),
                     "v_median": round(float(med[sid]), 3), "n_common": int(len(j)),
                     "identical_mags": int((np.abs(j.mag - j.mag_n) < 1e-4).sum()),
                     "event_minus_median": round(float(g.mag.median() - med[sid]), 3),
                     "corr_with_target": round(float(np.corrcoef(j.mag - j.mag.mean(), j.mag_n - j.mag_n.mean())[0, 1]), 2)})
    out = {"target_asas_sn_id": str(tid), "target_sep_arcsec": round(float(cat.sep.min()), 2),
           "target_v_median_all": round(float(med[tid]), 3),
           "target_v_median_event": round(float(tgt.mag.median()), 3), "target_points_event": int(len(tgt)),
           "target_event_scatter": round(float(tgt.mag.std()), 4), "target_cameras_V": sorted(v[v.asas_sn_id == tid].camera.unique()),
           "target_fwhm_median_event": float(pd.to_numeric(tgt.fwhm).median()), "target_limit_median_event": float(pd.to_numeric(tgt.limit).median()),
           "sources_in_cone": int(len(cat)), "neighbours": sorted(rows, key=lambda r: r["sep_arcsec"])}
    with open(os.path.join(HERE, "..", "work", "asassn_v2_os0014.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "neighbours"}, indent=1))
    print(pd.DataFrame(out["neighbours"]).to_string())


if __name__ == "__main__":
    main()
