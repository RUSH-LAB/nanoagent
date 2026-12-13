"""A case's lock-monitor export and the services the message protects, read into the student's DeadlockInput,
solved by doctor.resolve_deadlock and written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import DeadlockInput, DeadlockStatus, ThreadState
from doctor import resolve_deadlock

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
STATUS = {DeadlockStatus.NO_DEADLOCK: "no deadlock", DeadlockStatus.RECOVERY_PLAN: "deadlock",
          DeadlockStatus.UNRECOVERABLE: "stuck"}


def read_snapshot(case, protected):
    """Every session of lock_monitor.csv as a thread; a session of a protected application may not be killed, and
    the rows it modified are what killing it loses."""
    with open(CASES / case / "lock_monitor.csv", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    threads = [ThreadState(row["pid"], row["holding"].split(), row["waiting_for"] or None,
                           row["application"] not in protected, int(row["rows_modified"])) for row in rows]
    locks = []
    for thread in threads:
        for lock in [*thread.held_locks, *([thread.waiting_for] if thread.waiting_for else [])]:
            if lock not in locks:
                locks.append(lock)
    return DeadlockInput(locks, threads)


def expected(case, protected):
    result = resolve_deadlock(read_snapshot(case, protected), Path("."))
    plan = result.plan if result.status is DeadlockStatus.RECOVERY_PLAN else None
    return [
        f"Status: {STATUS[result.status]}",
        f"Kill: {', '.join(plan.victims) if plan else 'none'}",
        f"Rows lost: {result.total_rollback_cost if plan else 0}",
        f"Locks freed: {', '.join(plan.released_locks) if plan else 'none'}",
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every line matches"}
