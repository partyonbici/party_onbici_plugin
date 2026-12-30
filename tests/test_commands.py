"""The commands people and the workflows run. None of them reaches the real server."""

import io
import json
import shutil
import subprocess

import plugin
import pytest
from pluginkit import ROOT, build, checks, contract, coverage, release, source


@pytest.fixture
def copy(tmp_path, monkeypatch):
    """The commands, working on a copy of the source."""
    root = tmp_path / "plugin"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "dist", "results", "__pycache__", ".pytest_cache"))
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    monkeypatch.setattr(plugin, "ROOT", root)
    for module in (build, checks, contract, coverage, release, source):
        for function in vars(module).values():
            if callable(function) and getattr(function, "__defaults__", None) and ROOT in function.__defaults__:
                monkeypatch.setattr(function, "__defaults__", tuple(root if one is ROOT else one for one in function.__defaults__))
    return root


@pytest.fixture
def server(monkeypatch):
    """What the live server would answer, and what it was asked."""
    asked = []

    def answer(request, timeout):
        asked.append(request)
        return io.StringIO(json.dumps({"result": {"tools": [{**tool, "more": 1} for tool in server.tools]}}))

    server.tools = list(source.catalogue().values())
    server.asked = asked
    monkeypatch.setattr(contract.urllib.request, "urlopen", answer)
    return server


def test_build_says_when_the_review_cases_are_missing(copy, capsys):
    assert plugin.main(["build"]) == 0
    out = capsys.readouterr().out
    assert f"dist/party-onbici-claude-{source.version()}.zip" in out and "no review cases" in out


def test_build_with_review_cases(copy, tmp_path, capsys):
    case = {"description": "d", "prompt": "p", "tools_triggered": "plan_ride", "expected_behavior": "e"}
    cases = {"test_cases": {"positive": [case] * 5, "negative": [case] * 3}}
    (tmp_path / "review.json").write_text(json.dumps(cases))
    assert plugin.main(["build", "--review", str(tmp_path / "review.json")]) == 0
    assert "no review cases" not in capsys.readouterr().out
    cases["test_cases"]["positive"].pop()
    (tmp_path / "review.json").write_text(json.dumps(cases))
    assert plugin.main(["build", "--review", str(tmp_path / "review.json")]) == 1
    assert "5 positive and 3 negative" in capsys.readouterr().out


def test_check(copy, capsys):
    assert plugin.main(["check"]) == 0
    assert "in order" in capsys.readouterr().out
    (copy / "docs/more.md").write_text("[gone](none.md)")
    assert plugin.main(["check"]) == 1
    assert "PROBLEM  docs/more.md: links to none.md" in capsys.readouterr().out


def test_docs(copy, capsys):
    (copy / "docs/coverage.md").write_text("old")
    assert plugin.main(["docs"]) == 0
    assert "docs/coverage.md" in capsys.readouterr().out
    assert (copy / "docs/coverage.md").read_text() == (ROOT / "docs/coverage.md").read_text()


def test_accept_says_what_changed_once(copy, capsys):
    path = copy / "catalogue/contract.lock.json"
    old = json.loads(path.read_text())
    del old["plan_ride"]
    path.write_text(json.dumps(old))
    assert plugin.main(["accept"]) == 0
    assert "plan_ride" in capsys.readouterr().out
    assert plugin.main(["accept"]) == 0
    assert "Nothing had changed." in capsys.readouterr().out


def test_catalogue_compares_and_writes(copy, server, capsys):
    assert plugin.main(["catalogue"]) == 0
    assert f"the {len(server.tools)} tools" in capsys.readouterr().out
    request = server.asked[0]
    assert request.full_url == contract.SERVER and "Authorization" not in request.headers
    assert json.loads(request.data)["method"] == "tools/list"
    gone = server.tools.pop()["name"]
    assert plugin.main(["catalogue"]) == 1
    assert gone in capsys.readouterr().out
    assert plugin.main(["catalogue", "--write"]) == 0
    written = json.loads((copy / "catalogue/tools.json").read_text())["tools"]
    assert gone not in {tool["name"] for tool in written} and "more" not in written[0]


def test_release_check(copy, capsys):
    git = ["git", "-C", str(copy), "-c", "user.name=T", "-c", "user.email=t@x.example"]
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "empty"], check=True)
    assert plugin.main(["release-check", "--ref", "HEAD"]) == 1
    assert "HEAD has no README.md" in capsys.readouterr().out


def test_notes(copy, capsys):
    (copy / "CHANGELOG.md").write_text(f"## {source.version()} (not released)\n\n- New.\n")
    assert plugin.main(["notes"]) == 0
    assert capsys.readouterr().out == "- New.\n"
    assert plugin.main(["notes", "--published"]) == 1
    assert "not released" in capsys.readouterr().out
