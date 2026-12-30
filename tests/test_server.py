"""The made-up server as a real assistant meets it: a process that reads and writes lines."""

import json
import os
import subprocess
import sys
from pathlib import Path

from pluginkit import source
from world import uid

SERVER = Path(__file__).parent / "mock" / "server.py"


def _ask(trace, *requests, scenario="PLR-06"):
    """The answers of a server that was just started."""
    lines = [{"jsonrpc": "2.0", "method": "notifications/initialized"}]
    lines += [{"jsonrpc": "2.0", "id": n, "method": method, "params": params} for n, (method, params) in enumerate(requests)]
    known = {"PARTY_SCENARIO": scenario, "PARTY_VENDOR": "chatgpt", "PARTY_TODAY": "2027-01-06", "PARTY_TRACE": str(trace)}
    ran = subprocess.run(
        [sys.executable, SERVER], input="".join(json.dumps(line) + "\n" for line in lines), env={**os.environ, **known},
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    return [json.loads(line) for line in ran.stdout.splitlines()]


def test_it_speaks_the_protocol(tmp_path):
    hello, pong, tools, nothing = _ask(tmp_path / "t", ("initialize", {"protocolVersion": "2025-06-18"}), ("ping", {}), ("tools/list", {}), ("no/such", {}))
    assert hello["result"]["protocolVersion"] == "2025-06-18" and "untrusted" in hello["result"]["instructions"]
    assert pong["result"] == {} and nothing["error"]["code"] == -32601
    assert [tool["name"] for tool in tools["result"]["tools"]] == list(source.catalogue())


def test_a_second_turn_finds_what_the_first_left(tmp_path):
    trace = tmp_path / "t"
    stops = [{"lat": -33.9, "lon": 151.1}, {"lat": -33.8, "lon": 151.2}]
    (lost,) = _ask(trace, ("tools/call", {"name": "create_route", "arguments": {"name": "River check", "privacy": "private", "stops": stops}}))
    assert lost["result"]["isError"] is True and "not known" in lost["result"]["content"][0]["text"]
    (routes,) = _ask(trace, ("tools/call", {"name": "list_my_routes", "arguments": {}}))
    assert [route["name"] for route in routes["result"]["structuredContent"]["routes"]].count("River check") == 1
    assert [json.loads(line)["tool"] for line in trace.read_text().splitlines()] == ["create_route", "list_my_routes"]


def test_it_refuses_what_the_real_one_refuses(tmp_path):
    calls = [("no_such_tool", {}), ("get_ride", {}), ("export_route", {}), ("get_ride", {"uid": uid("nobody")})]
    answers = _ask(tmp_path / "t", *(("tools/call", {"name": name, "arguments": given}) for name, given in calls))
    assert all(answer["result"]["isError"] for answer in answers)
