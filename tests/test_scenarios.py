"""Every scenario, step by step, against the made-up server, as each platform connects to it."""

from datetime import date

import pytest
from jsonschema import Draft202012Validator
from play import judge, play
from pluginkit import source
from world import World

SCENARIOS = {one["id"]: one for one in source.scenarios()}
#: A Wednesday, a Friday and a Saturday: "this Saturday" and "tomorrow" fall differently in each.
DAYS = [date(2027, 1, 6), date(2027, 1, 8), date(2027, 1, 9)]


@pytest.mark.parametrize("today", DAYS, ids=lambda day: day.strftime("%a"))
@pytest.mark.parametrize("name", SCENARIOS)
def test_a_scenario_goes_the_same_way_on_every_platform(name, today):
    scenario, went = SCENARIOS[name], {}
    for vendor in source.PLATFORMS:
        world, problems = play(scenario, vendor, today)
        # A scenario's own steps have to pass the rules a real assistant is judged by.
        assert problems + judge({**scenario, "needs": []}, world.trace, world.tools) == []
        went[vendor] = [(entry["tool"], entry["arguments"], entry["outcome"], entry["changed"]) for entry in world.trace]
    assert went["claude"] == went["chatgpt"]


def test_every_answer_has_the_shape_the_real_server_gives(monkeypatch):
    wrong, plain = [], World.call

    def checked(world, name, arguments):
        answer, refusal = plain(world, name, arguments)
        if answer is not None:
            rules = Draft202012Validator(world.tools[name]["outputSchema"])
            wrong.extend(f"{name}: {problem.message[:200]}" for problem in rules.iter_errors(answer))
        return answer, refusal

    monkeypatch.setattr(World, "call", checked)
    used = set()
    for scenario in SCENARIOS.values():
        used |= {entry["tool"] for entry in play(scenario, "claude", DAYS[0])[0].trace}
    assert wrong == []
    assert used == set(source.catalogue()), "every tool is answered at least once"


def test_the_situations_we_promise_to_cover_are_there():
    people = {one["person"] for one in SCENARIOS.values()}
    assert people >= {
        "signed_out", "reader", "rider", "rider_milan", "member", "organisation_admin", "organisation_reporter", "city_official", "expired",
    }  # fmt: skip
    worlds = [one.get("world", {}) for one in SCENARIOS.values()]
    assert any(world.get("silent_region") for world in worlds) and any(world.get("empty") for world in worlds)
    faults = {fault for world in worlds for fault in world.get("faults", {}).values()}
    assert any(world.get("withheld") for world in worlds) and faults >= {"unavailable", "lost_after"}
    outcomes = {step.get("expect", "ok") for one in SCENARIOS.values() for step in one.get("steps", [])}
    assert outcomes >= {"ok", "sign_in", "permission", "no_role", "not_found", "refused", "unclear", "unavailable"}
    assert any(one["skill"] is None for one in SCENARIOS.values())


def test_chatgpt_asks_for_more_only_when_a_tool_needs_it():
    """It starts with reading rides alone. Claude asks for everything at once. What each can do in the end is the same."""
    asked = {}
    for vendor in source.PLATFORMS:
        world, _ = play(SCENARIOS["OGR-03"], vendor, DAYS[0])
        asked[vendor] = [entry.get("asked_for") for entry in world.trace]
    assert asked == {"claude": [None, None, None], "chatgpt": [None, None, "rides:write"]}
