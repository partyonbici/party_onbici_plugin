"""Reads the source: skills, the text they share, platforms, the tool catalogue and the scenarios."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import ROOT

Json = dict[str, Any]
INCLUDE = re.compile(r"^\{\{shared/([a-z-]+)\}\}$", re.MULTILINE)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
CODE = re.compile(r"`([^`\n]+)`")
PLATFORMS = ("claude", "chatgpt")


class SourceError(Exception):
    """Something in the source that no package can be built from."""


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def version(root: Path = ROOT) -> str:
    return (root / "VERSION").read_text(encoding="utf-8").strip()


@dataclass(frozen=True)
class Skill:
    folder: str
    #: As written, with the include lines.
    source: str
    #: As every platform gets it.
    text: str
    fields: dict[str, str]
    body: str

    @property
    def code_words(self) -> list[str]:
        return CODE.findall(self.text)

    def tools(self, known: set[str]) -> set[str]:
        """Named anywhere, in backticks or not: an assistant follows both."""
        return set(re.findall(r"\b[a-z]+(?:_[a-z]+)+\b", self.text)) & known


def expand(text: str, root: Path = ROOT) -> str:
    """The skill with each include line replaced by the shared text it names."""

    def shared(match: re.Match[str]) -> str:
        path = root / "shared" / f"{match[1]}.md"
        if not path.is_file():
            raise SourceError(f"there is no shared/{match[1]}.md")
        return path.read_text(encoding="utf-8").strip()

    return INCLUDE.sub(shared, text)


def parse(folder: str, source: str, root: Path = ROOT) -> Skill:
    text = expand(source, root)
    match = FRONTMATTER.match(text)
    if not match:
        raise SourceError(f"{folder}: SKILL.md does not start with frontmatter")
    fields = {}
    for line in match[1].splitlines():
        key, colon, value = line.partition(": ")
        if not colon or not value.strip():
            raise SourceError(f"{folder}: this frontmatter line has no value: {line!r}")
        # Plain text only, so that YAML and this reader always agree on what it says.
        if value[0] in "\"'[{>|&*!%@`" or ": " in value or " #" in value:
            raise SourceError(f"{folder}: {key} has to be plain text that YAML reads as it is written")
        fields[key] = value.strip()
    return Skill(folder, source, text, fields, match[2])


def skills(root: Path = ROOT) -> dict[str, Skill]:
    found = {}
    for path in sorted((root / "skills").iterdir()):
        if path.is_dir():
            file = path / "SKILL.md"
            if not file.is_file():
                raise SourceError(f"skills/{path.name} has no SKILL.md")
            found[path.name] = parse(path.name, file.read_text(encoding="utf-8"), root)
    return found


def index(root: Path = ROOT) -> dict[str, Json]:
    """What each skill is meant to do: whether it may change anything, and the names it replaces."""
    return read_json(root / "skills" / "index.json")


def catalogue(root: Path = ROOT) -> dict[str, Json]:
    return {tool["name"]: tool for tool in read_json(root / "catalogue" / "tools.json")["tools"]}


def reads_only(tool: Json) -> bool:
    return tool["annotations"]["readOnlyHint"]


def scopes(tool: Json) -> list[str]:
    return [scope for scheme in tool["securitySchemes"] for scope in scheme.get("scopes", [])]


def signed_out(tool: Json) -> bool:
    return any(scheme["type"] == "noauth" for scheme in tool["securitySchemes"])


def scenarios(root: Path = ROOT) -> list[Json]:
    import yaml

    found: list[Json] = []
    for path in sorted((root / "tests" / "scenarios").glob("*.yaml")):
        found += [{"file": path.name, **one} for one in yaml.safe_load(path.read_text(encoding="utf-8"))]
    return found
