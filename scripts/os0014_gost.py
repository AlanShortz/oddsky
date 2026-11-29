"""OS-0014: when did Gaia's scanning law take the star across a field of view during the 2017 occultation?

GOST (https://gaia.esac.esa.int/gost/) predicts transits from the commanded scanning law; it does not say that a transit
was observed, downlinked or kept. Writes the raw export to cases/OS-0014/data/external/gost_2014_2020.csv unchanged.

    uv run python scripts/os0014_gost.py
"""

import re
import time
from pathlib import Path

import httpx

B = "https://gaia.esac.esa.int/gost/"
OUT = Path("cases/OS-0014/data/external/gost_2014_2020.csv")
RA, DEC = 278.27585, -36.12034


def main() -> None:
    c = httpx.Client(timeout=180, follow_redirects=True, headers={"User-Agent": "oddsky/0.3 (open-source astronomy)"})
    c.get(B + "index.jsp")
    form = {"inputmode": "single", "serviceCode": "1", "srcname": "OS-0014", "srcra": f"{RA}", "srcdec": f"{DEC}",
            "from": "2014-07-25T10:32:00", "to": "2020-01-21T00:00:00"}
    r = c.post(B + "GostServlet", files={k: (None, v) for k, v in form.items()})
    print("submit:", r.status_code, re.sub(r"\s+", " ", r.text.strip())[:160])
    for _ in range(60):
        time.sleep(5)
        page = c.get(B + "result.jsp").text
        links = re.findall(r'href="(export\.jsp\?[^"]*format=csv)"', page, flags=re.I)
        if links:
            r = c.get(B + links[-1].lstrip("/").removeprefix("gost/"))
            if r.text.lstrip().startswith("<"):
                raise SystemExit(f"GOST answered with a page, not a table: {r.text[:120]!r}")
            OUT.write_bytes(r.content)
            print("export", r.status_code, len(r.content), "bytes ->", OUT, "rows", r.text.count("\n") - 1)
            return
    raise SystemExit("GOST gave no export link: unavailable, not 'no transits'")


if __name__ == "__main__":
    main()
