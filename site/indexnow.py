#!/usr/bin/env python3
"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver) that oddsky.ai's pages changed.

    python3 site/indexnow.py            # submits every URL in the live sitemap
    python3 site/indexnow.py URL ...    # submits just these

The key is the file web/<key>.txt, served at the site root, which proves the site asked. Run it after a deploy
that adds or changes pages; Bing shares IndexNow submissions with the other engines. Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

SITE = "https://oddsky.ai"
WEB = Path(__file__).resolve().parent.parent / "web"


def key() -> str:
    keys = [p.stem for p in WEB.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem) and p.read_text().strip() == p.stem]
    if len(keys) != 1:
        raise SystemExit(f"expected one IndexNow key file in web/, found {len(keys)}")
    return keys[0]


def sitemap_urls() -> list[str]:
    with urllib.request.urlopen(f"{SITE}/sitemap.xml", timeout=30) as r:
        return re.findall(r"<loc>([^<]+)</loc>", r.read().decode())


def main(argv: list[str]) -> None:
    k = key()
    urls = argv or sitemap_urls()
    body = json.dumps({"host": SITE.split("//")[1], "key": k, "keyLocation": f"{SITE}/{k}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"IndexNow: {r.status} for {len(urls)} URLs")


if __name__ == "__main__":
    main(sys.argv[1:])
