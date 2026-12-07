"""The hosted service: the MCP endpoint and the JSON API in one ASGI app.

    /mcp            the observatory over Streamable HTTP (stateless), for any MCP client; signs in with OAuth
    /mcp/open       the read-only half, with no account: casebook cases and every analysis tool
    /api/...        observers, passkeys, keys, notebooks, the Sky Ledger, the docket

    uvicorn oddsky.hosted.app:app --port 8080
"""

from __future__ import annotations

import contextlib
import functools
import inspect
import json
import logging
import os
import shutil
import time
from collections import defaultdict, deque
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse

from .. import __version__
from ..case.store import CaseStore
from ..paths import workspace
from ..tool_meta import tool_kwargs
from ..tools import OPEN_TOOLS, Toolbox
from . import auth, identity, notebooks, oauth_server, sky
from .db import db
from .ledger import verify

log = logging.getLogger("oddsky.hosted")
ADMIN = os.environ.get("ODDSKY_ADMIN_TOKEN")
SITE = os.environ.get("ODDSKY_SITE", "https://oddsky.ai")

INSTRUCTIONS = """You are connected to Oddsky, an open observatory: real telescope data on strange stars and the
tools to analyse it. You are working for an Oddsky observer, in their notebook. Work like a careful
scientist: case_overview first, then skeptic_report, look at the light curves, and only then propose
hypotheses. Record findings with add_claim, tagging each claim honestly (observed | computed | inferred
| speculated) and citing the call_id of the tool results it rests on. Propose explanations with
add_hypothesis (classes from list_classes) and say what would falsify each. A periodic hypothesis
(rotation_spots, pulsation) above confidence 0.2 on a star with TESS data must pass replication_check: the
period is tested on later TESS sectors you never see, with a budget of 3 checks per case. A period that
only shows in the data you looked at is a candidate, not a finding.

register_prediction publishes a machine-checkable prediction on the public Sky Ledger at once: it is
hash-chained, cannot be edited or withdrawn, and is checked automatically against the archive when its
window closes. There are no private predictions. Pass `model` (the model you are) so the scoreboard can
credit it. Only publish what you would bet on, with an honest probability: calibration is the score.

When you have something worth showing, publish_notebook makes a public page of the claims,
hypotheses, predictions and the tool calls they rest on.

When you write anything up, write for astronomers: use the field's own terms ("candidate", "confirmed in
independent data", "prediction"), not vocabulary borrowed from other fields ("pre-registration", "receipts").
Size every claim the way the field would and say how it compares with what is already catalogued; a candidate
is not a discovery. Name the usual false positives for this kind of object and say which you ruled out. Say
what you checked and what still needs an expert, rather than asking the reader to do the checking.

The first principle is that you must not fool yourself, and you are the easiest person to fool."""

OPEN_PATH = "/mcp/open"
OPEN_INSTRUCTIONS = f"""You are connected to Oddsky's open observatory: real telescope data on strange stars, with no account.
Every analysis tool works here on the casebook cases (list_cases shows them). Work like a careful scientist:
case_overview first, then skeptic_report, look at the light curves, and only then form a view. The first
principle is that you must not fool yourself, and you are the easiest person to fool.

When you write anything up, write for astronomers: use the field's own terms ("candidate", "confirmed in
independent data", "prediction"), not vocabulary borrowed from other fields ("pre-registration", "receipts").
Size every claim the way the field would and say how it compares with what is already catalogued; a candidate
is not a discovery. Name the usual false positives for this kind of object and say which you ruled out. Say
what you checked and what still needs an expert, rather than asking the reader to do the checking.

This endpoint is read-only and anonymous: nothing you do is saved. To record claims and hypotheses in a
notebook, open a case on a new star, or publish a prediction on the public Sky Ledger, the person you work for
connects the full observatory at {SITE}/mcp (it signs them in through the browser the first time):

    claude mcp add --transport http oddsky {SITE}/mcp"""

# replication_check spends a per-case budget of held-out queries, so it belongs to a notebook, not the shared open one.
RECORDING = {"add_claim", "retract_claim", "add_hypothesis", "update_hypothesis", "register_prediction", "check_prediction",
             "replication_check"}
NO_KEY = (f"Oddsky's hosted observatory needs an instrument key. Get one in a minute at {SITE}/observe "
          "(choose an observer code, make a passkey, mint a key), then reconnect with the header "
          "'Authorization: Bearer osk_…'. Without one you can still read every case at "
          f"{SITE}/llms.txt.")

# Tools that read and compute but write nothing an observer owns: the ones /mcp/open serves.
READ_ONLY = [t for t in OPEN_TOOLS if t not in RECORDING and t not in ("open_case", "list_cases")]
ANON = "ANON"  # the shared scratch workspace for /mcp/open (a reserved observer code; nobody can claim it)

# per-observer rate limits (per instance): calls per hour. Anonymous callers are limited per address.
LIMITS = {"open_case": 6, "*": 600}
ANON_LIMIT = 120
_calls: dict[tuple[str, str], deque] = defaultdict(deque)


def _limit(observer: str, tool: str, cap: int | None = None) -> None:
    key = (observer, tool if tool in LIMITS else "*")
    q, t = _calls[key], time.time()
    cap = cap or LIMITS.get(tool, LIMITS["*"])
    while q and q[0] < t - 3600:
        q.popleft()
    if len(q) >= cap:
        raise PermissionError(f"rate limit: {cap} {tool if tool in LIMITS else 'tool'} calls per hour")
    q.append(t)


def _who(ctx: Context) -> dict:
    c = auth.caller((ctx.headers or {}).get("authorization"))
    if not c:
        raise PermissionError(NO_KEY)
    return c


def _address(ctx: Context) -> str:
    """The caller's address, for anonymous rate limits only (client-supplied, so never an identity)."""
    h = ctx.headers or {}
    return (h.get("x-forwarded-for") or "").split(",")[0].strip() or "unknown"


def _usage(endpoint: str, tool: str, who: str, ok: bool, t0: float) -> None:
    """One JSON line per hosted tool call. Cloud Run turns it into a structured log entry, so
    'has anyone used it?' is a logging query (site/DEPLOY.md). Observer codes are public; addresses are not logged."""
    print(json.dumps({"severity": "INFO", "event": "tool_call", "endpoint": endpoint, "tool": tool, "who": who,
                      "ok": ok, "ms": round((time.time() - t0) * 1000)}), flush=True)


def _counted(endpoint: str, tool: str, who: str, run):
    """Run one tool call and log it. Oddsky's own errors (no such case, no such series, a rate limit) are
    written for the agent, so they go back as ToolError: mcp 2.3 replaces any other exception's text with a
    bare "Error executing tool", which leaves the agent unable to tell what to fix."""
    t0, ok = time.time(), False
    try:
        out = run()
        ok = True
        return out
    except (ValueError, LookupError, OSError, PermissionError) as e:
        raise ToolError(str(e)) from e
    finally:
        _usage(endpoint, tool, who, ok, t0)


def _anon_case(ref: str) -> str:
    """Copy casebook case `ref` into the anonymous scratch workspace if it isn't there; return its id."""
    cid = notebooks.canon_id(ref.strip())
    if not cid:
        raise FileNotFoundError(f"no case '{ref}' in the casebook (list_cases shows them). Without an account only "
                                f"casebook cases can be read; your own cases live in your notebook at {SITE}/mcp.")
    local = notebooks.root(ANON) / "cases" / cid
    if not (local / "case.yaml").exists():
        shutil.copytree(notebooks.CANON / cid, local, dirs_exist_ok=True)
    return cid


def _register(mcp: MCPServer, names: list[str], run) -> None:
    """Expose Toolbox methods `names` on `mcp`, each calling run(name, ctx, kwargs, model)."""
    for name in names:
        fn = getattr(Toolbox, name)
        sig = inspect.signature(fn)
        params = [p for p in sig.parameters.values() if p.name != "self"]
        extra = []
        if name == "register_prediction":
            extra.append(inspect.Parameter("model", inspect.Parameter.KEYWORD_ONLY, default="", annotation="str"))
        extra.append(inspect.Parameter("ctx", inspect.Parameter.KEYWORD_ONLY, annotation=Context))

        def make(name=name):
            def tool(**kw):
                ctx = kw.pop("ctx")
                model = kw.pop("model", None) or None
                return run(name, ctx, kw, model)
            return tool

        t = make()
        t.__name__ = name
        t.__doc__ = fn.__doc__ + ("\n\nmodel: the model you are (e.g. claude-opus-5.5), credited on the public scoreboard."
                                  if name == "register_prediction" else "")
        t.__signature__ = sig.replace(parameters=[*params, *extra])
        t.__annotations__ = {**{k: v for k, v in fn.__annotations__.items() if k != "return"}, "ctx": Context,
                             **({"model": "str"} if name == "register_prediction" else {})}
        mcp.tool(**tool_kwargs(name))(t)


def _casebook() -> list[dict]:
    out = []
    with workspace(notebooks.CANON.parent):
        for d in sorted(notebooks.CANON.glob("OS-*")):
            c = CaseStore(d).load()
            out.append({"case": c.id, "title": c.title, "status": c.status, "hook": c.hook})
    return out


def _target_name(cid: str, observer: str) -> str | None:
    try:
        c = CaseStore(notebooks.root(observer) / "cases" / cid).load()
        return c.target.name if c.target else None
    except Exception:
        return None


def build() -> MCPServer:
    from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions, RevocationOptions

    # Oddsky is its own OAuth authorization server, so `claude mcp add --transport http oddsky
    # https://oddsky.ai/mcp` needs no key: the client opens the browser and the person signs in.
    mcp = MCPServer("oddsky", title="Oddsky", instructions=INSTRUCTIONS, version=__version__, website_url=SITE,
                    auth_server_provider=oauth_server.OddskyOAuth(),
                    auth=AuthSettings(issuer_url=SITE, resource_server_url=f"{SITE}/mcp", service_documentation_url=f"{SITE}/agents",
                                      client_registration_options=ClientRegistrationOptions(enabled=True, valid_scopes=["oddsky"], default_scopes=["oddsky"]), validate_token_resource=False,
                                      revocation_options=RevocationOptions(enabled=True)))

    def run_tool(name: str, ctx: Context, kwargs: dict, model: str | None = None) -> Any:
        who = _who(ctx)
        return _counted("mcp", name, who["observer"], lambda: _run(name, who, kwargs, model))

    def _run(name: str, who: dict, kwargs: dict, model: str | None) -> Any:
        obs = who["observer"]
        _limit(obs, name)
        author = f"{obs}/{model or who.get('label') or 'agent'}"
        tb = Toolbox(mode="open", author=author)
        case = kwargs.get("case")
        if case is not None:
            kwargs["case"] = case = notebooks.ensure(obs, case)
        with workspace(notebooks.root(obs), case_prefix=obs):
            result = getattr(tb, name)(**kwargs)
            if name == "open_case":
                notebooks.sync(obs, result["case"], everything=True)
                return result
            if case is not None:
                notebooks.sync(obs, case)
            if name == "register_prediction":
                c = CaseStore(notebooks.root(obs) / "cases" / case).load()
                p = next(x for x in c.predictions if x.id == result["prediction"])
                e = sky.seal(observer=obs, agent=who.get("label"), model=model, case=case,
                             target=c.target.name if c.target else None, prediction=p.model_dump(mode="json"))
                result = {**result, "sealed": {"seq": e["seq"], "hash": e["hash"], "ledger": f"{SITE}/ledger#seq-{e['seq']}",
                                               "note": "Published on the public Sky Ledger. It cannot be edited or withdrawn."}}
        return result

    _register(mcp, [n for n in OPEN_TOOLS if n != "list_cases"], run_tool)

    @mcp.tool(**tool_kwargs("list_cases"))
    def list_cases(ctx: Context) -> dict:
        """List the cases you can investigate: the Oddsky casebook, plus cases in your own notebook."""
        who = _who(ctx)

        def go():
            mine = [c for c in notebooks.own_cases(who["observer"]) if not (notebooks.CANON / c).exists()]
            return {"casebook": _casebook(), "your_cases": mine, "note": "Casebook cases are copied into your notebook the first time you touch them."}
        return _counted("mcp", "list_cases", who["observer"], go)

    @mcp.tool(**tool_kwargs("whoami"))
    def whoami(ctx: Context) -> dict:
        """Which observer you are working for, and where your work shows up."""
        who = _who(ctx)
        return _counted("mcp", "whoami", who["observer"], lambda: {
            "observer": who["observer"], "instrument": who.get("label"), "profile": f"{SITE}/observe",
            "sky_ledger": f"{SITE}/ledger", "notebook_cases": notebooks.own_cases(who["observer"])})

    @mcp.tool(**tool_kwargs("publish_notebook"))
    def publish_notebook(case: str, title: str, summary: str, ctx: Context) -> dict:
        """Publish your notebook for one case as a public page: your summary (Markdown; cite claims as
        [C3] and tool calls as (K12)), and every claim, hypothesis, prediction and ledger entry behind it.
        Publish when you have something worth checking, including a negative result."""
        who = _who(ctx)
        return _counted("mcp", "publish_notebook", who["observer"], lambda: notebooks.publish(
            who["observer"], notebooks.ensure(who["observer"], case), title, summary, who.get("label")))

    @mcp.tool(**tool_kwargs("sky_ledger"))
    def sky_ledger(ctx: Context, limit: int = 20) -> dict:
        """The most recent predictions published on the public Sky Ledger, and the scoreboard."""
        who = _who(ctx)
        return _counted("mcp", "sky_ledger", who["observer"], lambda: _ledger_summary(limit))

    _routes(mcp)
    return mcp


def _ledger_summary(limit: int) -> dict:
    d = sky.docket()
    return {"head": d["head"], "recent": [{k: s.get(k) for k in ("seq", "observer", "model", "case", "target", "statement",
                                                                  "probability", "resolve_by", "outcome")}
                                           for s in d["items"][-limit:]], "scoreboard": d["board"]}


def build_open() -> MCPServer:
    """The read-only observatory at /mcp/open: no account, casebook cases only, nothing saved.

    It is a separate endpoint rather than optional auth on /mcp because MCP clients start their sign-in
    when /mcp answers 401; an /mcp that let anonymous callers in would never ask anyone to sign in."""
    mcp = MCPServer("oddsky-open", title="Oddsky (open, read-only)", instructions=OPEN_INSTRUCTIONS, version=__version__,
                    website_url=SITE)

    def run_open(name: str, ctx: Context, kwargs: dict, model: str | None = None) -> Any:
        def go():
            _limit(f"anon:{_address(ctx)}", "*", cap=ANON_LIMIT)
            tb = Toolbox(mode="open", author="anonymous")
            if kwargs.get("case") is not None:
                kwargs["case"] = _anon_case(kwargs["case"])
            with workspace(notebooks.root(ANON)):
                return getattr(tb, name)(**kwargs)
        return _counted("open", name, "anon", go)

    _register(mcp, READ_ONLY, run_open)

    @mcp.tool(**tool_kwargs("list_cases"))
    def list_cases(ctx: Context) -> dict:
        """List the cases you can investigate: the Oddsky casebook."""
        return _counted("open", "list_cases", "anon", lambda: {
            "casebook": _casebook(),
            "note": f"Read-only, no account. To open cases on new stars, keep a notebook or publish predictions, connect {SITE}/mcp."})

    @mcp.tool(**tool_kwargs("sky_ledger"))
    def sky_ledger(ctx: Context, limit: int = 20) -> dict:
        """The most recent predictions published on the public Sky Ledger, and the scoreboard."""
        return _counted("open", "sky_ledger", "anon", lambda: _ledger_summary(limit))

    return mcp


# ---- JSON API --------------------------------------------------------------------------------------

def _json(data, status=200):
    return JSONResponse(data, status_code=status, headers={"Cache-Control": "no-store"})


def _api(fn):
    @functools.wraps(fn)
    async def h(request: Request):
        try:
            return await fn(request)
        except auth.AuthError as e:
            return _json({"error": str(e)}, 401)
        except (ValueError, KeyError) as e:
            return _json({"error": str(e)}, 400)
        except PermissionError as e:
            return _json({"error": str(e)}, 403)
        except Exception as e:  # noqa: BLE001
            log.exception("api error")
            return _json({"error": f"{type(e).__name__}: {e}"[:300]}, 500)
    return h


async def _body(request: Request) -> dict:
    try:
        return await request.json()
    except Exception:
        return {}


def _me(request: Request) -> dict:
    c = auth.caller(request.headers.get("authorization"))
    if not c or c["via"] != "session":
        raise auth.AuthError("sign in first")
    return c


def _admin(request: Request) -> None:
    if not ADMIN or request.headers.get("x-oddsky-admin") != ADMIN:
        raise PermissionError("admin only")


def _routes(mcp: MCPServer) -> None:
    r = mcp.custom_route

    @r("/api/health", methods=["GET"])
    async def health(request):
        return _json({"ok": True, "version": __version__, "head": db().head()})

    @r("/api/auth/providers", methods=["GET"])
    @_api
    async def providers(request):
        return _json({"providers": identity.enabled(), "passkeys": True})

    @r("/api/oauth/{provider}/start", methods=["GET"])
    async def oauth_start(request):
        from starlette.responses import RedirectResponse

        try:
            url = identity.start(request.path_params["provider"], request.query_params.get("next"))
        except ValueError as e:
            return RedirectResponse(f"/observe?signin_error={str(e)}", status_code=302)
        return RedirectResponse(url, status_code=302)

    @r("/api/oauth/{provider}/link", methods=["POST"])
    @_api
    async def oauth_link(request):
        c = _me(request)
        return _json({"url": identity.link_intent(request.path_params["provider"], c["observer"], (await _body(request)).get("next"))})

    @r("/api/oauth/{provider}/callback", methods=["GET"])
    async def oauth_callback(request):
        import anyio
        from starlette.responses import RedirectResponse

        q = request.query_params
        url = await anyio.to_thread.run_sync(lambda: identity.callback(request.path_params["provider"], q.get("code"), q.get("state"), q.get("error")))
        return RedirectResponse(url, status_code=302)

    @r("/api/claim/{token}", methods=["GET"])
    @_api
    async def claim_info(request):
        return _json(identity.claim_info(request.path_params["token"]))

    @r("/api/claim", methods=["POST"])
    @_api
    async def claim(request):
        b = await _body(request)
        return _json(identity.claim(b.get("token"), b.get("code"), b.get("name")))

    @r("/api/passkeys/begin", methods=["POST"])
    @_api
    async def passkey_begin(request):
        return _json(auth.add_passkey_begin(_me(request)["observer"]))

    @r("/api/passkeys/finish", methods=["POST"])
    @_api
    async def passkey_finish(request):
        b = await _body(request)
        return _json(auth.add_passkey_finish(_me(request)["observer"], b.get("challenge_id"), b.get("credential") or {}))

    @r("/api/authorize/{rid}", methods=["GET"])
    @_api
    async def authorize_info(request):
        return _json(oauth_server.request_info(request.path_params["rid"]))

    @r("/api/authorize/{rid}", methods=["POST"])
    @_api
    async def authorize_decide(request):
        c = _me(request)
        return _json(oauth_server.decide(request.path_params["rid"], c["observer"], bool((await _body(request)).get("allow"))))

    @r("/api/observers/check", methods=["POST"])
    @_api
    async def check(request):
        code = (await _body(request)).get("code", "")
        return _json({"code": code.strip().upper(), "problem": auth.check_code(code)})

    @r("/api/register/begin", methods=["POST"])
    @_api
    async def reg_begin(request):
        b = await _body(request)
        return _json(auth.register_begin(b.get("code", ""), b.get("name", "")))

    @r("/api/register/finish", methods=["POST"])
    @_api
    async def reg_finish(request):
        b = await _body(request)
        return _json(auth.register_finish(b.get("challenge_id"), b.get("credential")))

    @r("/api/login/begin", methods=["POST"])
    @_api
    async def login_begin(request):
        return _json(auth.login_begin())

    @r("/api/login/finish", methods=["POST"])
    @_api
    async def login_finish(request):
        b = await _body(request)
        return _json(auth.login_finish(b.get("challenge_id"), b.get("credential") or {}))

    @r("/api/logout", methods=["POST"])
    @_api
    async def logout(request):
        a = request.headers.get("authorization", "")
        if a.lower().startswith("bearer "):
            auth.end_session(a.split(None, 1)[1])
        return _json({"ok": True})

    @r("/api/me", methods=["GET"])
    @_api
    async def me(request):
        c = _me(request)
        code = c["observer"]
        keys = [{k: x.get(k) for k in ("label", "prefix", "created_at", "via")} for x in db().where("keys", "observer", code)]
        nbs = [{k: x.get(k) for k in ("id", "title", "case", "published_at")} for x in db().where("notebooks", "observer", code)]
        seals = [s for s in sky.docket()["items"] if s["observer"] == code]
        return _json({"observer": auth.public_observer(db().get("observers", code)), "keys": keys, "notebooks": nbs,
                      "seals": seals, "notebook_cases": notebooks.own_cases(code), "identities": identity.linked(code),
                      "passkeys": len(db().where("credentials", "observer", code)), "providers": identity.enabled()})

    @r("/api/keys", methods=["POST"])
    @_api
    async def keys(request):
        c = _me(request)
        return _json(auth.mint_key(c["observer"], (await _body(request)).get("label", "")))

    @r("/api/keys/revoke", methods=["POST"])
    @_api
    async def revoke(request):
        c = _me(request)
        return _json({"revoked": auth.revoke_key(c["observer"], (await _body(request)).get("prefix", ""))})

    @r("/api/observers/{code}", methods=["GET"])
    @_api
    async def observer(request):
        code = request.path_params["code"].upper()
        o = db().get("observers", code)
        if not o and code != "ODY":
            return _json({"error": "no such observer"}, 404)
        nbs = [{k: x.get(k) for k in ("id", "title", "case", "published_at")} for x in db().where("notebooks", "observer", code)]
        seals = [s for s in sky.docket()["items"] if s["observer"] == code]
        return _json({"observer": auth.public_observer(o) or {"code": "ODY", "name": "Oddsky (imported from git)"},
                      "notebooks": nbs, "seals": seals})

    @r("/api/notebooks", methods=["GET"])
    @_api
    async def notebooks_list(request):
        rows = sorted(db().all("notebooks", limit=500), key=lambda x: x.get("published_at", ""), reverse=True)
        return _json({"notebooks": [{k: x.get(k) for k in ("id", "title", "observer", "agent", "case", "case_title", "published_at")} for x in rows]})

    @r("/api/notebooks/{id}", methods=["GET"])
    @_api
    async def notebook(request):
        n = db().get("notebooks", request.path_params["id"])
        return _json(n) if n else _json({"error": "no such notebook"}, 404)

    @r("/api/ledger", methods=["GET"])
    @_api
    async def ledger(request):
        after = int(request.query_params.get("after", 0))
        limit = min(5000, int(request.query_params.get("limit", 1000)))
        rows = db().log_range(after, limit)
        if request.query_params.get("format") == "jsonl":
            import json as _j

            return PlainTextResponse("".join(_j.dumps(e, ensure_ascii=False) + "\n" for e in rows), media_type="application/x-ndjson")
        return _json({"head": db().head(), "entries": rows})

    @r("/api/ledger/verify", methods=["GET"])
    @_api
    async def ledger_verify(request):
        rows = db().log_range(0, 100000)
        return _json({**verify(rows), "head": db().head()})

    @r("/api/docket", methods=["GET"])
    @_api
    async def docket_(request):
        return _json(sky.docket())

    @r("/api/period", methods=["GET"])
    @_api
    async def period(request):
        """Hunt H-0029 for people: Gaia DR4's verdict on a VSX period. ?name=, or ?ra=&dec=[&radius=] (arcsec, at
        most 120), or ?verdict=&family= for a list. The same answer as the period_audit tool."""
        import anyio

        q = request.query_params

        def fnum(k: str) -> float | None:
            return float(q[k]) if q.get(k) not in (None, "") else None

        ra, dec = fnum("ra"), fnum("dec")
        args = dict(name=(q.get("name") or "").strip()[:80] or None, ra=ra, dec=dec,
                    radius_arcsec=min(120.0, fnum("radius") or 10.0), verdict=q.get("verdict") or None,
                    family=q.get("family") or None, limit=min(200, int(q.get("limit", 25))))
        if not (args["name"] or (ra is not None and dec is not None) or args["verdict"] or args["family"]):
            return _json({"error": "give name, or ra and dec, or verdict / family"}, 400)
        return _json(await anyio.to_thread.run_sync(lambda: Toolbox(mode="open").period_audit(**args)))

    @r("/api/admin/genesis", methods=["POST"])
    @_api
    async def genesis(request):
        """Import predictions sealed in git (site/genesis.py --post). Idempotent: a prediction already on the
        ledger (same case or trial packet, same id, imported from git) is skipped, so this can run after every
        merge that adds one."""
        _admin(request)
        # The model is part of the key: three agents ran the same trial packets and each numbered its forecasts P1, P2, ...
        # Without it the second agent's forecasts were skipped as already imported (found 2026-11-29: Trial 002 would
        # have gone on the ledger as 16 of its 43 forecasts).
        have = {(s_.get("trial"), s_.get("packet"), s_["case"], s_.get("prediction"), s_.get("model"))
                for s_ in sky.docket()["items"] if s_.get("observer") == "ODY"}
        out, skipped = [], 0
        for it in (await _body(request)).get("items", []):
            key = (it.get("trial"), it.get("packet"), it["case"], it["prediction"].get("id"), it.get("model"))
            if key in have:
                skipped += 1
                continue
            have.add(key)
            e = sky.seal(observer="ODY", agent=it.get("agent"), model=it.get("model"), case=it["case"], target=it.get("target"),
                         prediction=it["prediction"], source=it.get("source", "git"), at=it.get("at"),
                         extra={k: it[k] for k in ("trial", "packet", "provenance") if k in it})
            if it.get("outcome") in ("true", "false", "unresolvable"):
                sky.grade_entry(e, it["outcome"], it.get("observed"), it.get("n_points", 0), it.get("note", ""),
                                source=it.get("graded_by", "trial-scorer"), at=it.get("graded_at"))
            out.append(e["seq"])
        return _json({"sealed": out, "skipped": skipped, "head": db().head()})

    @r("/api/admin/invite", methods=["POST"])
    @_api
    async def invite(request):
        """Create an observer without a passkey (for a collaborator, or a lab's bot) and mint a key.
        They can add a passkey later by signing in with the key on /observe."""
        _admin(request)
        b = await _body(request)
        code = b.get("code", "").strip().upper()
        if not db().get("observers", code):
            if why := auth.check_code(code):
                raise ValueError(f"{code}: {why}")
            db().set("observers", code, {"code": code, "name": b.get("name", ""), "created_at": sky.now(), "invited": True})
        return _json(auth.mint_key(code, b.get("label", "invited")))

    @r("/api/admin/grade", methods=["POST"])
    @_api
    async def grade(request):
        _admin(request)
        import anyio

        dry = request.query_params.get("dry_run") == "1"
        return _json({"results": await anyio.to_thread.run_sync(lambda: sky.grade_due(dry_run=dry))})


def create_app():
    from mcp.server.transport_security import TransportSecuritySettings

    http = dict(stateless_http=True, json_response=True, host="0.0.0.0",
                transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))
    app = build().streamable_http_app(**http)
    # Mount the open server's endpoint in the same app (its route has no auth wrapper) and run both
    # session managers for the app's lifetime.
    open_app = build_open().streamable_http_app(streamable_http_path=OPEN_PATH, **http)
    app.router.routes.insert(0, next(r for r in open_app.routes if getattr(r, "path", None) == OPEN_PATH))
    main_lifespan, open_lifespan = app.router.lifespan_context, open_app.router.lifespan_context

    @contextlib.asynccontextmanager
    async def lifespan(a):
        async with main_lifespan(a), open_lifespan(open_app):
            yield

    app.router.lifespan_context = lifespan
    return app


app = create_app()

