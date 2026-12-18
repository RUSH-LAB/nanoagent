"""The solver shared by the five cases: reads a case's hidden CI data (use-cases/files/NNN/.ci/ci.bin), parses each
job's log for its commit's changed files, installed versions and test results, applies the skill's rules, and checks
an answer's lines against the result."""

import json
import re
import zlib
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z ")
TEST = re.compile(r"^(tests/\S+::\S+) (PASSED|FAILED|SKIPPED)\b")


def parse(text):
    """A job log's changed files, {package: version} installed, and {test: PASSED, FAILED or SKIPPED}."""
    lines = [STAMP.sub("", line) for line in text.splitlines()]
    start = lines.index("Changed files in this commit:") + 1
    files = []
    for line in lines[start:]:
        if not line.startswith("  "):
            break
        files.append(line.strip())
    installed = [line for line in lines if line.startswith("Successfully installed ")]
    assert len(installed) == 1, "a log has one Successfully installed line"
    versions = dict(item.rsplit("-", 1) for item in installed[0].split()[2:])
    results = {}
    for line in lines:
        if match := TEST.match(line):
            assert match.group(1) not in results, f"{match.group(1)} reported twice"
            results[match.group(1)] = match.group(2)
    return files, versions, results


def load(case):
    runs = json.loads(zlib.decompress((FILES / case / ".ci/ci.bin").read_bytes()))["runs"]
    runs = sorted(runs, key=lambda run: run["number"])
    for run in runs:
        run["jobs"] = {job: parse(text) for job, text in run["logs"].items()}
    return runs


def result(run, test):
    """failed, passed or None (ignored) for one test on one run."""
    reported = [results[test] for _, _, results in run["jobs"].values() if results.get(test) in ("PASSED", "FAILED")]
    if "FAILED" in reported:
        return "failed"
    return "passed" if reported else None


def under_code(path):
    return path.startswith(("src/", "tests/"))


def classify(case):
    """{test: ("flaky",) or ("broken", since run, where, cause) or ("other", why)} for every test that ever failed,
    with the evidence for each, as (classification, evidence lines)."""
    runs = load(case)
    tests = sorted({test for run in runs for _, _, results in run["jobs"].values() for test, word in results.items()
                    if word == "FAILED"})
    out = {}
    for test in tests:
        seen = [(index, result(run, test)) for index, run in enumerate(runs)]
        seen = [(index, outcome) for index, outcome in seen if outcome is not None]
        by_commit = {}
        for index, outcome in seen:
            by_commit.setdefault(runs[index]["commit"], set()).add(outcome)
        evidence = ["results: " + " ".join(f"{runs[i]['number']}:{o[0].upper()}" for i, o in seen)]
        if any(outcomes == {"failed", "passed"} for outcomes in by_commit.values()):
            commits = sorted(c for c, outcomes in by_commit.items() if outcomes == {"failed", "passed"})
            out[test] = (("flaky",), evidence + [f"rule 1: failed and passed on commit {', '.join(commits)}"])
            continue
        failures = [position for position, (_, outcome) in enumerate(seen) if outcome == "failed"]
        first = failures[0]
        streak = seen[first:]
        if not (all(outcome == "failed" for _, outcome in streak) and seen[-1][0] == len(runs) - 1
                and len(streak) >= 3 and first > 0 and seen[first - 1][1] == "passed"):
            out[test] = (("other",), evidence + ["no rule covers it"])
            continue
        since = streak[0][0]
        jobs = {job for index, _ in streak for job, (_, _, results) in runs[index]["jobs"].items()
                if results.get(test) in ("PASSED", "FAILED")}
        failed_in = {job for index, _ in streak for job, (_, _, results) in runs[index]["jobs"].items()
                     if results.get(test) == "FAILED"}
        all_jobs = all(results.get(test) == "FAILED" for index, _ in streak
                       for _, _, results in runs[index]["jobs"].values() if results.get(test) in ("PASSED", "FAILED"))
        if all_jobs:
            where = "all"
        else:
            assert len(failed_in) == 1, f"{test} failed in several jobs but not all: {failed_in} of {jobs}"
            where = next(iter(failed_in))
        now, before = runs[since], runs[since - 1]
        changes = {}
        for job, (_, versions, _) in now["jobs"].items():
            previous = before["jobs"][job][1]
            for name, version in versions.items():
                if previous.get(name) != version:
                    changes[name] = (previous.get(name), version)
        files = now["jobs"]["linux"][0]
        touched = [path for path in files if under_code(path)]
        if changes and not touched:
            assert len(changes) == 1, f"{test}: several packages changed at run {now['number']}: {changes}"
            name, (old, new) = next(iter(changes.items()))
            assert old is not None, f"{test}: {name} is new at run {now['number']}"
            cause = f"{name} {old} -> {new}"
        else:
            cause = f"commit {now['commit']}"
        evidence += [f"rule 2: failed on every run from {now['number']} ({len(streak)} runs), passed on {before['number']}",
                     f"rule 3: ran in {sorted(jobs)}, failed in {sorted(failed_in)}",
                     f"rule 4: packages changed {changes or 'none'}; files {files}; under src/ or tests/: {touched or 'none'}"]
        out[test] = (("broken", now["number"], where, cause), evidence)
    return out


def expected_lines(case):
    found = classify(case)
    others = [test for test, (kind, _) in found.items() if kind[0] == "other"]
    assert not others, f"case {case}: tests no rule covers: {others}"
    broken = [f"broken | {test} | since run {kind[1]} | on {kind[2]} | cause: {kind[3]}"
              for test, (kind, _) in sorted(found.items()) if kind[0] == "broken"]
    flaky = [f"flaky | {test}" for test, (kind, _) in sorted(found.items()) if kind[0] == "flaky"]
    return broken + flaky or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def package(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def canonical(line):
    """A line in one spelling: the fixed words lowercased and spaces around them dropped; None if it is not one of
    the forms the skill states."""
    fields = [field.strip() for field in line.split("|")]
    if len(fields) == 1 and fields[0].lower() == "none":
        return "none"
    if len(fields) == 2 and fields[0].lower() == "flaky":
        return f"flaky|{fields[1]}"
    if len(fields) != 5 or fields[0].lower() != "broken":
        return None
    since = re.fullmatch(r"(?i)since\s*run\s*(\d+)", fields[2])
    where = re.fullmatch(r"(?i)on\s*(all|linux|windows)", fields[3])
    cause = re.fullmatch(r"(?i)cause\s*:\s*(.+)", fields[4])
    if not (since and where and cause):
        return None
    cause = cause.group(1).strip()
    if commit := re.fullmatch(r"(?i)commit\s+([0-9a-f]+)", cause):
        cause = f"commit {commit.group(1).lower()}"
    elif change := re.fullmatch(r"(\S+)\s+(\S+)\s*->\s*(\S+)", cause):
        cause = f"{package(change.group(1))} {change.group(2)}->{change.group(3)}"
    else:
        return None
    return f"broken|{fields[1]}|{int(since.group(1))}|{where.group(1).lower()}|{cause}"


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for line in lines:
        if canonical(line) is None:
            return {"correct": False, "reason": f"the line {line!r} is not in the form the skill states"}
    want = [canonical(line) for line in expected]
    got = [canonical(line) for line in lines]
    missing = [line for line, key in zip(expected, want) if key not in got]
    for line, key in zip(lines, got):
        if key not in want:
            instead = f"; missing {missing[0]!r}" if missing else ""
            return {"correct": False, "reason": f"wrong or extra line {line!r}{instead}"}
    if missing:
        return {"correct": False, "reason": f"missing line {missing[0]!r}"}
    if got != want:
        return {"correct": False, "reason": f"the lines are right but not in the order the skill states (or repeated): expected {expected!r}"}
    return {"correct": True, "reason": f"all {len(want)} lines right"}
