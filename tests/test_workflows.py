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
    assert release["jobs"]["build"]["if"] == "github.ref == 'refs/heads/main'"
    assert release["jobs"]["release"]["needs"] == "build"
