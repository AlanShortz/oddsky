"""A small client for anonymous asynchronous ADQL jobs on the Potsdam mirror of the Gaia archive (gaia.aip.de), which
answers when ESA's anonymous TAP returns HTTP 429. One job at a time, polled every few seconds.

    python hunts/H-0028/scripts/tap.py "SELECT TOP 5 source_id FROM gaiadr4.gaia_source" out.csv
"""

from __future__ import annotations

import sys
import time

import httpx

TAP = "https://gaia.aip.de/tap/async"


def query(adql: str, timeout: float = 600.0) -> str:
    with httpx.Client(timeout=120, follow_redirects=True, headers={"User-Agent": "oddsky-research"}) as c:
        r = c.post(TAP, data={"QUERY": adql, "LANG": "ADQL", "PHASE": "RUN", "RESPONSEFORMAT": "csv"})
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:600]}")
        job = str(r.url)
        t0 = time.time()
        while True:
            phase = c.get(job + "/phase").text.strip()
            if phase == "COMPLETED":
                return c.get(job + "/results/result").text
            if phase in ("ERROR", "ABORTED"):
                raise RuntimeError(f"{phase}: {c.get(job + '/error').text[:500]}")
            if time.time() - t0 > timeout:
                raise TimeoutError(job)
            time.sleep(3)


if __name__ == "__main__":
    text = query(sys.argv[1])
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(text)
    else:
        print(text)
