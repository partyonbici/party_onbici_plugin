"""What a release says: the part of CHANGELOG.md that belongs to the version in VERSION."""

from __future__ import annotations

import re
from pathlib import Path

from . import ROOT, source

HEADING = re.compile(r"^## (\d+\.\d+\.\d+)\b(.*)$", re.MULTILINE)
NOT_RELEASED = "(not released)"
LINK = re.compile(r"\]\((?!https?://|#)([^)\s]+)\)")
PAGES = "https://github.com/partyonbici/party_onbici_plugin/blob"


def notes(root: Path = ROOT, published: bool = False) -> str:
    """The notes of this version, as GitHub shows them. ``published`` refuses one still marked as not released."""
    version, text = source.version(root), (root / "CHANGELOG.md").read_text(encoding="utf-8")
    headings = list(HEADING.finditer(text))
    if not headings or headings[0][1] != version:
        raise source.SourceError(f"CHANGELOG.md has to start with {version}, the version in VERSION")
    if published and NOT_RELEASED in headings[0][2]:
        raise source.SourceError(f"CHANGELOG.md says that {version} is not released. Put the date there first")
    said = text[headings[0].end() : headings[1].start() if len(headings) > 1 else None].strip()
    if not said:
        raise source.SourceError(f"CHANGELOG.md says nothing about {version}")
    # A release page keeps every line break, and does not know where a relative link starts.
    said = re.sub(r"\n(?!\n|[-#|]) *", " ", said)
    return LINK.sub(lambda link: f"]({PAGES}/v{version}/{link[1]})", said) + "\n"


def problems(root: Path = ROOT) -> list[str]:
    notes(root)
    return []
