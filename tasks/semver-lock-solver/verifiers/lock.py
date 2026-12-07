"""The student's lock solver (verifier/rules.py: parse, satisfies; src/plugin/registry.py: solve), on the case's
registry.json and requirements.txt, and the check of the final reply's <answer> block."""

import json
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def parse(version):
    return tuple(int(part) for part in version.split("."))


def satisfies(version, constraint):
    """Whether ``version`` is allowed by ``^x.y.z``, ``~x.y.z`` or ``=x.y.z``."""
    have, base = parse(version), parse(constraint[1:])
    if constraint[0] == "=":
        return have == base
    if constraint[0] == "^":
        return have >= base and have[0] == base[0]
    if constraint[0] == "~":
        return have >= base and have[:2] == base[:2]
    raise ValueError(f"unknown constraint {constraint!r}")


def solve(requirements, releases):
    """Assign packages alphabetically, newest first: the first full lock found is the highest.
    requirements: [(package, constraint)]; releases: [(package, version, yanked, [(package, constraint)])]."""
    names = sorted({release[0] for release in releases})
    index = {(release[0], release[1]): release for release in releases}

    def allowed(lock):
        needs = [*requirements, *(need for item in lock.items() for need in index[item][3])]
        return all(need[0] not in lock or satisfies(lock[need[0]], need[1]) for need in needs)

    def walk(lock):
        if len(lock) == len(names):
            return lock
        name = names[len(lock)]
        options = [release for release in releases if release[0] == name and not release[2]]
        for release in sorted(options, key=lambda item: parse(item[1]), reverse=True):
            attempt = {**lock, name: release[1]}
            if allowed(attempt):
                found = walk(attempt)
                if found:
                    return found
        return None

    return walk({})


def read_case(case):
    folder = CASES / case
    registry = json.loads((folder / "registry.json").read_text(encoding="utf-8"))
    releases = [(name, release["version"], release["yanked"], list(release["dependencies"].items()))
                for name, listed in registry.items() for release in listed]
    requirements = [tuple(line.split()) for line in (folder / "requirements.txt").read_text(encoding="utf-8").splitlines()
                    if line.strip()]
    return requirements, releases


def expected(case):
    """The answer lines: each package and its version, A to Z."""
    lock = solve(*read_case(case))
    return [f"{name} {version}" for name, version in sorted(lock.items())]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "the lock is right"}
