from __future__ import annotations

from pathlib import Path

import pytest

from contract import BumpInput, Change, Level, ParseCommitInput
from plugin import bump_version, parse_commit

COMMITS = [
    "feat(api): add export endpoint",
    "fix: handle empty input",
    "docs: update README",
    "perf(db): cache lookups",
    "Update stuff",
    "feat!: drop python 3.8",
    "refactor: split config module\n\nBREAKING CHANGE: settings moved to config.toml",
    "feat:missing space",
]


@pytest.mark.parametrize(
    ("message", "parsed"),
    [
        ("feat(api): add export endpoint", ("feat", "api", False, "add export endpoint", Change.FEATURE)),
        ("perf(db): cache lookups", ("perf", "db", False, "cache lookups", Change.FIX)),
        ("docs: update README", ("docs", None, False, "update README", Change.OTHER)),
        ("feat(ui)!: new layout", ("feat", "ui", True, "new layout", Change.BREAKING)),
        ("fix: x\n\nBREAKING-CHANGE: y", ("fix", None, True, "x", Change.BREAKING)),
        # A footer must start its line: this one is mid-sentence.
        ("fix: x\n\nsee BREAKING CHANGE: y", ("fix", None, False, "x", Change.FIX)),
        ("chore(deps-2): bump: lib", ("chore", "deps-2", False, "bump: lib", Change.OTHER)),
    ],
)
def test_parses_conventional_headers(tmp_path: Path, message: str, parsed: tuple) -> None:
    output = parse_commit(ParseCommitInput(message=message), tmp_path)
    assert output.conventional is True
    assert (output.commit_type, output.scope, output.breaking, output.description, output.change) == parsed


@pytest.mark.parametrize(
    "message",
    ["Update stuff", "feat:missing space", "Feat: capital type", "feat(): empty scope", "feat(UI): upper scope",
     "feat!(ui): bang before scope", "feat:  two spaces", "feat: ", "", "fix(a(b)): nested"],
)
def test_refuses_headers_that_are_not_conventional(tmp_path: Path, message: str) -> None:
    output = parse_commit(ParseCommitInput(message=message), tmp_path)
    assert (output.conventional, output.change) == (False, Change.NOT_CONVENTIONAL)


@pytest.mark.parametrize(
    ("version", "level", "after"),
    [("1.4.2", Level.MAJOR, "2.0.0"), ("1.4.2", Level.MINOR, "1.5.0"), ("1.4.2", Level.PATCH, "1.4.3"),
     ("1.4.2", Level.NONE, "1.4.2"), ("0.9.9", Level.PATCH, "0.9.10")],
)
def test_bumps_versions(tmp_path: Path, version: str, level: Level, after: str) -> None:
    assert bump_version(BumpInput(current_version=version, level=level), tmp_path).next_version == after


@pytest.mark.parametrize("version", ["v1.2.3", "1.2", "01.2.3", "1.2.3-rc.1", "1.2.3+build", "1..3", " 1.2.3"])
def test_refuses_versions_that_are_not_plain_semver(tmp_path: Path, version: str) -> None:
    with pytest.raises(ValueError, match="MAJOR.MINOR.PATCH"):
        bump_version(BumpInput(current_version=version, level=Level.PATCH), tmp_path)
