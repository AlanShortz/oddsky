"""Titles and behaviour hints for every MCP tool, shared by the local server and the hosted ones.

MCP clients show the title, and use the hints to decide what to run without asking: read-only tools are safe to
call freely; the rest change the notebook, and some publish. Directories (Anthropic's connector directory among
them) require a title and readOnlyHint or destructiveHint on every tool. "Destructive" in MCP means the tool
changes or removes something already there; adding a claim or a prediction is an additive write.
Every tool call is also logged in the case's ledger; that bookkeeping does not count as a write here.
"""

from __future__ import annotations

from mcp.types import ToolAnnotations

TITLES = {
    "list_cases": "List cases",
    "list_classes": "List explanation classes",
    "case_overview": "Case overview",
    "get_lightcurve": "Get light curve",
    "describe_series": "Describe a series",
    "compare_windows": "Compare two time windows",
    "observer_agreement": "Check observers agree",
    "eclipse_period": "Find eclipse period",
    "fold": "Fold on a period",
    "lens_fit": "Fit a microlensing event",
    "periodogram": "Periodogram",
    "sector_replication": "Replicate across TESS sectors",
    "replication_check": "Replicate on held-out data",
    "find_excursions": "Find excursions",
    "cross_band": "Compare bands",
    "wise_color": "WISE colour history",
    "ir_excess": "Infrared excess",
    "neighbors": "Nearby Gaia sources",
    "skeptic_report": "Skeptic report",
    "add_claim": "Add a claim",
    "retract_claim": "Retract a claim",
    "add_hypothesis": "Add a hypothesis",
    "update_hypothesis": "Update a hypothesis",
    "register_prediction": "Publish a prediction",
    "check_prediction": "Grade a prediction",
    "open_case": "Open a case on a new star",
    "literature": "Papers on the target",
    "prior_art": "Is it already known?",
    "dark_events": "Dark events catalogue (H-0028)",
    "period_audit": "Gaia DR4 verdict on a VSX period (H-0029)",
    "whoami": "Who am I",
    "publish_notebook": "Publish notebook",
    "sky_ledger": "Sky Ledger",
}

# tools that change something; everything else only reads
ADDITIVE = {"add_claim", "add_hypothesis", "register_prediction", "check_prediction", "open_case", "publish_notebook",
            "replication_check"}
DESTRUCTIVE = {"retract_claim", "update_hypothesis"}
# tools that reach outside the case's stored data: live archives, catalogues, or the public web
OPEN_WORLD = {"open_case", "literature", "prior_art", "replication_check", "register_prediction", "publish_notebook"}
IDEMPOTENT_WRITES = {"check_prediction"}


def annotations(name: str) -> ToolAnnotations:
    if name not in TITLES:
        raise KeyError(f"tool {name!r} has no title in oddsky.tool_meta")
    writes = name in ADDITIVE or name in DESTRUCTIVE
    return ToolAnnotations(title=TITLES[name], read_only_hint=not writes,
                           destructive_hint=(name in DESTRUCTIVE) if writes else None,
                           idempotent_hint=(name in IDEMPOTENT_WRITES) if writes else None,
                           open_world_hint=name in OPEN_WORLD)


def tool_kwargs(name: str) -> dict:
    """Keyword arguments for MCPServer.tool(): the name, its title and its annotations."""
    return {"name": name, "title": TITLES[name], "annotations": annotations(name)}
