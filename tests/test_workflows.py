"""The workflows of a public repository: fixed versions, little permission, and a release that only a person starts."""

import re

import pytest
import yaml
from pluginkit import ROOT

WORKFLOWS = {path.name: yaml.safe_load(path.read_text(encoding="utf-8")) for path in (ROOT / ".github/workflows").glob("*.yml")}


def _steps(workflow):
    return [step for job in workflow["jobs"].values() for step in job["steps"]]


@pytest.mark.parametrize("name", WORKFLOWS)
def test_every_workflow(name):
    workflow = WORKFLOWS[name]
    assert workflow["permissions"] == {"contents": "read"}
    assert all("timeout-minutes" in job for job in workflow["jobs"].values())
    for step in _steps(workflow):
        used = step.get("uses", "")
        assert not used or re.search(r"@[0-9a-f]{40}$|^docker://[a-z/]+:\d+\.\d+\.\d+$", used), f"{used} can change under us"
        assert "actions/checkout@" not in used or step["with"]["persist-credentials"] is False
        assert "${{" not in step.get("run", ""), "a value from outside goes through env, not into the script"


def test_nothing_runs_with_the_rights_of_the_repository_for_a_stranger():
    for name, workflow in WORKFLOWS.items():
        assert "pull_request_target" not in workflow[True], name  # PyYAML reads a bare `on:` as True


def test_only_the_release_job_may_write_and_it_runs_nothing_of_ours():
    writing = {(name, job): steps["permissions"] for name, flow in WORKFLOWS.items() for job, steps in flow["jobs"].items() if "permissions" in steps}
    assert writing == {("release.yml", "release"): {"contents": "write"}}
    steps = WORKFLOWS["release.yml"]["jobs"]["release"]["steps"]
    assert not any("checkout" in step.get("uses", "") or "python" in step.get("run", "") for step in steps)


def test_a_person_starts_a_release_from_main():
    release = WORKFLOWS["release.yml"]
    assert list(release[True]) == ["workflow_dispatch"]
    assert release["jobs"]["check"]["if"] == "github.ref == 'refs/heads/main'"
    assert (release["jobs"]["build"]["needs"], release["jobs"]["release"]["needs"]) == ("check", "build")


def test_the_package_is_made_where_nothing_was_downloaded_to_run():
    jobs = WORKFLOWS["release.yml"]["jobs"]
    runs = {name: " ".join(step.get("run", "") for step in job["steps"]) for name, job in jobs.items()}
    assert [name for name, run in runs.items() if "plugin.py build" in run] == ["build"]
    assert [name for name, run in runs.items() if re.search(r"pip|npx|curl", run)] == ["check"]


def test_every_test_tool_is_pinned_to_its_contents():
    lines = (ROOT / "requirements-dev.txt").read_text().replace("\\\n", " ").splitlines()
    pinned = [line for line in lines if line.strip() and not line.startswith("#")]
    assert pinned and all("==" in line and "--hash=sha256:" in line for line in pinned)


def test_the_test_tools_install_on_windows_and_on_the_oldest_python_we_promise():
    """Dependabot's pip mode left out what only they need, and the checks on Linux did not notice."""
    pinned = (ROOT / "requirements-dev.txt").read_text()
    oldest = re.search(r"^Python (3\.\d+) or later", (ROOT / "README.md").read_text(), re.MULTILINE)[1]
    assert f"--universal --python-version {oldest} " in pinned.splitlines()[1]
    assert re.search(r"^colorama==.* sys_platform == 'win32'", pinned, re.MULTILINE), "pytest needs it on Windows"
    assert oldest in WORKFLOWS["validate.yml"]["jobs"]["source"]["strategy"]["matrix"]["python"]
    updates = yaml.safe_load((ROOT / ".github/dependabot.yml").read_text())["updates"]
    assert {update["package-ecosystem"] for update in updates} == {"github-actions", "uv"}
