"""Referee: column descriptions as served by the mirror's TAP_SCHEMA (the ESA documentation site is closed)."""
import httpx, io, pandas as pd
pd.set_option("display.max_colwidth", None); pd.set_option("display.width", 250)
cols = "('matched_observations','matched_transits','new_matched_transits','matched_transits_removed','visibility_periods_used','duplicated_source','phot_g_n_obs','astrometric_n_obs_al','astrometric_matched_observations','astrometric_matched_transits','phot_bp_n_obs')"
for t in ("gaiadr2.gaia_source", "gaiadr3.gaia_source"):
    r = httpx.post("https://gaia.ari.uni-heidelberg.de/tap/sync", timeout=120, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv",
        QUERY=f"SELECT column_name, description FROM tap_schema.columns WHERE table_name='{t}' AND column_name IN {cols}"))
    print(t, r.status_code)
    try:
        df = pd.read_csv(io.StringIO(r.text)); df.to_csv(f"cases/OS-0014/reviews/gaia-2026-11-28/docs/tapschema_{t}.csv", index=False)
        for _, x in df.iterrows(): print(" *", x.column_name, "::", x.description)
    except Exception as e: print(r.text[:500], e)
