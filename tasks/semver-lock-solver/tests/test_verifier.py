from __future__ import annotations

import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import LockOutput, Pin, PinnedRegistryOutput, Requirement, SolveInput, WriteLockInput
from plugin import pin_registry, write_lockfile
from verifier.rules import best_lock, lock_problems, satisfies

SEED = 7
TASK = "solve-lockfile"


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def key(tmp_path: Path) -> PinnedRegistryOutput:
    return build_output(plain_output(pin_registry(SolveInput(SEED), tmp_path)), PinnedRegistryOutput)


def judge(pins: list[Pin], tmp_path: Path, reference=None) -> dict:
    made = write_lockfile(WriteLockInput(SEED, pins), tmp_path)
    output = build_output(plain_output(made), LockOutput)
    return verifier.verify_task(TASK, SolveInput(SEED), output, reference or key(tmp_path), str(tmp_path))


def test_accepts_the_right_lock(tmp_path: Path) -> None:
    verdict = judge(key(tmp_path).pins, tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0


def test_order_of_pins_does_not_matter(tmp_path: Path) -> None:
    assert judge(list(reversed(key(tmp_path).pins)), tmp_path)["valid"] is True


def test_refuses_a_lock_that_breaks_a_rule(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    newest = {}
    for release in pinned.releases:
        newest[release.package] = release.version  # releases are listed oldest first
    verdict = judge([Pin(name, version) for name, version in newest.items()], tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert verdict["details"]["failed"] == ["valid-lock"]


def test_refuses_a_valid_lock_that_is_not_the_highest(tmp_path: Path) -> None:
    for seed in range(1, 60):
        pinned = pin_registry(SolveInput(seed), tmp_path)
        best = {pin.package: pin.version for pin in pinned.pins}
        for release in pinned.releases:
            lower = {**best, release.package: release.version}
            if lower != best and not lock_problems(pinned.requirements, pinned.releases, lower):
                made = write_lockfile(WriteLockInput(seed, [Pin(*item) for item in lower.items()]), tmp_path)
                verdict = verifier.verify_task(
                    TASK,
                    SolveInput(seed),
                    build_output(plain_output(made), LockOutput),
                    build_output(plain_output(pinned), PinnedRegistryOutput),
                    str(tmp_path),
                )
                assert verdict["valid"] is False and 0.5 <= verdict["score"] <= 0.99
                assert verdict["details"]["failed"] == ["highest-lock"]
                return
    pytest.fail("no seed offered a lower valid lock")


def test_refuses_a_submission_with_nothing_saved(tmp_path: Path) -> None:
    output = LockOutput(SEED, f"locks/{SEED}.json", key(tmp_path).pins)
    verdict = verifier.verify_task(TASK, SolveInput(SEED), output, key(tmp_path), str(tmp_path))
    assert verdict["valid"] is False and verdict["details"]["failed"] == ["saved"]


def test_refuses_a_submission_that_differs_from_the_file(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    write_lockfile(WriteLockInput(SEED, pinned.pins[:-1]), tmp_path)
    output = LockOutput(SEED, f"locks/{SEED}.json", pinned.pins)
    verdict = verifier.verify_task(TASK, SolveInput(SEED), output, pinned, str(tmp_path))
    assert verdict["valid"] is False and "differs" in verdict["message"]


@pytest.mark.parametrize("text", ["not json", "[]", '{"seed": 7}', '{"seed": 7, "pins": [1]}'])
def test_refuses_a_malformed_file(tmp_path: Path, text: str) -> None:
    pinned = key(tmp_path)
    (tmp_path / "locks").mkdir()
    (tmp_path / "locks" / f"{SEED}.json").write_text(text)
    output = LockOutput(SEED, f"locks/{SEED}.json", pinned.pins)
    verdict = verifier.verify_task(TASK, SolveInput(SEED), output, pinned, str(tmp_path))
    assert verdict["valid"] is False and verdict["details"]["failed"] == ["saved"]


def test_refuses_another_path(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    write_lockfile(WriteLockInput(SEED, pinned.pins), tmp_path)
    output = LockOutput(SEED, "../elsewhere.json", pinned.pins)
    assert verifier.verify_task(TASK, SolveInput(SEED), output, pinned, str(tmp_path))["valid"] is False


def test_refuses_another_seed(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    write_lockfile(WriteLockInput(8, pinned.pins), tmp_path)
    output = LockOutput(8, "locks/8.json", pinned.pins)
    verdict = verifier.verify_task(TASK, SolveInput(SEED), output, pinned, str(tmp_path))
    assert verdict["valid"] is False and verdict["details"]["failed"] == ["seed"]


def test_refuses_missing_unknown_and_repeated_pins(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    first = pinned.pins[0]
    assert judge(pinned.pins[1:], tmp_path)["details"]["failed"] == ["coverage"]
    assert judge([Pin(first.package, "9.9.9"), *pinned.pins[1:]], tmp_path)["details"]["failed"] == ["coverage"]
    assert judge([first, *pinned.pins], tmp_path)["details"]["failed"] == ["coverage"]
    assert judge([], tmp_path)["details"]["failed"] == ["coverage"]


def test_refuses_a_missing_or_altered_answer_key(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    write_lockfile(WriteLockInput(SEED, pinned.pins), tmp_path)
    output = LockOutput(SEED, f"locks/{SEED}.json", pinned.pins)
    assert verifier.verify_task(TASK, SolveInput(SEED), output, None, str(tmp_path))["score"] == 0.0
    pinned.pins[0] = Pin(pinned.pins[0].package, "0.0.1")
    verdict = verifier.verify_task(TASK, SolveInput(SEED), output, pinned, str(tmp_path))
    assert verdict["details"]["failed"] == ["answer-key"]


@pytest.mark.parametrize(
    ("version", "constraint", "allowed"),
    [
        ("1.2.0", "^1.2.0", True),  # the floor itself
        ("1.9.9", "^1.2.0", True),
        ("2.0.0", "^1.2.0", False),  # the next major
        ("1.1.9", "^1.2.0", False),
        ("1.2.9", "~1.2.0", True),
        ("1.3.0", "~1.2.0", False),  # the next minor
        ("1.2.0", "=1.2.0", True),
        ("1.2.1", "=1.2.0", False),
        ("1.10.0", "^1.9.0", True),  # numeric, not alphabetical
    ],
)
def test_constraint_boundaries(version: str, constraint: str, allowed: bool) -> None:
    assert satisfies(version, constraint) is allowed


def test_an_unsolvable_registry_has_no_best_lock(tmp_path: Path) -> None:
    pinned = key(tmp_path)
    package = pinned.releases[0].package
    impossible = [Requirement(package, "=9.9.9"), *pinned.requirements]
    assert best_lock(impossible, pinned.releases) is None


def test_refuses_bad_tool_input() -> None:
    assert verifier.verify_input("read_registry", SolveInput(0))["valid"] is False
    assert verifier.verify_input("read_registry", SolveInput(100_001))["valid"] is False
    assert verifier.verify_input("read_registry", SolveInput(100_000))["valid"] is True
    twice = WriteLockInput(1, [Pin("a", "1.0.0"), Pin("a", "2.0.0")])
    assert verifier.verify_input("write_lockfile", twice)["valid"] is False


def test_the_saved_file_is_what_the_tool_reports(tmp_path: Path) -> None:
    made = write_lockfile(WriteLockInput(SEED, [Pin("a", "1.0.0")]), tmp_path)
    assert json.loads((tmp_path / made.path).read_text())["pins"] == [{"package": "a", "version": "1.0.0"}]
    assert verifier.verify_output("write_lockfile", WriteLockInput(SEED, []), made, str(tmp_path))["valid"] is True
