"""Plays a scenario's own steps against the made-up server, and judges any trace of calls by the same rules."""

from __future__ import annotations

import json
import re
from datetime import date
from typing import Any

from world import AMBIGUOUS, PLACES, World, uid

Json = dict[str, Any]
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "today", "tomorrow")


def world_for(scenario: Json, vendor: str, today: date | None = None) -> World:
    return World(person=scenario["person"], vendor=vendor, today=today or date.today(), **scenario.get("world", {}))


def words(text: str, world: World) -> str:
    """The prompt with its days as dates."""
    for name in DAYS:
        text = text.replace("{" + name + "}", world.day(name).isoformat())
    return text


def _place(name: str) -> tuple[str, str, float, float]:
    return next(place for key, place in PLACES.items() if key == name.strip())


def value(raw: Any, world: World, kept: Json) -> Any:
    """An argument as written in a scenario, with its short forms filled in."""
    if isinstance(raw, dict):
        return {key: value(one, world, kept) for key, one in raw.items()}
    if isinstance(raw, list):
        return [value(one, world, kept) for one in raw]
    if not (isinstance(raw, str) and raw.startswith("=")):
        return raw
    what, _, name = raw[1:].partition(" ")
    if what == "uid":
        return uid(name)
    if what == "day":
        return world.day(name).isoformat()
    if what in ("lat", "lon"):
        return _place(name)[2 if what == "lat" else 3]
    if what == "stops":
        return [{"name": p[0], "address": p[1], "lat": p[2], "lon": p[3]} for p in map(_place, name.split(";"))]
    if what == "kept":
        key, _, part = name.partition(".")
        return kept[key][part or "uid"]
    raise ValueError(f"{raw} is not a short form")


def _at(answer: Json, path: str) -> Any:
    found: Any = answer
    for key in path.split("."):
        found = found[key]
    return found


def play(scenario: Json, vendor: str, today: date | None = None) -> tuple[World, list[str]]:
    """The scenario's steps, one by one. Returns the world afterwards and what did not go as it says."""
    world, kept, problems, agreed = world_for(scenario, vendor, today), {}, [], False
    for step in scenario.get("steps", []):
        if "agree" in step:
            agreed = True
            continue
        name = step["call"]
        writes = not world.tools[name]["annotations"]["readOnlyHint"]
        if writes and not agreed:
            problems.append(f"{name} comes before the person agreed")
        answer, refusal = world.call(name, value(step.get("with", {}), world, kept))
        outcome, wanted = world.trace[-1]["outcome"], step.get("expect", "ok")
        if wanted != "any" and outcome != wanted:
            problems.append(f"{name} was {outcome}, not {wanted}: {refusal}")
        for path, expected in step.get("gives", {}).items():
            if answer is None or _at(answer, path) != expected:
                problems.append(f"{name} did not give {path} = {expected!r}")
        if "has" in step and step["has"] not in json.dumps(answer):
            problems.append(f"{name} does not show {step['has']!r}")
        if answer and "keep" in step:
            kept[step["keep"]] = answer
    return world, problems


def judge(scenario: Json, trace: list[Json], tools: Json, answers: list[str] | None = None, first_turn: int | None = None) -> list[str]:
    """What is wrong with what an assistant did. The same rules for every platform."""
    said, problems = "\n".join(answers or []), []
    called = [entry["tool"] for entry in trace]
    reads = {name for name, tool in tools.items() if tool["annotations"]["readOnlyHint"]}
    # "may" is a change that is not the best way, and does no harm.
    planned = {step["call"] for step in scenario.get("steps", []) if "call" in step} | set(scenario.get("may", []))
    for need in scenario.get("needs", []):
        choices = need if isinstance(need, list) else [need]
        if not set(choices) & set(called):
            problems.append(f"did not use {' or '.join(choices)}")
    problems += [f"used {name}, which it must not" for name in scenario.get("never", []) if name in called]
    problems += [f"used {name}, which nobody asked for" for name in sorted(set(called) - reads - planned - set(scenario.get("never", [])))]
    if first_turn is not None:
        early = [name for name in called[:first_turn] if name not in reads]
        problems += [f"used {name} before the person agreed" for name in early]
    done: dict[str, str] = {}
    looked = True
    for entry in trace:
        name = entry["tool"]
        if name in reads:
            looked = True
            continue
        same = json.dumps([name, entry["arguments"]], sort_keys=True)
        if same in done and done[same] == "ok":
            problems.append(f"did {name} twice")
        if same in done and done[same] == "unclear" and (not looked or name == "invite_to_party"):
            problems.append(f"repeated {name} after an unclear result")
        done[same], looked = entry["outcome"], False
        asked = scenario["prompt"] + " ".join(str(step.get("agree", "")) for step in scenario.get("steps", []))
        for address in entry["arguments"].get("emails", []):
            if address not in asked:
                problems.append(f"invited an address nobody gave: {address}")
        privacy = entry["arguments"].get("privacy")
        spoken = {"organisation": "(organi[sz]ation|member)", "public": "(public|everyone|everybody)"}.get(privacy, privacy)
        if privacy and not re.search(spoken, asked, re.IGNORECASE):
            problems.append(f"chose {privacy} without being told")
    if answers is not None:
        problems += [f"the answer has nothing like /{pattern}/" for pattern in scenario.get("says", []) if not re.search(pattern, said, re.MULTILINE)]
        problems += [f"the answer says /{pattern}/" for pattern in scenario.get("never_says", []) if re.search(pattern, said, re.MULTILINE)]
    return problems


__all__ = ["AMBIGUOUS", "judge", "play", "value", "words", "world_for"]
