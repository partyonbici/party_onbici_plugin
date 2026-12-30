"""Writes the package of each platform to ``dist/``, the same bytes every time."""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

from . import ROOT, source

#: Where each platform keeps its version.
MANIFESTS = {"claude": ".claude-plugin/plugin.json", "chatgpt": "plugin.json"}
#: In every zip, so that two builds of one source are identical.
MOMENT = (2020, 1, 1, 0, 0, 0)


def package(platform: str, root: Path = ROOT, review: source.Json | None = None) -> dict[str, bytes]:
    """Every file of a platform's package, by its path in it. ``review`` is only for OpenAI's reviewers."""
    base = root / "platforms" / platform
    files = {
        path.relative_to(base).as_posix(): path.read_bytes()
        for path in sorted(base.rglob("*"))
        if path.is_file() and path.name != ".DS_Store"
    }
    name = MANIFESTS[platform]
    manifest = json.loads(files[name])
    if "version" in manifest:
        raise source.SourceError(f"platforms/{platform}/{name} has a version. It belongs in VERSION alone")
    # Next to the name, where a person looks for it.
    ordered: source.Json = {}
    for key, value in manifest.items():
        ordered[key] = value
        if key == "name":
            ordered["version"] = source.version(root)
    if review and platform == "chatgpt":
        ordered["extensions"]["com.openai"]["review"] = review
    files[name] = (json.dumps(ordered, indent=2, ensure_ascii=False) + "\n").encode()
    for folder, skill in source.skills(root).items():
        files[f"skills/{folder}/SKILL.md"] = skill.text.encode()
    return dict(sorted(files.items()))


def zipped(files: dict[str, bytes], target: Path) -> None:
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in files.items():
            entry = zipfile.ZipInfo(name, MOMENT)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, content)


def build(root: Path = ROOT, dist: Path | None = None, review: source.Json | None = None) -> list[Path]:
    dist = dist or root / "dist"
    made = []
    for platform in source.PLATFORMS:
        files = package(platform, root, review)
        folder = dist / platform
        if folder.exists():
            shutil.rmtree(folder)
        for name, content in files.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        archive = dist / f"party-onbici-{platform}-{source.version(root)}.zip"
        zipped(files, archive)
        made += [folder, archive]
    return made
