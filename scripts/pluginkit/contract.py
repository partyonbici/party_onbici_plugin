"""What a skill relies on in a tool. When it changes, somebody has to read the skills that use it."""

from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any

from . import ROOT, source

SERVER = "https://mcp.partyonbici.com/mcp"
#: The words that explain a field, which can change without changing what the tool takes.
WORDS = ("description", "title")
#: What the server says of a tool, and all that ``catalogue/tools.json`` keeps.
FIELDS = ("name", "title", "description", "inputSchema", "annotations", "outputSchema", "securitySchemes")


def _shape(schema: Any) -> Any:
    """A schema without its explanations."""
    if isinstance(schema, dict):
        # Inside "properties" the keys are names of fields, and one may be called "description".
        return {
            key: (
                {name: _shape(field) for name, field in value.items()} if key == "properties" else _shape(value)
            )
            for key, value in schema.items()
            if key not in WORDS
        }
    return [_shape(item) for item in schema] if isinstance(schema, list) else schema


def fingerprint(tool: source.Json) -> str:
    """Changes with anything the server says of the tool. The web repository works out the same one."""
    said = json.dumps({field: tool[field] for field in FIELDS}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(said.encode()).hexdigest()


def of(tool: source.Json) -> source.Json:
    hints = tool["annotations"]
    return {
        "read_only": hints["readOnlyHint"],
        "destructive": hints["destructiveHint"],
        "idempotent": hints["idempotentHint"],
        "open_world": hints["openWorldHint"],
        "signed_out": source.signed_out(tool),
        "scopes": source.scopes(tool),
        "input": _shape(tool["inputSchema"]),
        "answer": _shape(tool["outputSchema"]),
        "wording": fingerprint(tool),
    }


def differences(before: dict[str, source.Json], after: dict[str, source.Json]) -> list[str]:
    """What changed between two catalogues, one line for each tool and part."""
    found = [f"{name}: is new" for name in after if name not in before]
    found += [f"{name}: is gone" for name in before if name not in after]
    for name in before:
        if name in after:
            old, new = before[name], after[name]
            changed = [part for part in new if old.get(part) != new[part]]
            for part in changed:
                if part == "wording" and len(changed) > 1:
                    # It changes with every other part too.
                    continue
                detail = ""
                if part == "input":
                    was, now = (set(one.get("required", [])) for one in (old[part], new[part]))
                    had, has = (set(one.get("properties", {})) for one in (old[part], new[part]))
                    changes = (("needs", now - was), ("no longer needs", was - now))
                    changes += (("takes", has - had), ("no longer takes", had - has))
                    detail = "; ".join(f"{verb} {', '.join(sorted(names))}" for verb, names in changes if names)
                elif part not in ("answer", "wording"):
                    detail = f"was {old.get(part)}, is {new[part]}"
                found.append(f"{name}: {part} changed" + (f" ({detail})" if detail else ""))
    return found


def lock(root: Path = ROOT) -> dict[str, source.Json]:
    return source.read_json(root / "catalogue" / "contract.lock.json")


def current(root: Path = ROOT) -> dict[str, source.Json]:
    return {name: of(tool) for name, tool in source.catalogue(root).items()}


def write_lock(root: Path = ROOT) -> None:
    path = root / "catalogue" / "contract.lock.json"
    path.write_text(json.dumps(current(root), separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")


def ask_server(url: str = SERVER) -> list[source.Json]:
    """The tools the live server lists to anybody. It sends no account, and reads nothing else."""
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "party-onbici-plugin-check",
    }
    request = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        tools = json.load(response)["result"]["tools"]
    return [{field: tool[field] for field in FIELDS} for tool in tools]


def write_catalogue(tools: list[source.Json], root: Path = ROOT) -> None:
    text = json.dumps({"tools": tools}, indent=1, ensure_ascii=True) + "\n"
    (root / "catalogue" / "tools.json").write_text(text, encoding="utf-8")
