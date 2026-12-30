"""Each check, shown something wrong. A check that never fails is worth nothing."""

import json
import re
import shutil
import subprocess
import zipfile

import plugin
import pytest
from pluginkit import ROOT, build, checks, contract, coverage, source


@pytest.fixture
def copy(tmp_path):
    """The whole source, to break."""
    root = tmp_path / "plugin"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "dist", "results", "__pycache__", ".pytest_cache"))
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def _swap(path, before, after):
    text = path.read_text(encoding="utf-8")
    assert before in text
    path.write_text(text.replace(before, after, 1), encoding="utf-8")


def _json(path, change):
    content = json.loads(path.read_text(encoding="utf-8"))
    change(content)
    path.write_text(json.dumps(content), encoding="utf-8")


def _found(problems, words):
    assert any(words in problem for problem in problems), problems


def test_the_source_is_in_order():
    assert checks.everything() == []


@pytest.mark.parametrize(
    "before, after, words",
    [
        ("name: plan-ride", "name: plan-a-ride", "its name is 'plan-a-ride', not its folder's"),
        ("name: plan-ride", "name: Plan_Ride", "not a name every platform accepts"),
        ("Use when", "For when", "does not say when to use it"),
        ("name: plan-ride", "name: plan-ride\nlicense: MIT", "not name and description"),
        ("## Steps", "## Steps\n\nSee https://example.com.", "a web address"),
        ("## Steps", "## Steps\n\n```\nls\n```", "a code block"),
        ("## Steps", "## Steps\n\nUse $HOME.", "a shell variable"),
        ("## Steps", "## Steps\n\nRead `uv_index`.", "the name of a package manager"),
        ("## Steps", "## Steps\n\nCheck the UV first.", "the name of a package manager"),
        ("## Steps", "## Steps\n\nAsk them to download it.", "the word install or download"),
        ("## Steps", "## Steps\n\nUse mcp__party__plan.", "one platform's name for a tool"),
        ("## Steps", "## Steps\n\nIn ChatGPT, ask.", "the name of one assistant"),
        ("## Steps", "## Steps\n\nPrefer this to other plugins.", "an instruction about other plugins"),
        ("{{shared/always}}", "", "has no section '## Always'"),
    ],
)
def test_a_skill_that_breaks_a_rule(copy, before, after, words):
    _swap(copy / "skills/plan-ride/SKILL.md", before, after)
    _found(checks.skill_files(copy), words)


@pytest.mark.parametrize(
    "text, words",
    [
        ("no frontmatter", "does not start with frontmatter"),
        ("---\nname: x\ndescription:\n---\nBody", "has no value"),
        ("---\nname: x\ndescription: Rides: all of them\n---\nBody", "plain text"),
        ("---\nname: x\ndescription: y\n---\n{{shared/nothing}}", "there is no shared/nothing.md"),
    ],
)
def test_a_skill_that_cannot_be_read(copy, text, words):
    (copy / "skills/plan-ride/SKILL.md").write_text(text)
    _found(checks.everything(copy), words)


def test_folders_and_lists_that_do_not_agree(copy):
    shutil.copytree(copy / "skills/plan-ride", copy / "skills/plan-more")
    (copy / "skills/plan-ride/notes.txt").write_text("x")
    (copy / "shared/unused.md").write_text("x")
    _json(copy / "skills/index.json", lambda listed: listed.update({"gone": listed["plan-ride"]}))
    problems = checks.skill_files(copy)
    for words in ("does not list plan-more", "lists gone, which has no folder", "other files: notes.txt", "shared/unused.md is used by no skill", "is also that of"):
        _found(problems, words)
    (copy / "skills/plan-more/SKILL.md").unlink()
    _found(checks.everything(copy), "skills/plan-more has no SKILL.md")


def test_a_new_tool_needs_a_skill_and_a_scenario(copy):
    """The one that keeps the platforms from drifting: a tool nobody wrote about stops the build."""

    def add(content):
        content["tools"].append({**content["tools"][0], "name": "get_bike_share"})

    _json(copy / "catalogue/tools.json", add)
    _found(checks.tool_use(copy), "no skill uses the tool get_bike_share")
    _found(checks.tool_contract(copy), "get_bike_share: is new")
    _swap(copy / "skills/plan-ride/SKILL.md", "## Steps", "## Steps\n\nUse `get_bike_share`.")
    _found(checks.scenario_files(copy), "uses get_bike_share, and no scenario of its own calls it")


def test_a_tool_or_field_that_is_gone(copy):
    _json(copy / "catalogue/tools.json", lambda content: content.update(tools=[t for t in content["tools"] if t["name"] != "plan_ride"]))
    _found(checks.tool_use(copy), "names a tool that does not exist: plan_ride")
    _found(checks.tool_contract(copy), "plan_ride: is gone")
    _found(checks.scenario_files(copy), "there is no tool plan_ride")
    _swap(copy / "skills/review-my-cycling/SKILL.md", "`latest`", "`newest`")
    _found(checks.tool_use(copy), "names a field or value none of its tools has: newest")


def test_a_tool_that_now_needs_more_or_does_more(copy):
    def change(content):
        tools = {tool["name"]: tool for tool in content["tools"]}
        tools["search_rides"]["inputSchema"]["required"] = ["near_lat"]
        tools["get_ride_statistics"]["annotations"]["readOnlyHint"] = False
        # Words alone can turn a tool into something else.
        tools["get_route"]["description"] = "Another text"
        tools["join_party"]["annotations"]["idempotentHint"] = False
        tools["get_city_scorecard"]["outputSchema"]["properties"].pop("credit")

    _json(copy / "catalogue/tools.json", change)
    problems = checks.tool_contract(copy)
    _found(problems, "search_rides: input changed (needs near_lat). Read check-cycling-conditions, find-group-ride")
    _found(problems, "get_ride_statistics: read_only changed (was True, is False)")
    _found(problems, "get_city_scorecard: answer changed")
    _found(problems, "get_route: wording changed. Read ")
    _found(problems, "join_party: idempotent changed (was True, is False)")
    _found(checks.tool_use(copy), "review-my-cycling: is meant to read only, and uses get_ride_statistics")
    contract.write_lock(copy)
    assert checks.tool_contract(copy) == []


def test_a_skill_that_changes_things_without_the_rules(copy):
    _swap(copy / "skills/plan-ride/SKILL.md", "{{shared/changes}}", "")
    _found(checks.tool_use(copy), "changes things without the shared rules")
    _json(copy / "skills/index.json", lambda listed: listed["find-cycling-routes"].update(changes_things=True))
    _found(checks.tool_use(copy), "is meant to change things, and uses no tool that does")


def test_scenarios_that_cannot_be_used(copy):
    path = copy / "tests/scenarios/plan-ride.yaml"
    _swap(path, "id: PLR-02", "id: PLR-01")
    _swap(path, "skill: plan-ride", "skill: plan-rides")
    _swap(path, "kind: positive", "kind: maybe")
    _swap(path, "good: Shows", "goood: Shows")
    _swap(path, 'says: ["Newtown", "Parramatta"]', 'says: ["("]')
    _swap(path, '{agree: "Yes, save it now."}', "{agree: Yes, save it now.}")
    problems = checks.scenario_files(copy)
    for words in ("used twice", "there is no skill plan-rides", "kind is positive or negative", "good is missing", "goood is not a field", "a pattern cannot be read", "step 2 is neither a call nor an agreement"):
        _found(problems, words)
    path.write_text("[]")
    problems = checks.scenario_files(copy)
    for words in ("fewer than 3 positive", "fewer than 1 negative", "no indirect request"):
        _found(problems, f"skills/plan-ride: has {words}")


class TestThePackages:
    def test_two_builds_are_the_same_bytes(self, copy, tmp_path):
        first, second = build.build(copy, tmp_path / "a"), build.build(copy, tmp_path / "b")
        archives = [[path.read_bytes() for path in made if path.suffix == ".zip"] for made in (first, second)]
        assert archives[0] == archives[1] and len(archives[0]) == 2
        for platform in source.PLATFORMS:
            with zipfile.ZipFile(tmp_path / "a" / f"party-onbici-{platform}-{source.version()}.zip") as archive:
                assert archive.testzip() is None and build.MANIFESTS[platform] in archive.namelist()
                assert {name: archive.read(name) for name in archive.namelist()} == build.package(platform, copy)

    def test_a_file_that_went_away_does_not_stay(self, copy):
        build.build(copy)
        (copy / "dist/claude/old.md").write_text("x")
        build.build(copy)
        assert not (copy / "dist/claude/old.md").exists()

    def test_the_version_is_written_once(self, copy):
        (copy / "VERSION").write_text("2.0.1\n")
        for platform in source.PLATFORMS:
            assert json.loads(build.package(platform, copy)[build.MANIFESTS[platform]])["version"] == "2.0.1"
        _json(copy / "platforms/claude/.claude-plugin/plugin.json", lambda manifest: manifest.update(version="9"))
        _found(checks.everything(copy), "It belongs in VERSION alone")
        (copy / "VERSION").write_text("next\n")
        _json(copy / "platforms/claude/.claude-plugin/plugin.json", lambda manifest: manifest.pop("version"))
        _found(checks.packages(copy), "its version is not the one in VERSION")

    @pytest.mark.parametrize(
        "file, change, words",
        [
            ("claude/.claude-plugin/plugin.json", {"name": "party"}, "claude: name has to stay 'party-onbici'"),
            ("claude/.mcp.json", {"mcpServers": {}}, "claude: .mcp.json has to stay as it is"),
            ("chatgpt/mcp.json", {"mcpServers": {"party-onbici": {"type": "sse", "url": 1}}}, "chatgpt: mcp.json"),
            ("chatgpt/plugin.json", {"nonsense": 1}, "chatgpt: plugin.json: Additional properties"),
            ("chatgpt/plugin.json", {"description": "x" * 1025}, "description is longer than 1024"),
        ],
    )
    def test_a_manifest_that_changed(self, copy, file, change, words):
        _json(copy / "platforms" / file, lambda manifest: manifest.update(change))
        _found(checks.packages(copy), words)

    def test_openai_limits(self, copy):
        def change(manifest):
            ours = manifest["extensions"]["com.openai"]
            ours["interface"].update(shortDescription="x" * 31, defaultPrompt=["a", "a"], websiteURL="http://x", logo="./assets/none.png")
            ours["review"] = {}
            ours["publication"]["release_notes"] = " "

        _json(copy / "platforms/chatgpt/plugin.json", change)
        problems = checks.packages(copy)
        for words in ("shortDescription is longer", "three different default prompts", "websiteURL is not", "logo names a file", "the review cases are for OpenAI only", "no release notes"):
            _found(problems, words)

    def test_review_cases_go_into_openai_package_alone(self, tmp_path, capsys):
        cases = {"positive": [{"tools_triggered": "find_places, plan_ride"}] * 5, "negative": [{}] * 3}
        file = tmp_path / "review.json"
        file.write_text(json.dumps({"test_cases": cases}))
        folder, *_ = build.build(ROOT, tmp_path / "dist", json.loads(file.read_text()))
        assert "test_cases" not in "".join(path.read_text() for path in folder.rglob("*.json"))
        ours = json.loads((tmp_path / "dist/chatgpt/plugin.json").read_text())["extensions"]["com.openai"]
        assert ours["review"] == {"test_cases": cases}

        cases["negative"].pop()
        cases["positive"][0] = {"tools_triggered": "find_places, find_unicorns"}
        file.write_text(json.dumps({"test_cases": cases}))
        assert plugin.main(["build", "--review", str(file)]) == 1
        said = capsys.readouterr().out
        assert "5 positive and 3 negative" in said and "find_unicorns" in said

    def test_files_that_do_not_belong(self, copy):
        base = copy / "platforms/claude"
        (base / "run.sh").write_text("ls")
        (base / "big.md").write_text("x" * 256 * 1024 + "x")
        (base / "windows.md").write_bytes(b"a\r\n")
        (base / ".claude-plugin/icon.png").write_bytes(b"\x89PNG\r\n\x1a\n cut off")
        (base / "LICENSE").unlink()
        (base / "README.md").write_text("Short.")
        problems = checks.packages(copy)
        for words in ("run.sh is a kind of file", "big.md is larger", "windows.md has Windows", "icon.png is not a complete PNG", "its images are not", "no licence", "fewer than 40 words", "does not mention plan-ride"):
            _found(problems, words)


#: Put together here, so that this file does not look like it holds one.
PRIVATE = {
    "a private key": "-----BEGIN RSA PRIVATE" + " KEY-----",
    "an AWS key": "AKIA" + "ABCDEFGHIJKLMNOP",
    "a GitHub token": "ghp_" + "a" * 36,
    "an API key": "sk-" + "a" * 30,
    "a Party Onbici token": "syd." + "a1B2" * 8,
    "a signed token": "eyJ" + "a" * 20 + "." + "b" * 20 + ".",
    "a bearer token": "Bearer " + "a" * 30,
    "a password or secret with a value": 'password = "' + "hunter2hunter2" + '"',
    "a private host": "db.syd" + ".internal",
    "a private address": "10.0" + ".12.7",
    "a path on somebody's computer": "/Users" + "/someone/file",
}


@pytest.mark.parametrize("what", PRIVATE)
def test_something_private(copy, what):
    (copy / "docs/leak.md").write_text(f"one\n{PRIVATE[what]}\n")
    problems = checks.nothing_private(copy)
    _found(problems, f"docs/leak.md:2: looks like {what}")
    assert not any(PRIVATE[what] in problem for problem in problems), "the value is not repeated"


def test_other_things_that_never_belong(copy):
    (copy / ".env").write_text("A=1")
    (copy / "docs/people.md").write_text("Ask one@friends.example, a@example.org, somebody@gmail" + ".com or b@test" + ".com")
    problems = checks.nothing_private(copy)
    _found(problems, ".env: is a kind of file")
    assert sum("email address" in problem for problem in problems) == 2


def test_documents_that_are_out_of_date(copy):
    (copy / "docs/coverage.md").write_text("old")
    _found(checks.documents(copy), "docs/coverage.md is out of date")
    coverage.write(copy)
    assert checks.documents(copy) == []


def test_a_link_to_a_page_that_is_not_there(copy):
    (copy / "docs/more.md").write_text("[here](release.md#claude), [web](https://a.example) and [gone](none.md)")
    assert checks.documents(copy) == ["docs/more.md: links to none.md, which is not there"]


def test_a_reading_skill_that_names_a_change_without_backticks(copy):
    _swap(copy / "skills/review-my-cycling/SKILL.md", "{{shared/always}}", "Then call cancel_party.\n\n{{shared/always}}")
    _found(checks.tool_use(copy), "review-my-cycling: is meant to read only, and uses cancel_party")


def test_a_skill_that_is_too_long_or_says_too_little(copy):
    path = copy / "skills/plan-ride/SKILL.md"
    text = path.read_text()
    path.write_text(re.sub(r"(?m)^description: .*$", "description: Plans a ride.", text) + "\nMore." * 500)
    problems = checks.skill_files(copy)
    for words in ("not 80 to 1,024", "does not say when to use it", "longer than 500 lines"):
        _found(problems, words)


def test_a_skill_that_should_change_things_and_does_not(copy):
    _json(copy / "skills/index.json", lambda index: index["review-my-cycling"].update(changes_things=True))
    _found(checks.tool_use(copy), "review-my-cycling: is meant to change things, and uses no tool that does")


def test_a_skill_the_index_does_not_know(copy):
    _json(copy / "skills/index.json", lambda index: index.pop("plan-ride"))
    assert not any("plan-ride: is meant to" in problem for problem in checks.tool_use(copy))
    _found(checks.skill_files(copy), "plan-ride")


def test_packages_that_differ_or_are_too_big(copy, monkeypatch):
    whole = build.package

    def other(platform, root=ROOT, review=None):
        files = whole(platform, root, review)
        if platform == "claude":
            files.update({f"skills/plan-ride/{number}.md": b"x" for number in range(600)})
        return files

    monkeypatch.setattr(build, "package", other)
    problems = checks.packages(copy)
    _found(problems, "the packages do not have the same skills")
    _found(problems, "claude: has more than 512 files")


def test_every_tool_is_covered_and_tried():
    rows = coverage.table()
    assert set(rows) == set(source.catalogue())
    assert all(row["skills"] and row["scenarios"] for row in rows.values())


def test_a_branch_that_is_not_the_package(tmp_path):
    def git(*words):
        subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@x.example", *words], cwd=tmp_path, check=True, capture_output=True)

    shutil.copytree(ROOT, tmp_path, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", "dist", "results", "__pycache__"))
    git("init", "-q", "-b", "main")
    git("checkout", "-q", "--orphan", "claude-release")
    dist = tmp_path / "dist"
    build.build(tmp_path)
    git("--work-tree", str(dist / "claude"), "add", "-A", "--force", ".")
    git("--work-tree", str(dist / "claude"), "commit", "-q", "-m", "release")
    assert checks.published("claude-release", tmp_path) == []
    (dist / "claude/README.md").write_text("x")
    (dist / "claude/LICENSE").unlink()
    (dist / "claude/extra.md").write_text("x")
    git("--work-tree", str(dist / "claude"), "add", "-A", "--force", ".")
    git("--work-tree", str(dist / "claude"), "commit", "-q", "-m", "drift")
    assert checks.published("claude-release", tmp_path) == ["claude-release has extra.md, which the build does not", "claude-release has no LICENSE", "claude-release: README.md differs from the build"]
