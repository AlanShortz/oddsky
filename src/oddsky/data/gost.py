"""GOST, ESA's Gaia Observation Forecast Tool (https://gaia.esac.esa.int/gost/): when the commanded scanning law takes a
position across a field of view.

GOST forecasts; it does not say a transit was observed, downlinked or kept. Its own page (read 2026-11-29) says it "does
not take into account operational activities preventing nominal observations nor matters like, e.g., the gaps between
CCDs on the Focal Plane" and that "the probability of the data of the target being received on the ground at the
indicated time is about 80%". Hunt H-0026 measures that number against DR3.

The form takes one position, or a CSV of up to 10,000 (name, ra, dec in degrees). A job is tied to the session cookie:
submit, poll `result.jsp` for the export link, fetch the CSV. The export is returned unchanged; parse it with
`oddsky.analysis.absence.parse_gost`.
"""

from __future__ import annotations

import re
import time

import httpx

from .http import UA, ArchiveUnavailable

BASE = "https://gaia.esac.esa.int/gost/"
MISSION_START = "2014-07-25T10:32:00"
DR4_END = "2020-01-21T00:00:00"
MAX_TARGETS = 10000


def forecast(targets: list[tuple[str, float, float]], t_from: str = MISSION_START, t_to: str = DR4_END, *,
             poll_s: float = 5.0, max_wait_s: float = 900.0, client: httpx.Client | None = None,
             sleep=time.sleep) -> str:
    """The raw CSV export for `targets` [(name, ra_deg, dec_deg)] between two UTC times. Names must not contain commas.
    Raises `ArchiveUnavailable` if GOST answers with a page instead of a table or gives no export link in time: that is
    never "no transits"."""
    if not targets:
        raise ValueError("no targets")
    if len(targets) > MAX_TARGETS:
        raise ValueError(f"GOST takes at most {MAX_TARGETS} positions per file")
    c = client or httpx.Client(timeout=300, follow_redirects=True, headers={"User-Agent": UA})
    try:
        c.get(BASE + "index.jsp")
        form = {"serviceCode": "1", "from": t_from, "to": t_to}
        if len(targets) == 1:
            name, ra, dec = targets[0]
            form.update(inputmode="single", srcname=str(name), srcra=f"{ra:.8f}", srcdec=f"{dec:.8f}")
            files = {k: (None, v) for k, v in form.items()}
        else:
            body = "".join(f"{str(n).replace(',', '_')},{ra:.8f},{dec:.8f}\n" for n, ra, dec in targets)
            form.update(inputmode="file", srcname="", srcra="0.0", srcdec="0.0")
            files = {k: (None, v) for k, v in form.items()}
            files["csvfilename"] = ("targets.csv", body.encode(), "text/csv")
        r = c.post(BASE + "GostServlet", files=files)
        note = re.sub(r"\s+", " ", r.text.strip())[:160]
        if r.status_code != 200 or "ubmit" not in r.text:
            raise ArchiveUnavailable(f"GOST did not accept the request (HTTP {r.status_code}): {note!r}")
        t0 = time.monotonic()
        while time.monotonic() - t0 < max_wait_s:
            sleep(poll_s)
            page = c.get(BASE + "result.jsp").text
            links = re.findall(r'href="(export\.jsp\?[^"]*format=csv)"', page, flags=re.I)
            if links:
                r = c.get(BASE + links[-1].lstrip("/").removeprefix("gost/"))
                if r.status_code != 200 or r.text.lstrip().startswith("<") or "ObservationTimeAtGaia" not in r.text[:600]:
                    raise ArchiveUnavailable(f"GOST answered with a page, not a table: {r.text[:120]!r}")
                return r.text
    except httpx.HTTPError as e:
        raise ArchiveUnavailable(f"GOST unreachable: {type(e).__name__}: {e}") from e
    raise ArchiveUnavailable(f"GOST gave no export link within {max_wait_s:.0f} s ({note!r})")
