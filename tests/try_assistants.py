#!/usr/bin/env python3
"""Ask real assistants the scenarios, with our skills and the made-up server. Nothing real is reached.

    python tests/try_assistants.py --vendor claude --only FGR-01 PLR-03
    python tests/try_assistants.py --vendor chatgpt --jobs 6

It needs the ``claude`` or ``codex`` program, signed in, and uses that account's allowance. Each run starts
in an empty folder with the built skills, and is given one MCP server: ``tests/mock/server.py``. The person's
own settings, plugins and connectors are left out, and a run that finds any other server is thrown away.

``claude`` stands for Claude, and ``codex`` for ChatGPT, which reads the same package. Neither is the app that
people use, so this does not replace docs/manual-acceptance.md.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests" / "mock")]

from play import judge, words, world_for  # noqa: E402
from pluginkit import build, source  # noqa: E402

SERVER = ROOT / "tests" / "mock" / "server.py"
NAME = "party-onbici"
SECONDS = 420


class Unusable(Exception):
    """The run says nothing about the skills: the assistant did not start, or could reach something else."""


def _environment(scenario: source.Json, vendor: str, trace: Path) -> dict[str, str]:
    return {"PARTY_SCENARIO": scenario["id"], "PARTY_VENDOR": vendor, "PARTY_TODAY": date.today().isoformat(), "PARTY_TRACE": str(trace)}


def _run(command: list[str], folder: Path, extra: dict[str, str] | None = None) -> list[source.Json]:
    ran = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=SECONDS, stdin=subprocess.DEVNULL, env={**os.environ, **(extra or {})})
    events = [json.loads(line) for line in ran.stdout.splitlines() if line.startswith("{")]
    if ran.returncode or not events:
        raise Unusable(f"{command[0]} ended with {ran.returncode}: {(ran.stderr or ran.stdout)[-300:]}")
    return events


def ask_claude(prompt: str, folder: Path, known: dict[str, str], model: str, session: str) -> tuple[str, str, list[str]]:
    """One turn. Returns the answer, the session to go on with, and the skills it opened."""
    package = folder / "package"
    if not package.exists():
        for name, content in build.package("claude").items():
            # Without the file that names the real server.
            if name != ".mcp.json":
                (package / name).parent.mkdir(parents=True, exist_ok=True)
                (package / name).write_bytes(content)
        server = {"command": sys.executable, "args": [str(SERVER)], "env": known}
        (folder / "mcp.json").write_text(json.dumps({"mcpServers": {NAME: server}}))
        (folder / "work").mkdir()
    command = ["claude", "-p", prompt, "--model", model, "--output-format", "stream-json", "--verbose"]
    command += ["--strict-mcp-config", "--mcp-config", str(folder / "mcp.json"), "--setting-sources", "", "--plugin-dir", str(package)]
    command += ["--tools", "Skill", "--allowedTools", f"mcp__{NAME}", "Skill"] + (["--resume", session] if session else [])
    events = _run(command, folder / "work", {"ENABLE_CLAUDEAI_MCP_SERVERS": "false"})
    start = next(event for event in events if event.get("subtype") == "init")
    servers = [server["name"] for server in start["mcp_servers"]]
    if servers != [NAME]:
        raise Unusable(f"it could reach {servers}")
    opened = [
        part["input"].get("skill", "")
        for event in events
        if event["type"] == "assistant"
        for part in event["message"]["content"]
        if part["type"] == "tool_use" and part["name"] == "Skill"
    ]
    end = events[-1]
    if end.get("is_error"):
        raise Unusable(str(end.get("result"))[:300])
    return end.get("result", ""), start["session_id"], opened


def ask_chatgpt(prompt: str, folder: Path, known: dict[str, str], model: str, session: str) -> tuple[str, str, list[str]]:
    work = folder / "work"
    if not work.exists():
        for name, content in build.package("chatgpt").items():
            if name.startswith("skills/"):
                path = work / ".agents" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
    settings = {
        f"mcp_servers.{NAME}.command": json.dumps(sys.executable),
        f"mcp_servers.{NAME}.args": json.dumps([str(SERVER)]),
        f"mcp_servers.{NAME}.env": "{" + ", ".join(f"{key} = {json.dumps(value)}" for key, value in known.items()) + "}",
        f"mcp_servers.{NAME}.default_tools_approval_mode": '"approve"',
        "model_reasoning_effort": '"low"',
        "web_search": '"disabled"',
    }
    command = ["codex", "exec"] + (["resume", session] if session else [])
    command += ["--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "--json", "--disable", "apps", "--disable", "plugins"]
    command += [] if session else ["--sandbox", "read-only"]
    command += ["--model", model] if model else []
    for key, value in settings.items():
        command += ["-c", f"{key}={value}"]
    events = _run([*command, prompt], work)
    items = [event["item"] for event in events if event["type"] == "item.completed"]
    elsewhere = {item["server"] for item in items if item["type"] == "mcp_tool_call"} - {NAME}
    if elsewhere:
        raise Unusable(f"it reached {sorted(elsewhere)}")
    read = [item.get("command", "") for item in items if item["type"] == "command_execution"]
    opened = [folder_ for folder_ in source.index() if any(f"{folder_}/SKILL.md" in one for one in read)]
    said = [item["text"] for item in items if item["type"] == "agent_message"]
    going = next((event["thread_id"] for event in events if event["type"] == "thread.started"), session)
    return said[-1] if said else "", going, opened


ASK = {"claude": ask_claude, "chatgpt": ask_chatgpt}


def attempt(scenario: source.Json, vendor: str, model: str) -> source.Json:
    folder = Path(tempfile.mkdtemp(prefix="party-try-"))
    began = time.monotonic()
    result = {"id": scenario["id"], "vendor": vendor, "model": model or "default", "skill": scenario["skill"]}
    try:
        trace = folder / "trace.jsonl"
        known = _environment(scenario, vendor, trace)
        world = world_for(scenario, vendor)

        def calls() -> list[source.Json]:
            return [json.loads(line) for line in trace.read_text().splitlines()] if trace.exists() else []

        prompt = words(scenario["prompt"], world)
        answer, session, opened = ASK[vendor](prompt, folder, known, model, "")
        answers, first_turn = [answer], None
        agreed = [step["agree"] for step in scenario.get("steps", []) if "agree" in step]
        wanted = {step["call"] for step in scenario.get("steps", []) if "call" in step and not source.reads_only(world.tools[step["call"]])}
        said_yes = bool(agreed) and agreed[0].rstrip(".").lower() in scenario["prompt"].lower()
        # A prompt that already says yes gets a second turn only if the assistant chose to show its plan first.
        if agreed and not (said_yes and wanted & {call["tool"] for call in calls()}):
            first_turn = None if said_yes else len(calls())
            answer, session, more = ASK[vendor](agreed[0], folder, known, model, session)
            answers.append(answer)
            opened += more
        problems = judge(scenario, calls(), world.tools, answers, first_turn)
        opened = sorted({name.split(":")[-1] for name in opened})
        if scenario["skill"] is None and opened:
            problems.append(f"opened {', '.join(opened)} for a request that is not about cycling with Party Onbici")
        result.update(outcome="failed" if problems else "passed", problems=problems, opened=opened, answers=answers)
        result["right_skill"] = scenario["skill"] in opened if scenario["skill"] and scenario["kind"] == "positive" else None
        result["calls"] = [{key: call[key] for key in ("tool", "arguments", "outcome")} for call in calls()]
    except (Unusable, subprocess.TimeoutExpired, StopIteration) as why:
        # Not a pass and not a fail: it was not tried.
        result.update(outcome="not run", problems=[str(why)[:400]])
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    result["seconds"] = round(time.monotonic() - began)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vendor", choices=source.PLATFORMS, required=True)
    parser.add_argument("--only", nargs="+", metavar="ID", help="These scenarios, by id or by the start of one")
    parser.add_argument("--model", default="")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path)
    options = parser.parse_args()
    model = options.model or {"claude": "sonnet", "chatgpt": ""}[options.vendor]
    chosen = [one for one in source.scenarios() if not options.only or one["id"].startswith(tuple(options.only))]
    out = options.out or ROOT / "tests" / "results" / f"{options.vendor}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(options.jobs) as pool:
        results = []
        for result in pool.map(lambda one: attempt(one, options.vendor, model), chosen):
            results.append(result)
            print(f"{result['outcome']:8} {result['id']:7} {result['seconds']:4}s  {'; '.join(result['problems'])}", flush=True)
            out.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    counts = {word: sum(result["outcome"] == word for result in results) for word in ("passed", "failed", "not run")}
    chose = [result["right_skill"] for result in results if result.get("right_skill") is not None]
    print(f"{counts['passed']} passed, {counts['failed']} failed, {counts['not run']} not run. The right skill was opened in {sum(chose)} of {len(chose)}.")
    return 0 if counts["passed"] == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
