"""What every git-bisect-forensics verifier checks: the final reply's last <answer> block holds exactly one line
"<test id>: first bad <id>, last good <id>, skipped <ids, oldest first, comma separated, or none>" per test bad
at the newest commit, in A to Z order of test id, as SKILL.md states, ignoring only whitespace and blank lines.
solve() computes that answer from a case's history file, by the skill's rules."""

import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# Runs the tests of the folder it starts in as `python -I -B -m unittest discover -s tests -t .` does, and prints
# each test's status, or dies without printing when the run is incomplete. Its clock is virtual: sleeping only moves
# it, so a run that would wait past the 10 second limit ends at once, incomplete, instead of waiting.
RUNNER = """
import json, os, time, unittest

clock = 0.0


def sleep(seconds):
    global clock
    clock += seconds
    if clock > 10:
        os._exit(1)


time.sleep = sleep
time.monotonic = lambda: clock


class Statuses(unittest.TestResult):
    found = {}

    def addSuccess(self, test):
        self.found[test.id()] = "good"

    def addFailure(self, test, err):
        self.found[test.id()] = "bad"

    def addError(self, test, err):
        self.found[test.id()] = "bad"

    def addSkip(self, test, reason):
        self.found[test.id()] = "skip"


statuses = Statuses()
unittest.defaultTestLoader.discover("tests", top_level_dir=".").run(statuses)
print()
print("STATUSES " + json.dumps(statuses.found))
"""


def statuses(files):
    """{test id: "good", "bad" or "skip"} of a complete run of the tests on ``files``, {path: content}; None if incomplete."""
    with tempfile.TemporaryDirectory() as folder:
        for path, content in files.items():
            (Path(folder) / path).parent.mkdir(parents=True, exist_ok=True)
            (Path(folder) / path).write_text(content, encoding="utf-8")
        try:
            done = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER], cwd=folder, capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired:
            return None
    found = [line for line in done.stdout.splitlines() if line.startswith("STATUSES ")]
    return json.loads(found[-1].removeprefix("STATUSES ")) if found else None


def solve(history_file):
    """[(test, first bad, last good, skipped)] for every test bad at the newest commit of ``history_file``, A to Z."""
    commits = json.loads(Path(history_file).read_text(encoding="utf-8"))["commits"]
    by_id = {commit["id"]: commit for commit in commits}
    main = [commits[-1]]
    while main[-1]["parents"]:
        main.append(by_id[main[-1]["parents"][0]])
    main.reverse()
    files_at = []
    files = {}
    for commit in main:
        files = {path: content for path, content in {**files, **commit["changes"]}.items() if content is not None}
        files_at.append(files)
    # at once, so the runs that hang for the whole 10 seconds overlap
    with ThreadPoolExecutor(16) as pool:
        runs = list(pool.map(statuses, files_at))

    def status(test, index):
        return "skip" if runs[index] is None else runs[index].get(test, "skip")

    newest = len(main) - 1
    expected = []
    for test in sorted(name for name, state in (runs[newest] or {}).items() if state == "bad"):
        last_good = next(index for index in range(newest, -1, -1) if status(test, index) == "good")
        first_bad = next(index for index in range(last_good + 1, newest + 1) if status(test, index) == "bad")
        skipped = [main[index]["id"] for index in range(last_good + 1, first_bad) if status(test, index) == "skip"]
        expected.append((test, main[first_bad]["id"], main[last_good]["id"], skipped))
    return expected


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()]


def check_culprits(run, expected):
    """Whether the answer has one right line per test of ``expected``, a list of (test, first bad, last good, skipped)."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = [f"{test}: first bad {first_bad}, last good {last_good}, skipped {', '.join(skipped) or 'none'}" for test, first_bad, last_good, skipped in expected]
    for line, want in zip(lines, wanted):
        if re.sub(r"\s", "", line) != re.sub(r"\s", "", want):
            return {"correct": False, "reason": f"the answer says {line!r}, not {want!r}"}
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(wanted)}: {lines}"}
    return {"correct": True, "reason": "every test's culprit is right"}
