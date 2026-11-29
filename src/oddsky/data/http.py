"""One polite HTTP client with retries. Archives are shared public infrastructure."""

from __future__ import annotations

import html
import logging
import re
import time

import httpx

log = logging.getLogger("oddsky")

UA = "oddsky/0.3 (+https://github.com/AlanShortz/oddsky; open-source astronomy)"


class ArchiveUnavailable(RuntimeError):
    """The archive did not answer the question. Never a negative result: a caller that catches this records
    `unavailable` (or `untested`), not `empty`."""


_TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
_TAGS = re.compile(r"<(script|style)\b.*?</\1>|<[^>]+>", re.I | re.S)


def web_page(r: httpx.Response) -> str | None:
    """If the response is a web page (a maintenance notice, a login form, a captcha) return a line describing it, else
    None. Archives answer queries with tables; a page with HTTP 200 is an outage that looks like success. The ESA Gaia
    archive did exactly this from 25 Nov 2026 ("temporarily unavailable due to preparations for DR4"), and depending on
    the page's markup a CSV reader either fails with a parser error or returns an empty table, which reads as "no
    neighbours" or "no epoch photometry"."""
    head = r.content[:2048].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    is_page = head.startswith((b"<!doctype html", b"<html")) or (
        "html" in r.headers.get("content-type", "").lower() and b"<" in head[:200])
    if not is_page:
        return None
    text = r.text
    m = _TITLE.search(text)
    title = html.unescape(m.group(1)).strip() if m else ""
    body = " ".join(html.unescape(_TAGS.sub(" ", text)).split())
    if title and body.startswith(title):
        body = body[len(title):].strip()
    return (f"{title}: " if title else "") + body[:200]


def request(method: str, url: str, *, retries: int = 3, timeout: float = 120.0, headers: dict | None = None,
            html_ok: bool = False, **kw) -> httpx.Response:
    """One request with retries. Raises `ArchiveUnavailable` when the archive cannot be reached, keeps failing, or answers
    with a web page where data were asked for (`html_ok=True` for the rare caller that wants a page)."""
    last: Exception | None = None
    for attempt in range(retries):
        try:
            r = httpx.request(method, url, timeout=timeout, headers={"User-Agent": UA, **(headers or {})}, follow_redirects=True, **kw)
            if r.status_code >= 500:
                raise httpx.HTTPStatusError(f"{r.status_code}", request=r.request, response=r)
            if 400 <= r.status_code < 500 and r.status_code not in (408, 425, 429):
                # the request itself was refused (a malformed query, a table this server does not hold): asking again
                # will not change it, and the reason is in the body
                reason = " ".join(html.unescape(_TAGS.sub(" ", r.text)).split())[:300]
                raise ArchiveUnavailable(f"{httpx.URL(url).host} refused the request (HTTP {r.status_code}): {reason}")
            r.raise_for_status()
            if not html_ok and (page := web_page(r)) is not None:
                # not retried: a notice page does not change in the next few seconds
                raise ArchiveUnavailable(f"{httpx.URL(url).host} answered with a web page, not data: {page!r}")
            return r
        except ArchiveUnavailable:
            raise
        except (httpx.HTTPError, httpx.TimeoutException) as e:
            last = e
            wait = 2 ** attempt * 2
            log.warning("%s %s failed (%s); retry in %ss", method, url, e, wait)
            time.sleep(wait)
    raise ArchiveUnavailable(f"{url} unavailable after {retries} attempts: {last}")
