"""What search engines and MCP directories read: schema.org JSON-LD on the built pages, and server.json for the
official MCP Registry (registry.modelcontextprotocol.io). A malformed block is silently ignored by crawlers."""

import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("site_build", ROOT / "site" / "build.py")
site_build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site_build)


def ld_blocks(html: str) -> list:
    return [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def test_built_pages_carry_valid_json_ld(tmp_path):
    out = tmp_path / "dist"
    site_build.build(out)
    home = ld_blocks((out / "index.html").read_text())
    assert len(home) == 1 and {g["@type"] for g in home[0]["@graph"]} == {"Organization", "WebSite", "SoftwareApplication"}
    case = ld_blocks((out / "case" / "OS-0014.html").read_text())
    assert len(case) == 1 and case[0]["@type"] == "Dataset"
    d = case[0]
    assert d["url"].endswith("/case/OS-0014") and len(d["description"]) >= 50
    assert {x["contentUrl"].rsplit("/", 1)[-1] for x in d["distribution"]} == {"OS-0014.json", "OS-0014.md"}
    assert "license" not in d  # the light curves are the surveys', under their terms


def test_json_ld_cannot_close_its_script_tag():
    html = site_build.page('<html lang="en"><head><title>x</title><link rel="icon" href="favicon.svg"></head>'
                           '<body><main id="app"></main></body></html>',
                           path="/x", title="t", desc="d", image="og.png", body="", ld={"name": "</script><b>"})
    assert "</script><b>" not in html and ld_blocks(html)[0]["name"] == "</script><b>"


def test_registry_server_json():
    s = json.loads((ROOT / "server.json").read_text())
    assert s["name"].startswith("io.github.AlanShortz/") and len(s["description"]) <= 100
    assert s["version"] == re.search(r'^version = "(.+)"', (ROOT / "pyproject.toml").read_text(), re.M).group(1)
    assert {r["url"] for r in s["remotes"]} == {"https://oddsky.ai/mcp", "https://oddsky.ai/mcp/open"}


def test_registry_can_verify_the_pypi_package():
    """The registry accepts a PyPI package only if its README (the PyPI description) names the server."""
    s = json.loads((ROOT / "server.json").read_text())
    assert f"mcp-name: {s['name']}" in (ROOT / "README.md").read_text()
    assert [(p["registryType"], p["identifier"], p["version"]) for p in s["packages"]] == [("pypi", "oddsky", s["version"])]
