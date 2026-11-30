"""List the links (and sizes, where the index gives them) of public archive directories.

    uv run python hunts/H-0027/scripts/00_probe.py URL [URL ...] [--grep PATTERN]

Used on 2026-11-29 to find which surveys actually publish their artificial-star tables (work/probe.txt).
"""

from __future__ import annotations

import re
import sys

import httpx

UA = {"User-Agent": "Mozilla/5.0 (research client)"}


def main() -> None:
    args = sys.argv[1:]
    pat = None
    if "--grep" in args:
        i = args.index("--grep")
        pat = re.compile(args[i + 1], re.I)
        del args[i:i + 2]
    for url in args:
        try:
            r = httpx.get(url, headers=UA, timeout=120.0, follow_redirects=True)
        except httpx.HTTPError as e:
            print(f"== {url}\n   unavailable: {e!r}")
            continue
        print(f"== {url}  [{r.status_code}, {len(r.content)} bytes, {r.headers.get('content-type', '')}]")
        if "html" not in r.headers.get("content-type", ""):
            print(r.text[:6000])
            continue
        rows = re.findall(r'href="([^"?][^"]*)"[^>]*>[^<]*</a>\s*(?:</td>\s*<td[^>]*>)?\s*([^<\n]*?(?:</td>\s*<td[^>]*>\s*[^<\n]*)?)\s*(?:<|\n)', r.text)
        n = 0
        for href, rest in rows:
            if pat and not pat.search(href):
                continue
            n += 1
            if n <= 400:
                print("  ", href, re.sub(r"<[^>]*>|\s+", " ", rest).strip())
        print(f"   {n} links" + (f" matching {pat.pattern}" if pat else ""))


if __name__ == "__main__":
    main()
