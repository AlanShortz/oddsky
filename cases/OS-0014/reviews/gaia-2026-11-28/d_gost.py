"""Referee: GOST re-fetched independently for the target and its 6 nearest G 11-14 control stars (from the investigator's
table, positions only). One request at a time. Raw exports in gost/."""
import re, time, sys
from pathlib import Path
import httpx, pandas as pd
B = "https://gaia.esac.esa.int/gost/"
OUT = Path("cases/OS-0014/reviews/gaia-2026-11-28/gost"); OUT.mkdir(exist_ok=True)
m = pd.read_csv("cases/OS-0014/data/external/gaia_bookkeeping.csv")
SID = 6733428488637673984
ctl = m[(m.source_id != SID) & m.phot_g_mean_mag.between(11, 14)].sort_values("sep_deg").head(6)
targets = [(SID, 278.27585, -36.12034)] + [(int(r.source_id), r.ra, r.dec) for r in ctl.itertuples()]
for sid, ra, dec in targets:
    f = OUT / f"gost_{sid}.csv"
    if f.exists(): continue
    c = httpx.Client(timeout=180, follow_redirects=True, headers={"User-Agent": "oddsky-referee/0.3 (open-source astronomy)"})
    c.get(B + "index.jsp")
    form = {"inputmode": "single", "serviceCode": "1", "srcname": f"s{sid}", "srcra": f"{ra:.6f}", "srcdec": f"{dec:.6f}",
            "from": "2014-07-25T10:32:00", "to": "2020-01-21T00:00:00"}
    r = c.post(B + "GostServlet", files={k: (None, v) for k, v in form.items()})
    ok = False
    for _ in range(60):
        time.sleep(5)
        page = c.get(B + "result.jsp").text
        links = re.findall(r'href="(export\.jsp\?[^"]*format=csv)"', page, flags=re.I)
        if links:
            r = c.get(B + links[-1].lstrip("/").removeprefix("gost/"))
            if r.text.lstrip().startswith("<"): break
            f.write_bytes(r.content); ok = True; break
    print(sid, ra, dec, "ok" if ok else "UNAVAILABLE", flush=True)
    time.sleep(3)
