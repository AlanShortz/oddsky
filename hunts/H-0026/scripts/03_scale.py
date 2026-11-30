"""H-0026 step 3: the arithmetic behind SCALE.md, so that every number in it comes from work/scale.json.

    uv run python hunts/H-0026/scripts/03_scale.py

Inputs are of three kinds, kept apart in the output: `esa` (read on https://www.cosmos.esa.int/web/gaia/dr4 on
2026-11-29: row counts and volumes of the DR4 tables), `measured` (this hunt's DR3 rehearsal), and `assumed` (prices
and rates nobody can know before the release; each is one line to change).
"""

from __future__ import annotations

import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[1] / "work"

ESA = {  # https://www.cosmos.esa.int/web/gaia/dr4, "Summary of expected tables", fetched 2026-11-29
    "epoch_photometry_rows": 121_845_163_512, "epoch_photometry_tb": 7.2,
    "onboard_rows": 154_760_472_468, "onboard_tb": 1.9,
    "all_source_rows": 2_793_009_568, "all_source_astrometry_gb": 610, "all_source_photometry_gb": 755,
    "commanded_scan_law_rows": 17_327_341, "commanded_scan_law_mb": 985,
    "total_tb": 400, "datalink_ids_per_request": 5000,   # the last from the DataLink products page, same day
}
ASSUMED = {
    "n_stars": 37_000_000,                # stars brighter than G = 15 (the brief's figure; the release-day query replaces it)
    "transits_per_star": 75,              # 5.5 yr at about 14.6 field-of-view transits a year, 94% observed (this hunt)
    "datalink_s_per_request": 240,        # one 5,000-id request: unknown until tried; 60-900 s brackets it
    "datalink_parallel": 2,               # polite; the archive's own cap is said to be 5 jobs a user
    "csv_bytes_per_row": 180,             # DR3's bulk files are 157 bytes a row gzipped (74 GB, 11.75 M sources x ~40)
    "cdn_mb_per_s": 100,                  # total, over a few streams
    "parse_mb_per_s_per_core": 40,
    "spot_usd_per_vm_hour": 0.05,         # n2d-standard-4 spot, us-west1; UNVERIFIED (an aggregator lists 0.037)
    "small_vm_usd_per_hour": 0.02,        # e2-small on demand; UNVERIFIED
    "gcs_usd_per_gb_month": 0.020,        # UNVERIFIED
    "kept_bytes_per_row": 24,             # transit id, time, magnitude, flux error as Parquet
    "analysis_ms_per_star": 20,           # measured: `02_rehearsal.py fields`, 6.4 s for 309 stars on a laptop core
    "tap_cone_s": 20,                     # one on-board cone query on release week: unknown
}


def main() -> None:
    fields = json.loads((WORK / "rehearsal_fields.json").read_text())
    p = fields["loss_given_both_witnesses"]["rate"]
    r = fields["clustering"]["p_repeat"]["rate"]
    e, a = ESA, ASSUMED
    rows = a["n_stars"] * a["transits_per_star"]
    out: dict = {"esa": e, "assumed": a, "measured": {"p_loss": p, "p_repeat": r,
                                                      "gost_forecast_observed": fields["gost_forecast_observed_for_the_star"]["rate"],
                                                      "forecast_with_clock": fields["gost_forecast_with_comparison_stars_seen"]["rate"]}}
    out["size"] = {"rows_wanted": rows, "share_of_epoch_photometry_rows": round(rows / e["epoch_photometry_rows"], 4),
                   "bytes_per_row_in_esa_volume": round(e["epoch_photometry_tb"] * 1e12 / e["epoch_photometry_rows"], 1),
                   "onboard_bytes_per_row": round(e["onboard_tb"] * 1e12 / e["onboard_rows"], 1),
                   "kept_gb": round(rows * a["kept_bytes_per_row"] / 1e9, 1)}
    # false alarms from mundane losses alone, if DR4 loses transits as DR3 did
    fa = {}
    for k in (2, 3, 4, 5, 6):
        per_star = max(a["transits_per_star"] - k + 1, 0) * p * r ** (k - 1)
        fa[str(k)] = {"per_star": per_star, "all_sky": round(per_star * a["n_stars"])}
    out["false_runs_of_at_least_k_absences"] = fa
    # path A: DataLink, 5,000 ids a request
    n_req = -(-a["n_stars"] // e["datalink_ids_per_request"])
    days = n_req * a["datalink_s_per_request"] / a["datalink_parallel"] / 86400
    gb = rows * a["csv_bytes_per_row"] / 1e9
    out["path_datalink"] = {"requests": n_req, "days": round(days, 1), "days_if_60_s": round(n_req * 60 / a["datalink_parallel"] / 86400, 1),
                            "days_if_900_s": round(n_req * 900 / a["datalink_parallel"] / 86400, 1), "csv_gb_through_the_vm": round(gb),
                            "usd_vm": round(days * 24 * a["small_vm_usd_per_hour"], 2),
                            "usd_storage_first_month": round(out["size"]["kept_gb"] * a["gcs_usd_per_gb_month"], 2)}
    # path B: bulk files, the whole epoch photometry streamed and filtered
    tb = e["epoch_photometry_tb"]
    hours_net = tb * 1e6 / a["cdn_mb_per_s"] / 3600
    core_h = tb * 1e6 / a["parse_mb_per_s_per_core"] / 3600
    vm_h = core_h / 4 * 2         # 4 vCPU, half of them useful for single-threaded parsing next to gunzip
    out["path_bulk"] = {"tb_streamed": tb, "hours_of_download_at_assumed_rate": round(hours_net, 1), "core_hours": round(core_h),
                        "vm_hours": round(vm_h), "usd_compute": round(vm_h * a["spot_usd_per_vm_hour"], 2),
                        "usd_compute_if_10x_slower": round(10 * vm_h * a["spot_usd_per_vm_hour"], 2),
                        "usd_storage_first_month": round(out["size"]["kept_gb"] * a["gcs_usd_per_gb_month"], 2),
                        "usd_if_all_7.2_tb_were_kept_a_month": round(tb * 1000 * a["gcs_usd_per_gb_month"], 2)}
    # the on-board table for candidates only, by cone
    out["onboard_followup"] = {str(k): {"candidates": fa[str(k)]["all_sky"],
                                        "days_of_cone_queries": round(fa[str(k)]["all_sky"] * a["tap_cone_s"] / 86400, 1)} for k in (3, 4, 5)}
    out["onboard_bulk"] = {"tb": e["onboard_tb"], "core_hours": round(e["onboard_tb"] * 1e6 / a["parse_mb_per_s_per_core"] / 3600),
                           "usd_compute": round(e["onboard_tb"] * 1e6 / a["parse_mb_per_s_per_core"] / 3600 / 2 * a["spot_usd_per_vm_hour"], 2)}
    # the analysis itself: the rehearsal on 309 stars (58 expected transits each) took 6.4 s with file reading, 20 ms a star
    core_h = a["n_stars"] * a["analysis_ms_per_star"] / 1000 / 3600
    out["analysis"] = {"core_hours": round(core_h), "usd": round(core_h / 4 * a["spot_usd_per_vm_hour"], 2)}
    (WORK / "scale.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k not in ("esa", "assumed")}, indent=1))


if __name__ == "__main__":
    main()
