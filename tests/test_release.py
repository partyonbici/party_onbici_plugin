"""The notes of a release come from CHANGELOG.md, and only for the version in VERSION."""

import pytest
from pluginkit import checks, release, source


@pytest.fixture
def root(tmp_path):
    (tmp_path / "VERSION").write_text("2.0.0\n")
    return tmp_path


def _changes(root, text):
    (root / "CHANGELOG.md").write_text(f"# Changes\n\nWords for every version.\n\n{text}")


def test_the_notes_are_one_version_and_read_well_on_a_release_page(root):
    _changes(root, "## 2.0.0 (1 May 2027)\n\n### Added\n\n- One thing that goes on\n  to a second line. See [how](docs/a.md#x).\n- Two, on\n  [the web](https://a.example).\n\n## 1.0.0\n\n- Old.\n")
    assert release.notes(root, published=True) == (
        "### Added\n\n- One thing that goes on to a second line. See "
        "[how](https://github.com/partyonbici/party_onbici_plugin/blob/v2.0.0/docs/a.md#x).\n- Two, on [the web](https://a.example).\n"
    )


def test_the_oldest_version_has_nothing_after_it(root):
    _changes(root, "## 2.0.0\n\n- First.\n")
    assert release.notes(root) == "- First.\n"


@pytest.mark.parametrize(
    "text, words",
    [
        ("", "has to start with 2.0.0"),
        ("## 1.0.0\n\n- Old.\n\n## 2.0.0\n\n- New.\n", "has to start with 2.0.0"),
        ("## 2.0.0\n\n## 1.0.0\n\n- Old.\n", "says nothing about 2.0.0"),
    ],
)
def test_a_version_without_its_notes(root, text, words):
    _changes(root, text)
    with pytest.raises(source.SourceError, match=words):
        release.problems(root)


def test_only_a_pre_release_may_be_marked_as_not_released(root):
    _changes(root, "## 2.0.0 (not released)\n\n- New.\n")
    assert release.notes(root) == "- New.\n"
    with pytest.raises(source.SourceError, match="Put the date there first"):
        release.notes(root, published=True)


def test_it_is_one_of_the_checks():
    assert release.problems in checks.CHECKS
