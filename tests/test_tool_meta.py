"""Every MCP tool, local and hosted, carries a title and behaviour hints. MCP directories (Anthropic's connector
directory among them) reject a server with a tool that lacks them, and clients use readOnlyHint to decide what
they may run without asking."""

import asyncio

import pytest

from oddsky import mcp_server, tool_meta


def _tools(server):
    return {t.name: t for t in asyncio.run(server.list_tools())}


def _check(tools):
    assert tools
    for name, t in tools.items():
        a = t.annotations
        assert t.title and a is not None and a.title == t.title, name
        assert a.read_only_hint is not None, name
        if not a.read_only_hint:
            assert a.destructive_hint is not None, name


def test_local_server_tools_are_annotated():
    tools = _tools(mcp_server.build("open"))
    _check(tools)
    assert tools["get_lightcurve"].annotations.read_only_hint
    assert tools["retract_claim"].annotations.destructive_hint
    assert not tools["add_claim"].annotations.destructive_hint and not tools["add_claim"].annotations.read_only_hint


def test_hosted_servers_tools_are_annotated():
    pytest.importorskip("webauthn")
    from oddsky.hosted import app

    _check(_tools(app.build_open()))
    hosted = _tools(app.build())
    _check(hosted)
    assert hosted["register_prediction"].annotations.open_world_hint  # it publishes on the public Sky Ledger


def test_open_endpoint_offers_only_read_only_tools():
    pytest.importorskip("webauthn")
    from oddsky.hosted import app

    writes = [n for n, t in _tools(app.build_open()).items() if not t.annotations.read_only_hint]
    assert not writes, f"/mcp/open is read-only but these tools say they write: {writes}"


def test_unknown_tool_has_no_silent_default():
    with pytest.raises(KeyError):
        tool_meta.annotations("no_such_tool")
