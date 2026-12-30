"""Every rule the source and the packages have to keep. Each check returns the problems it found."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from . import ROOT, build, contract, coverage, release, source

NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
TOOL_LIKE = re.compile(
    r"(add|cancel|compare|create|delete|export|find|get|invite|join|leave|list|plan|remove|search|send|update|who)_[a-z_]+"
)
#: Every skill has to deal with these. The words are the headings of the shared text and of the skills.
SECTIONS = ("## Good requests for this skill", "## Always")
#: A skill that changes things also carries the shared rules on changing them.
CHANGING = "## Before you change anything"

#: What a skill may not hold. Claude's directory refuses the first five (releases 1.1.0 and 1.2.0). It matches words, so
#: the name of our own field for the UV index counted as a setting of the package manager uv.
NOT_IN_A_SKILL = {
    "a web address": re.compile(r"https?://|\bwww\.|\b[a-z0-9-]+\.(com|org|io|net)\b"),
    "a code block": re.compile(r"```|~~~"),
    "a shell variable": re.compile(r"\$[A-Za-z{(]"),
    "the name of a package manager": re.compile(
        r"\b(npm|npx|pnpm|yarn|bun|bunx|deno|uv|uvx|pip|pipx|poetry|conda|brew|cargo)(_[a-z_]*)?\b", re.IGNORECASE
    ),
    "the word install or download": re.compile(r"\b(install|download)(s|ed|ing)?\b", re.IGNORECASE),
    "one platform's name for a tool": re.compile(r"mcp__|mcp\.|functions\."),
    "the name of one assistant": re.compile(r"\b(Claude|ChatGPT|Codex|Gemini|Copilot|OpenAI|Anthropic)\b"),
    "an instruction about other plugins": re.compile(r"\bother (plugins|connectors|apps|skills)\b", re.IGNORECASE),
    "HTML": re.compile(r"</?[a-zA-Z][^>]*>|<!--"),
    "an include that was not filled in": re.compile(r"\{\{|\}\}"),
}

#: Things that never belong in a public repository.
SECRETS = {
    "a private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "an AWS key": re.compile(r"\b(AKIA|ASIA)[A-Z0-9]{16}\b"),
    "a GitHub token": re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b"),
    "an API key": re.compile(r"\b(sk|pk|rk)-[A-Za-z0-9_-]{20,}\b"),
    "a Party Onbici token": re.compile(r"\b(syd|milan)\.[A-Za-z0-9_-]{20,}\b"),
    "a signed token": re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\."),
    "a bearer token": re.compile(r"\bBearer [A-Za-z0-9._-]{16,}"),
    "a password or secret with a value": re.compile(
        r"""(?i)["']?\b(password|passwd|client_secret|api_key|secret_key|access_token)["']?\s*[:=]\s*["'][^"'\s]{8,}["']"""
    ),
    "a private host": re.compile(r"\b[a-z0-9.-]+\.(internal|local|rds\.amazonaws\.com|cache\.amazonaws\.com)\b"),
    "a private address": re.compile(r"\b(10|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(\.\d{1,3})?\b"),
    "a path on somebody's computer": re.compile(r"/(Users|home)/[a-z][a-z0-9_-]+/"),
}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b")
#: Reserved for examples, so nobody has them (RFC 2606).
MADE_UP = re.compile(r"@([a-z0-9-]+\.)*(example|invalid|test|example\.(com|org|net))$")
LINK = re.compile(r"\]\((?!https?://|#)([^)#\s]+)(?:#[^)]*)?\)")

IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".webp")
TEXT = (".md", ".json")


def skill_files(root: Path = ROOT) -> list[str]:
    """The skills themselves: their names, their descriptions and what they may not say."""
    found, listed = source.skills(root), source.index(root)
    problems = [f"skills/index.json does not list {name}" for name in found if name not in listed]
    problems += [f"skills/index.json lists {name}, which has no folder" for name in listed if name not in found]
    used = {name for skill in found.values() for name in source.INCLUDE.findall(skill.source)}
    problems += [f"shared/{p.name} is used by no skill" for p in (root / "shared").glob("*.md") if p.stem not in used]
    descriptions: dict[str, str] = {}
    for folder, skill in found.items():
        where = f"skills/{folder}"
        extra = sorted(p.name for p in (root / "skills" / folder).iterdir() if p.name not in ("SKILL.md", ".DS_Store"))
        if extra:
            problems.append(f"{where} has other files: {', '.join(extra)}")
        if set(skill.fields) != {"name", "description"}:
            problems.append(f"{where}: the frontmatter has {sorted(skill.fields)}, not name and description")
        name, description = skill.fields.get("name", ""), skill.fields.get("description", "")
        if name != folder:
            problems.append(f"{where}: its name is {name!r}, not its folder's")
        if not NAME.fullmatch(name) or len(f"party-onbici:{name}") > 64:
            problems.append(f"{where}: {name!r} is not a name every platform accepts")
        if not 80 <= len(description) <= 1024:
            problems.append(f"{where}: its description has {len(description)} characters, not 80 to 1,024")
        if "Use when" not in description:
            problems.append(f"{where}: its description does not say when to use it")
        if description in descriptions:
            problems.append(f"{where}: its description is also that of {descriptions[description]}")
        descriptions[description] = folder
        problems += [
            f"{where}: has {what}: {match[0]!r}"
            for what, pattern in NOT_IN_A_SKILL.items()
            for match in [pattern.search(skill.text)]
            if match
        ]
        problems += [f"{where}: has no section {one!r}" for one in SECTIONS if one not in skill.text]
        if len(skill.text.splitlines()) > 500:
            problems.append(f"{where}: is longer than 500 lines")
    return problems


def _names(schema: Any) -> Iterator[str]:
    """Every field and every fixed value a schema names."""
    if isinstance(schema, dict):
        yield from schema.get("properties", {})
        yield from (value for value in schema.get("enum", []) if isinstance(value, str))
        for value in schema.values():
            yield from _names(value)
    elif isinstance(schema, list):
        for value in schema:
            yield from _names(value)


def tool_use(root: Path = ROOT) -> list[str]:
    """What the skills say about tools, against the tools there are."""
    tools, listed = source.catalogue(root), source.index(root)
    scopes = {scope for tool in tools.values() for scope in source.scopes(tool)}
    problems, covered = [], set()
    for folder, skill in source.skills(root).items():
        where, used = f"skills/{folder}", skill.tools(set(tools))
        covered |= used
        known = scopes | {name for tool in used for part in ("inputSchema", "outputSchema") for name in _names(tools[tool][part])}
        for word in sorted(set(skill.code_words)):
            if word in tools or word in known:
                continue
            if TOOL_LIKE.fullmatch(word):
                problems.append(f"{where}: names a tool that does not exist: {word}")
            else:
                problems.append(f"{where}: names a field or value none of its tools has: {word}")
        writes = sorted(name for name in used if not source.reads_only(tools[name]))
        if folder in listed:
            if writes and not listed[folder]["changes_things"]:
                problems.append(f"{where}: is meant to read only, and uses {', '.join(writes)}")
            if listed[folder]["changes_things"] and not writes:
                problems.append(f"{where}: is meant to change things, and uses no tool that does")
        if writes and CHANGING not in skill.text:
            problems.append(f"{where}: changes things without the shared rules on changing them")
    problems += [f"no skill uses the tool {name}" for name in tools if name not in covered]
    return problems


def tool_contract(root: Path = ROOT) -> list[str]:
    """Tools that changed since somebody last read the skills that use them."""
    tools = source.catalogue(root)
    users = {name: [folder for folder, skill in source.skills(root).items() if name in skill.tools(set(tools))] for name in tools}
    return [
        f"{line}. Read {', '.join(users.get(line.split(':')[0]) or ['its skill'])}, then run: python scripts/plugin.py accept"
        for line in contract.differences(contract.lock(root), contract.current(root))
    ]


SCENARIO = {
    "id": str,
    "skill": (str, type(None)),
    "kind": str,
    "style": str,
    "person": str,
    "prompt": str,
    "good": str,
}
OPTIONAL = {"file", "steps", "world", "needs", "may", "never", "says", "never_says"}


def scenario_files(root: Path = ROOT) -> list[str]:
    """That the scenarios can be read, and that every skill and every tool has one."""
    tools, skills, scenarios = source.catalogue(root), source.skills(root), source.scenarios(root)
    problems, seen = [], set()
    for one in scenarios:
        where = f"{one['file']} {one.get('id')}"
        if one.get("id") in seen:
            problems.append(f"{where}: this id is used twice")
        seen.add(one.get("id"))
        problems += [f"{where}: {key} is missing or of the wrong kind" for key, kind in SCENARIO.items() if not isinstance(one.get(key, 0), kind)]
        problems += [f"{where}: {key} is not a field of a scenario" for key in one if key not in SCENARIO and key not in OPTIONAL]
        if one.get("skill") and one["skill"] not in skills:
            problems.append(f"{where}: there is no skill {one['skill']}")
        if one.get("kind") not in ("positive", "negative") or one.get("style") not in ("direct", "indirect"):
            problems.append(f"{where}: kind is positive or negative, and style direct or indirect")
        for number, step in enumerate(one.get("steps", []), 1):
            # In {agree: Yes, do it} YAML reads two fields, and "Yes" as true.
            agrees = set(step) == {"agree"} and isinstance(step["agree"], str)
            calls = "call" in step and set(step) <= {"call", "with", "expect", "gives", "has", "keep"}
            if not (agrees or calls):
                problems.append(f"{where}: step {number} is neither a call nor an agreement in quotation marks")
        named = [step["call"] for step in one.get("steps", []) if "call" in step]
        named += [name for need in one.get("needs", []) for name in (need if isinstance(need, list) else [need])]
        named += one.get("never", []) + one.get("may", [])
        problems += [f"{where}: there is no tool {name}" for name in sorted(set(named) - set(tools))]
        try:
            for pattern in [*one.get("says", []), *one.get("never_says", [])]:
                re.compile(pattern)
        except re.error as wrong:
            problems.append(f"{where}: a pattern cannot be read: {wrong}")
    for folder in skills:
        own = [one for one in scenarios if one.get("skill") == folder]
        for kind, least in (("positive", 3), ("negative", 1)):
            if sum(one.get("kind") == kind for one in own) < least:
                problems.append(f"skills/{folder}: has fewer than {least} {kind} scenario(s)")
        if not any(one.get("style") == "indirect" for one in own):
            problems.append(f"skills/{folder}: has no indirect request among its scenarios")
        problems += [
            f"skills/{folder}: uses {name}, and no scenario of its own calls it"
            for name in sorted(skills[folder].tools(set(tools)) - coverage.called(own))
        ]
    return problems


def _image(content: bytes) -> bool:
    return content.startswith(b"\x89PNG\r\n\x1a\n") and content.rstrip(b"\0")[-8:-4] == b"IEND"


def packages(root: Path = ROOT) -> list[str]:
    """The built packages: complete, the same skills in each, and still who we were."""
    problems = []
    built = {platform: build.package(platform, root) for platform in source.PLATFORMS}
    kept = source.read_json(root / "platforms" / "identity.json")
    shared = {platform: {name: text for name, text in files.items() if name.startswith("skills/")} for platform, files in built.items()}
    if len({json.dumps({name: text.decode() for name, text in skills.items()}, sort_keys=True) for skills in shared.values()}) != 1:
        problems.append("the packages do not have the same skills")
    for platform, files in built.items():
        manifest = json.loads(files[build.MANIFESTS[platform]])
        face = {**manifest, **manifest.get("extensions", {}).get("com.openai", {}).get("interface", {})}
        if manifest.get("version") != source.version(root) or not re.fullmatch(r"\d+\.\d+\.\d+", source.version(root)):
            problems.append(f"{platform}: its version is not the one in VERSION, in three numbers")
        problems += [
            f"{platform}: {key} has to stay {value!r}" for key, value in kept[platform]["manifest"].items() if face.get(key) != value
        ]
        file = {"claude": ".mcp.json", "chatgpt": "mcp.json"}[platform]
        if file not in files or json.loads(files[file]) != kept[platform]["mcp"]:
            problems.append(f"{platform}: {file} has to stay as it is in platforms/identity.json")
        images = {name: hashlib.sha256(content).hexdigest() for name, content in files.items() if name.endswith(IMAGES)}
        if images != kept[platform]["images"]:
            problems.append(f"{platform}: its images are not the ones in platforms/identity.json")
        for name, content in files.items():
            if name.endswith(IMAGES):
                if not _image(content):
                    problems.append(f"{platform}: {name} is not a complete PNG")
            elif not name.endswith(TEXT) and name != "LICENSE":
                problems.append(f"{platform}: {name} is a kind of file that does not belong in a package")
            elif len(content) > 256 * 1024:
                problems.append(f"{platform}: {name} is larger than 256 KiB")
            elif b"\r" in content or content.startswith(b"\xef\xbb\xbf"):
                problems.append(f"{platform}: {name} has Windows line ends or a byte order mark")
        if len(files) > 512:
            problems.append(f"{platform}: has more than 512 files")
    return problems + _claude(built["claude"], root) + _chatgpt(built["chatgpt"], root)


def _claude(files: dict[str, bytes], root: Path) -> list[str]:
    readme = files.get("README.md", b"").decode()
    problems = [] if "LICENSE" in files else ["claude: has no licence"]
    if len(readme.split()) < 40:
        problems.append("claude: its README has fewer than 40 words")
    problems += [f"claude: its README does not mention {name}" for name in source.skills(root) if f"`{name}`" not in readme]
    return problems


def _chatgpt(files: dict[str, bytes], root: Path) -> list[str]:
    """OpenAI's limits, from https://developers.openai.com/apps-sdk (read on 30 December 2026)."""
    from jsonschema import Draft202012Validator

    problems = []
    for name, schema in (("plugin.json", "plugin"), ("mcp.json", "mcp")):
        rules = source.read_json(root / "tests" / "schemas" / f"agent-plugins-{schema}-1.0.0.schema.json")
        content = json.loads(files[name])
        for server in content.get("mcpServers", {}).values():
            # OpenAI documents this block for sign-in. The common schema does not know it. identity.json holds it.
            server.pop("extensions", None)
        problems += [f"chatgpt: {name}: {wrong.message[:200]}" for wrong in Draft202012Validator(rules).iter_errors(content)]
    manifest = json.loads(files["plugin.json"])
    ours = manifest["extensions"]["com.openai"]
    face = ours["interface"]
    if "review" in ours:
        problems.append("chatgpt: the review cases are for OpenAI only. Give them to the build instead")
    limits = [("description", manifest["description"], 1024), ("displayName", face["displayName"], 30)]
    limits += [("shortDescription", face["shortDescription"], 30), ("longDescription", face["longDescription"], 4000)]
    limits += [("developerName", face["developerName"], 80)]
    limits += [("a default prompt", prompt, 128) for prompt in face["defaultPrompt"]]
    problems += [f"chatgpt: {what} is longer than {most} characters" for what, text, most in limits if len(text) > most]
    if len(face["defaultPrompt"]) > 3 or len(set(face["defaultPrompt"])) != len(face["defaultPrompt"]):
        problems.append("chatgpt: it needs three different default prompts at most")
    for key, value in face.items():
        if key.endswith("URL") and not re.fullmatch(r"https://\S{1,1016}", value):
            problems.append(f"chatgpt: {key} is not an https address")
        if key.startswith(("logo", "composerIcon")) and value.removeprefix("./") not in files:
            problems.append(f"chatgpt: {key} names a file that is not in the package")
    if not ours["publication"]["release_notes"].strip():
        problems.append("chatgpt: it has no release notes")
    return problems


def review(cases: source.Json, root: Path = ROOT) -> list[str]:
    """OpenAI's review cases, which come from a file outside this repository."""
    tests, tools = cases["test_cases"], source.catalogue(root)
    problems = []
    if (len(tests["positive"]), len(tests["negative"])) != (5, 3):
        problems.append("chatgpt: the review needs 5 positive and 3 negative test cases")
    for case in tests["positive"]:
        unknown = {name.strip() for name in case["tools_triggered"].split(",")} - set(tools)
        problems += [f"chatgpt: a review test names a tool that does not exist: {name}" for name in sorted(unknown)]
    return problems


def _public_files(root: Path) -> list[Path]:
    """Every file that is, or could be, committed here."""
    asked = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root, capture_output=True, check=True
    )
    return [root / name for name in asked.stdout.decode().split("\0") if name and (root / name).is_file()]


def nothing_private(root: Path = ROOT, files: list[Path] | None = None) -> list[str]:
    problems = []
    for path in files if files is not None else _public_files(root):
        if path.suffix in IMAGES:
            continue
        name = path.relative_to(root).as_posix()
        if path.name.startswith(".env") or path.suffix in (".pem", ".key", ".p12", ".sqlite3"):
            problems.append(f"{name}: is a kind of file that never belongs here")
            continue
        text = path.read_text(encoding="utf-8")
        for what, pattern in SECRETS.items():
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                # Never the value itself: this is printed where everybody can read it.
                problems.append(f"{name}:{line}: looks like {what}")
        problems += [
            f"{name}:{text.count(chr(10), 0, match.start()) + 1}: has an email address that is not made up"
            for match in EMAIL.finditer(text)
            if not MADE_UP.search(match[0].lower())
        ]
    return problems


def documents(root: Path = ROOT) -> list[str]:
    pages = [path for path in _public_files(root) if path.suffix == ".md"]
    return [
        f"{page.relative_to(root)}: links to {link}, which is not there"
        for page in pages
        for link in LINK.findall(page.read_text(encoding="utf-8"))
        if not (page.parent / link).exists()
    ] + [
        f"{path} is out of date. Run: python scripts/plugin.py docs"
        for path, text in coverage.documents(root).items()
        if not (root / path).is_file() or (root / path).read_text(encoding="utf-8") != text
    ]


def published(ref: str, root: Path = ROOT) -> list[str]:
    """Whether a branch is exactly the built Claude package, which the directory reads from it."""

    def git(*words: str) -> bytes:
        return subprocess.run(["git", *words], cwd=root, capture_output=True, check=True).stdout

    there = {name for name in git("ls-tree", "-r", "-z", "--name-only", ref).decode().split("\0") if name}
    built = build.package("claude", root)
    # Git's own file, which is not part of the package.
    problems = [f"{ref} has {name}, which the build does not" for name in sorted(there - set(built) - {".gitignore"})]
    problems += [f"{ref} has no {name}" for name in sorted(set(built) - there)]
    problems += [f"{ref}: {name} differs from the build" for name in sorted(set(built) & there) if git("show", f"{ref}:{name}") != built[name]]
    return problems


CHECKS = (skill_files, tool_use, tool_contract, scenario_files, packages, nothing_private, documents, release.problems)


def everything(root: Path = ROOT) -> list[str]:
    problems = []
    for check in CHECKS:
        try:
            problems += check(root)
        except source.SourceError as wrong:
            problems.append(str(wrong))
    return problems
