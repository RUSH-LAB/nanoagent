"""The five cases' shared solver and check (copied into tasks/sz-dependency-timeline/verifiers/timeline.py): schedules the
steps a person describes with the student's verifier/operation.py (expected, after input_problem rejects a cycle), and
checks the final reply's answer: one line per step asked about, in the order asked, ending in "start S, finish F", then
"Total: T"."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from operation import expected, input_problem


def schedule(steps):
    """``steps`` is a list of (name, duration, names of the steps it waits for). Returns {name: (start, finish)}, total."""
    ids = {name: f"s{i:02d}" for i, (name, _, _) in enumerate(steps)}
    value = SimpleNamespace(destination="schedule.json", jobs=[
        SimpleNamespace(job_id=ids[name], duration=duration, needs=[ids[n] for n in needs])
        for name, duration, needs in steps])
    problem = input_problem(value)
    if problem:
        raise ValueError(problem)
    rows, total = expected(value)
    times = {row["job_id"]: (row["start"], row["finish"]) for row in rows}
    return {name: times[ids[name]] for name in ids}, total


def solve(steps, asked):
    times, total = schedule(steps)
    return [f"{name}: start {times[name][0]}, finish {times[name][1]}" for name in asked] + [f"Total: {total}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def numbers(line):
    """The times a line gives: (start, finish) for a step's line, (total,) for the total, None for anything else."""
    step = re.search(r"start (\d+), finish (\d+)\.?$", line, re.I)
    if step:
        return int(step[1]), int(step[2])
    total = re.fullmatch(r"total: (\d+)\.?", line, re.I)
    return (int(total[1]),) if total else None


def check(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if [numbers(line) for line in lines] != [numbers(line) for line in expected_lines]:
        return {"correct": False, "reason": f"the schedule is {expected_lines!r}, not {lines!r}"}
    return {"correct": True, "reason": "every asked step's start and finish and the total are right"}
