from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output
from test_tools import COMMITS

import verifier
from contract import TASKS, TOOLS, BumpInput, Level, ParseCommitInput, Task, Tool
from plugin import bump_version, parse_commit


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_task(task: str, arguments: dict, output: dict, workspace: Path) -> dict:
    given, made = TASKS[Task(task)]
    return verifier.verify_task(task, build_output(arguments, given), build_output(output, made), None, str(workspace))


RELEASE = {
    "level": "major",
    "next_version": "2.0.0",
    "breaking": ["drop python 3.8", "split config module"],
    "features": ["add export endpoint"],
    "fixes": ["handle empty input", "cache lookups"],
}


def test_approves_the_tools_own_outputs(tmp_path: Path) -> None:
    for message in [*COMMITS, "feat(): x", "fix: x\n\nBREAKING-CHANGE: y", "a(b)!: c"]:
        made = plain_output(parse_commit(ParseCommitInput(message=message), tmp_path))
        assert verify_task("parse-commit", {"message": message}, made, tmp_path)["valid"] is True, message
    for level in Level:
        request = {"current_version": "0.9.9", "level": level.value}
        made = plain_output(bump_version(build_output(request, BumpInput), tmp_path))
        assert verify_task("bump-version", request, made, tmp_path)["valid"] is True


def test_refuses_a_wrong_parse(tmp_path: Path) -> None:
    message = "refactor: split config module\n\nBREAKING CHANGE: settings moved"
    made = plain_output(parse_commit(ParseCommitInput(message=message), tmp_path))
    missed_footer = {**made, "breaking": False, "change": "other"}
    assert verify_task("parse-commit", {"message": message}, missed_footer, tmp_path)["valid"] is False
    loose = {"message": "feat:missing space"}
    accepted = {"conventional": True, "commit_type": "feat", "scope": None, "breaking": False,
                "description": "missing space", "change": "feature"}
    assert verify_task("parse-commit", loose, accepted, tmp_path)["valid"] is False


def test_refuses_a_wrong_bump(tmp_path: Path) -> None:
    request = {"current_version": "1.4.2", "level": "minor"}
    kept_patch = {**request, "next_version": "1.5.2"}
    assert verify_task("bump-version", request, kept_patch, tmp_path)["valid"] is False
    assert verify_task("bump-version", request, {**request, "next_version": "1.5.0"}, tmp_path)["valid"] is True


@pytest.mark.parametrize(
    ("version", "commits", "level", "after"),
    [
        ("1.4.2", COMMITS, "major", "2.0.0"),
        ("0.9.3", COMMITS, "minor", "0.10.0"),  # while major is 0, breaking needs only minor
        ("1.4.2", COMMITS[:2], "minor", "1.5.0"),
        ("1.4.2", ["fix: a", "docs: b"], "patch", "1.4.3"),
        ("1.4.2", ["docs: b", "Update stuff"], "none", "1.4.2"),
        ("1.4.2", [], "none", "1.4.2"),
    ],
)
def test_approves_the_right_release(tmp_path: Path, version: str, commits: list, level: str, after: str) -> None:
    arguments = {"current_version": version, "commits": commits}
    if commits is COMMITS:
        output = {**RELEASE, "level": level, "next_version": after}
    else:
        output = {"level": level, "next_version": after, "breaking": [],
                  "features": [c.split(": ", 1)[1] for c in commits if c.startswith("feat")],
                  "fixes": [c.split(": ", 1)[1] for c in commits if c.startswith("fix")]}
    assert verify_task("next-release", arguments, output, tmp_path)["valid"] is True


@pytest.mark.parametrize(
    ("version", "changes", "message"),
    [
        ("1.4.2", {"level": "minor", "next_version": "1.5.0"}, "major release"),
        ("1.4.2", {"next_version": "2.0.1"}, "next version is 2.0.0"),
        ("0.9.3", {"level": "major", "next_version": "1.0.0"}, "minor release"),
        ("1.4.2", {"features": ["add export endpoint", "missing space"]}, "features"),
        ("1.4.2", {"features": ["add export endpoint", "drop python 3.8"]}, "features"),
        ("1.4.2", {"breaking": ["drop python 3.8"]}, "breaking"),
        ("1.4.2", {"fixes": ["cache lookups", "handle empty input"]}, "fixes"),
    ],
)
def test_refuses_a_wrong_release(tmp_path: Path, version: str, changes: dict, message: str) -> None:
    base = {**RELEASE, "level": "minor", "next_version": "0.10.0"} if version.startswith("0.") else RELEASE
    verdict = verify_task("next-release", {"current_version": version, "commits": COMMITS}, {**base, **changes}, tmp_path)
    assert verdict["valid"] is False and message in verdict["message"]


def test_refuses_a_release_from_a_malformed_version(tmp_path: Path) -> None:
    arguments = {"current_version": "v1.4.2", "commits": COMMITS}
    assert verify_task("next-release", arguments, RELEASE, tmp_path)["valid"] is False


def test_checks_what_the_types_cannot_say() -> None:
    assert verify_input("bump_version", {"current_version": "10.0.0", "level": "patch"})["valid"] is True
    for bad in ("v1.2.3", "1.2", "01.2.3", "1.2.3-rc.1", "1.2.x"):
        assert verify_input("bump_version", {"current_version": bad, "level": "patch"})["valid"] is False
    assert verify_input("parse_commit", {"message": "anything at all"})["valid"] is True
