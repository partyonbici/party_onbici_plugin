#!/usr/bin/env python3
"""Build and check the Party Onbici plugin. Run ``python scripts/plugin.py --help``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pluginkit import ROOT, build, contract, release, source  # noqa: E402


def _say(problems: list[str], good: str) -> int:
    for problem in problems:
        print(f"PROBLEM  {problem}")
    print(f"{len(problems)} problem(s)." if problems else good)
    return 1 if problems else 0


def command_build(options: argparse.Namespace) -> int:
    from pluginkit import checks

    review = json.loads(options.review.read_text(encoding="utf-8")) if options.review else None
    problems = checks.review(review) if review else []
    if problems:
        return _say(problems, "")
    for path in build.build(review=review):
        print(path.relative_to(ROOT))
    if not review:
        print("The ChatGPT package has no review cases. Give them with --review before you upload it.")
    return 0


def command_check(_options: argparse.Namespace) -> int:
    from pluginkit import checks

    return _say(checks.everything(), "Everything checked is in order.")


def command_docs(_options: argparse.Namespace) -> int:
    from pluginkit import coverage

    for path in coverage.write():
        print(path.relative_to(ROOT))
    return 0


def command_accept(_options: argparse.Namespace) -> int:
    """Say that the skills were read again after a tool changed."""
    for line in contract.differences(contract.lock(), contract.current()) or ["Nothing had changed."]:
        print(line)
    contract.write_lock()
    return 0


def command_catalogue(options: argparse.Namespace) -> int:
    live = contract.ask_server(options.server)
    found = contract.differences(contract.current(), {tool["name"]: contract.of(tool) for tool in live})
    if options.write:
        contract.write_catalogue(live)
        print("Wrote catalogue/tools.json")
        return 0
    return _say(found, f"The live server has the {len(live)} tools of the catalogue.")


def command_release(options: argparse.Namespace) -> int:
    from pluginkit import checks

    return _say(checks.published(options.ref), f"{options.ref} is the built Claude package.")


def command_notes(options: argparse.Namespace) -> int:
    try:
        print(release.notes(published=options.published), end="")
    except source.SourceError as wrong:
        return _say([str(wrong)], "")
    return 0


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, metavar="command")

    def add(name: str, run, words: str) -> argparse.ArgumentParser:
        one = commands.add_parser(name, help=words, description=words)
        one.set_defaults(run=run)
        return one

    built = add("build", command_build, "Write both packages to dist/.")
    built.add_argument("--review", type=Path, metavar="FILE", help="OpenAI's review cases, which are not kept here.")
    add("check", command_check, "Check the skills, manifests, scenarios and packages.")
    add("docs", command_docs, "Write the generated documents again.")
    add("accept", command_accept, "Accept the tools as they are now, after reading the skills that use them.")
    asked = add("catalogue", command_catalogue, "Compare the catalogue with the live server, without signing in.")
    asked.add_argument("--write", action="store_true", help="Replace catalogue/tools.json with what it answers.")
    asked.add_argument("--server", default=contract.SERVER)
    released = add("release-check", command_release, "Check that a branch holds exactly the built Claude package.")
    released.add_argument("--ref", default="claude-release")
    noted = add("notes", command_notes, "Print what CHANGELOG.md says about the version in VERSION, for its release.")
    noted.add_argument("--published", action="store_true", help="Refuse a version still marked as not released.")
    options = parser.parse_args(arguments)
    return options.run(options)


if __name__ == "__main__":
    sys.exit(main())
