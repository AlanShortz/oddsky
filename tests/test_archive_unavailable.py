"""An archive that does not answer is never a negative result.

The ESA Gaia archive closed on 25 Nov 2026 to prepare DR4 and answered every query with HTTP 200 and a web page. These
tests hold the rule for the whole class: a page where a table was asked for is `ArchiveUnavailable`, a mirror may answer
for the releases it holds and for no other, and an epoch-photometry reply that is not a table is not "no data"."""

import httpx
import pandas as pd
import pytest

from oddsky.data import gaia, gaia_epoch, http
from oddsky.data.http import ArchiveUnavailable

NOTICE = ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta name=\"theme-color\" content=\"#060b1a\">\n"
          "<title>Gaia Science Archive</title><style>a{color:#fff}</style></head>\n<body><h1>Preparing for Gaia DR4</h1>"
          "<p>The Gaia Science Archive is temporarily unavailable, due to preparations for DR4.</p></body></html>")


def _resp(text, ctype="text/html; charset=UTF-8", status=200):
    return httpx.Response(status, text=text, headers={"content-type": ctype}, request=httpx.Request("POST", "https://x.test/tap"))


def test_a_web_page_is_recognised_and_a_table_is_not():
    assert "Preparing for Gaia DR4" in http.web_page(_resp(NOTICE))
    assert http.web_page(_resp(NOTICE, ctype="text/csv")) is not None           # wrong label, still a page
    assert http.web_page(_resp("source_id,ra\n1,2\n", ctype="text/csv")) is None
    assert http.web_page(_resp("source_id,note\n1,a<b\n", ctype="text/plain")) is None
    assert http.web_page(_resp('<?xml version="1.0"?><VOTABLE></VOTABLE>', ctype="application/x-votable+xml")) is None
    assert http.web_page(_resp('{"a": "<html>"}', ctype="application/json")) is None


def test_request_raises_unavailable_on_a_page_with_http_200(monkeypatch):
    calls = []
    monkeypatch.setattr(httpx, "request", lambda *a, **k: calls.append(1) or _resp(NOTICE))
    with pytest.raises(ArchiveUnavailable, match="web page"):
        http.request("POST", "https://x.test/tap")
    assert len(calls) == 1                                                       # a notice is not retried
    assert http.request("POST", "https://x.test/tap", html_ok=True).status_code == 200


def test_request_raises_unavailable_when_every_attempt_fails(monkeypatch):
    monkeypatch.setattr(http.time, "sleep", lambda s: None)
    monkeypatch.setattr(httpx, "request", lambda *a, **k: _resp("busy", status=503))
    with pytest.raises(ArchiveUnavailable):
        http.request("GET", "https://x.test/tap", retries=2)


def test_gaia_mirror_answers_dr3_and_never_another_release(monkeypatch):
    asked = []

    def fake(method, url, **k):
        asked.append(url)
        if url == gaia.TAP:
            raise ArchiveUnavailable("closed for DR4")
        return _resp("source_id,phot_g_mean_mag\n4047281037486358912,20.48\n", ctype="text/csv")

    monkeypatch.setattr(gaia, "request", fake)
    df = gaia.adql("SELECT source_id, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE source_id=4047281037486358912")
    assert df.attrs["archive"].startswith("ARI") and int(df.source_id.iloc[0]) == 4047281037486358912
    asked.clear()
    with pytest.raises(ArchiveUnavailable):                                      # DR4 from a DR3 mirror would be a wrong answer
        gaia.adql("SELECT source_id FROM gaiadr4.gaia_source WHERE source_id=1")
    assert asked == [gaia.TAP]
    with pytest.raises(ArchiveUnavailable):                                      # a join across releases: all must be mirrored
        gaia.adql("SELECT a.source_id FROM gaiadr3.gaia_source AS a JOIN gaiadr4.dr3_neighbourhood AS n ON n.dr3_source_id=a.source_id")


def test_cone_provenance_names_the_mirror(monkeypatch):
    def fake(method, url, **k):
        if url == gaia.TAP:
            raise ArchiveUnavailable("closed")
        return _resp("source_id,ra,dec,sep_arcsec\n1,10.0,-20.0,0.1\n", ctype="text/csv")

    monkeypatch.setattr(gaia, "request", fake)
    df, prov = gaia.cone(10.0, -20.0)
    assert len(df) == 1 and "mirror" in prov.archive and prov.notes


def test_when_nobody_answers_the_cone_raises_instead_of_reporting_no_neighbours(monkeypatch):
    def fake(*a, **k):
        raise ArchiveUnavailable("closed")

    monkeypatch.setattr(gaia, "request", fake)
    with pytest.raises(ArchiveUnavailable):
        gaia.cone(10.0, -20.0)


def test_epoch_reply_that_is_not_a_table_is_not_read_as_no_data(monkeypatch):
    monkeypatch.setattr(gaia_epoch, "request", lambda *a, **k: _resp("Release 'Gaia DR4' not found\n", ctype="text/plain"))
    with pytest.raises(ArchiveUnavailable):
        gaia_epoch._fetch_release([1], 50, "Gaia DR3")
    # a table with no rows is a real answer: the source has no epoch photometry
    monkeypatch.setattr(gaia_epoch, "request", lambda *a, **k: _resp("source_id,transit_id\n", ctype="text/csv"))
    assert gaia_epoch._fetch_release([1], 50, "Gaia DR3") == {}


def test_csv_reader_alone_would_have_been_luck():
    """Why the check lives in the HTTP layer: what a CSV reader makes of a page depends on the page."""
    page = "<html>\n<body>\nmaintenance\n</body>\n</html>\n"
    assert len(pd.read_csv(pd.io.common.StringIO(page))) == 4                    # four "rows", no error
