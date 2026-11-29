"""OS-0014: did Gaia cross the star during the 2017 occultation, and what did its catalogue do with those transits?

The scanning law (scripts/os0014_gost.py) predicts transits; the catalogues count the transits they matched to each
source (DR2: matched_observations, to 23 May 2016; DR3: matched_transits, to 28 May 2017). The difference is how many
transits of the added year were matched. For field stars it should equal what the scanning law predicts for the field;
for a star that was six magnitudes fainter during some of them it should fall short by that number.

    uv run python scripts/os0014_gaia_bookkeeping.py

Asks a Gaia mirror (the ESA archive is closed before DR4). Writes cases/OS-0014/data/external/gaia_bookkeeping.csv
(every star with G < 15 within 0.4 degrees: the control sample) and prints the comparison.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from oddsky.data import gaia

OUT = Path("cases/OS-0014/data/external")
SID, RA, DEC, R_DEG = 6733428488637673984, 278.27585, -36.12034, 0.4
DR2_END, DR3_END = 57531.0, 57901.0
EVENT = (57831.0, 57927.0)     # fainter than normal (case claim C28)
DEEP = (57839.0, 57912.0)      # ASAS-SN non-detections and ATLAS < 1% of normal flux (C23, C27)


def main() -> None:
    cone = f"1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{RA},{DEC},{R_DEG}))"
    d3 = gaia.adql("SELECT source_id, ra, dec, phot_g_mean_mag, phot_g_n_obs, matched_transits, astrometric_matched_transits, "
                   "new_matched_transits, matched_transits_removed, visibility_periods_used, "
                   f"duplicated_source, phot_variable_flag, ruwe FROM gaiadr3.gaia_source WHERE {cone} AND phot_g_mean_mag < 15",
                   timeout=300)
    d2 = gaia.adql("SELECT source_id AS dr2_source_id, phot_g_mean_mag AS dr2_g, phot_g_n_obs AS dr2_n_obs, matched_observations, "
                   "visibility_periods_used AS dr2_visibility_periods, "
                   f"duplicated_source AS dr2_duplicated FROM gaiadr2.gaia_source WHERE {cone} AND phot_g_mean_mag < 15.5",
                   timeout=300)
    print("answered by:", d3.attrs.get("archive"), "|", len(d3), "DR3 stars,", len(d2), "DR2 stars")
    # same id in both releases (true for the target and for most bright stars); others are left out, not guessed
    m = d3.merge(d2, left_on="source_id", right_on="dr2_source_id", how="inner")
    m["added_transits"] = m.matched_transits - m.matched_observations
    m["added_ccd_obs"] = m.phot_g_n_obs - m.dr2_n_obs
    m["sep_deg"] = np.hypot((m.ra - RA) * np.cos(np.radians(DEC)), m.dec - DEC)
    OUT.mkdir(parents=True, exist_ok=True)
    m.to_csv(OUT / "gaia_bookkeeping.csv", index=False)

    g = pd.read_csv(OUT / "gost_2014_2020.csv", skipinitialspace=True)
    g.columns = [c.strip() for c in g.columns]
    t = g["ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]"] - 2400000.5
    pred = {"to DR2 end": int((t <= DR2_END).sum()), "added year": int(((t > DR2_END) & (t <= DR3_END)).sum()),
            "added year, in the event": int(((t > DR2_END) & (t <= DR3_END) & t.between(*EVENT)).sum()),
            "added year, deep phase": int(((t > DR2_END) & (t <= DR3_END) & t.between(*DEEP)).sum())}
    print("scanning law, at the target's position:", pred)

    tgt = m[m.source_id == SID].iloc[0]

    # Visibility periods: groups of transits separated by more than four days that entered the astrometric solution.
    def periods(x: np.ndarray) -> int:
        x = np.sort(x)
        return 1 + int((np.diff(x) > 4.0).sum()) if len(x) else 0

    tt = np.sort(t.to_numpy())
    to_dr2, to_dr3 = tt[tt <= DR2_END], tt[tt <= DR3_END]
    added = tt[(tt > DR2_END) & (tt <= DR3_END)]
    in_event = (added >= EVENT[0]) & (added <= EVENT[1])
    print(f"visibility periods: DR2 used {tgt.dr2_visibility_periods}, scanning law predicts {periods(to_dr2)}; "
          f"DR3 used {tgt.visibility_periods_used}, scanning law predicts {periods(to_dr3)}, "
          f"{periods(np.concatenate([to_dr2, added[~in_event]]))} without the event's transits")
    # how many ways of keeping some of the added-year transits give the catalogue's number of periods
    from itertools import combinations
    want = int(tgt.visibility_periods_used)
    ways = [keep for k in range(len(added) + 1) for keep in combinations(range(len(added)), k)
            if periods(np.concatenate([to_dr2, added[list(keep)]])) == want]
    lost_event = [int(in_event.sum() - in_event[list(keep)].sum()) for keep in ways]
    print(f"   {len(ways)} subsets of the {len(added)} added-year transits give {want} periods; in them between "
          f"{min(lost_event)} and {max(lost_event)} of the {int(in_event.sum())} event transits are missing "
          f"(the period count alone does not say which transits were lost)")
    print(f"DR3's own bookkeeping for the target: new_matched_transits {tgt.new_matched_transits}, "
          f"matched_transits_removed {tgt.matched_transits_removed}")
    ctl = m[(m.source_id != SID) & m.phot_g_mean_mag.between(11, 14) & (m.sep_deg < 0.25)]
    print(f"target: matched to DR2 end {tgt.matched_observations}, to DR3 end {tgt.matched_transits}, added {tgt.added_transits}; "
          f"G CCD observations added {tgt.added_ccd_obs}; duplicated_source DR2 {tgt.dr2_duplicated} -> DR3 {tgt.duplicated_source}")
    a = ctl.added_transits
    print(f"controls (G 11-14 within 0.25 deg, n = {len(ctl)}): added transits median {a.median():.0f}, "
          f"quartiles {a.quantile(.25):.0f}-{a.quantile(.75):.0f}, min {a.min()}, max {a.max()}; "
          f"{int((a <= tgt.added_transits).sum())} of {len(ctl)} added as few as the target or fewer")
    print("   distribution:", a.value_counts().sort_index().to_dict())
    print(f"controls: matched to DR2 end median {ctl.matched_observations.median():.0f} (target {tgt.matched_observations}); "
          f"added G CCD observations median {ctl.added_ccd_obs.median():.0f} (target {tgt.added_ccd_obs})")
    near = ctl[ctl.sep_deg < 0.08]
    print(f"nearest controls (< 0.08 deg, n = {len(near)}): added transits {sorted(near.added_transits.tolist())}")
    print(f"controls whose duplicated_source flag turned on between DR2 and DR3: "
          f"{int((ctl.duplicated_source.astype(str).str.lower().isin(['true', '1']) & ~ctl.dr2_duplicated.astype(str).str.lower().isin(['true', '1'])).sum())} of {len(ctl)}")


if __name__ == "__main__":
    main()
