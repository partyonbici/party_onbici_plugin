"""Which skill and which scenario covers each tool. The documents here are made, never edited."""

from __future__ import annotations

import json
from pathlib import Path

from . import ROOT, contract, source


def called(scenarios: list[source.Json]) -> set[str]:
    return {step["call"] for one in scenarios for step in one.get("steps", []) if "call" in step}


def _brief(whole: source.Json) -> source.Json:
    """The part of a contract that decides how a skill may use the tool."""
    taken = whole["input"]
    kept = {key: whole[key] for key in ("read_only", "destructive", "signed_out", "scopes")}
    return {**kept, "needs": sorted(taken.get("required", [])), "takes": sorted(taken.get("properties", {}))}


def table(root: Path = ROOT) -> dict[str, source.Json]:
    """For each tool, what it is, its skills and its scenarios."""
    tools, skills, scenarios = source.catalogue(root), source.skills(root), source.scenarios(root)
    used = {folder: skill.tools(set(tools)) for folder, skill in skills.items()}
    return {
        name: {
            "contract": _brief(contract.of(tool)),
            "fingerprint": contract.fingerprint(tool),
            "skills": [folder for folder in skills if name in used[folder]],
            "scenarios": [one["id"] for one in scenarios if name in called([one])],
        }
        for name, tool in tools.items()
    }


def _access(tool: source.Json) -> str:
    scopes = ", ".join(f"`{scope}`" for scope in source.scopes(tool))
    if source.signed_out(tool):
        return f"No account needed. Signed in: {scopes}" if scopes else "No account needed"
    return scopes


def _kind(tool: source.Json) -> str:
    if source.reads_only(tool):
        return "Reads"
    return "Changes, and can overwrite or remove" if tool["annotations"]["destructiveHint"] else "Changes"


def _page(root: Path) -> str:
    tools, rows, listed = source.catalogue(root), table(root), source.index(root)
    reads = sum(source.reads_only(tool) for tool in tools.values())
    open_ = sum(source.signed_out(tool) for tool in tools.values())
    uncovered = [name for name, row in rows.items() if not row["skills"]]
    lines = [
        "# Tool coverage",
        "",
        "Made by `python scripts/plugin.py docs`. Do not edit it.",
        "",
        f"The server has **{len(tools)} tools**: {reads} read and {len(tools) - reads} change something. "
        f"{open_} answer without an account.",
        f"The {len(listed)} skills cover **{len(tools) - len(uncovered)} of {len(tools)}**, "
        "and both packages have the same skills.",
        "",
        "Three different things are easy to mix up:",
        "",
        "- **Available:** the server lists the tool. This page is made from that list.",
        "- **Covered:** a skill explains how to use it. This page shows which.",
        "- **Tried:** a scenario calls it against a made-up server. The column on the right shows which. It does not show "
        "that a real assistant did: see [testing](testing.md).",
        "",
        "| Tool | What it does | Access | Skills | Scenarios |",
        "|---|---|---|---|---|",
    ]
    for name, row in rows.items():
        skills = ", ".join(row["skills"]) or "**none**"
        lines.append(f"| `{name}` | {_kind(tools[name])} | {_access(tools[name])} | {skills} | {len(row['scenarios'])} |")
    lines += ["", "## Skills", "", "| Skill | For | Changes things | Tools |", "|---|---|---|---|"]
    for folder, one in listed.items():
        count = sum(folder in row["skills"] for row in rows.values())
        lines.append(f"| `{folder}` | {one['for']} | {'Yes, after a yes' if one['changes_things'] else 'No'} | {count} |")
    return "\n".join(lines) + "\n"


def documents(root: Path = ROOT) -> dict[str, str]:
    # The web repository keeps a copy of the second, so that a new tool there fails until a skill covers it.
    return {
        "docs/coverage.md": _page(root),
        "catalogue/coverage.json": json.dumps(table(root), indent=1, sort_keys=True) + "\n",
    }


def write(root: Path = ROOT) -> list[Path]:
    paths = []
    for name, text in documents(root).items():
        path = root / name
        path.write_text(text, encoding="utf-8")
        paths.append(path)
    return paths
