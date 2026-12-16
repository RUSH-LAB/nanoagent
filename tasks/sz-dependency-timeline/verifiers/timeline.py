"""The shared solver and check: schedules the
steps a person describes with the student's verifier/operation.py (expected, after input_problem rejects a cycle), and
checks the final reply's answer: one line per step asked about, in the order asked, ending in "start S, finish F", then
"Total: T"."""

import csv
import json
import re
from pathlib import Path
from types import SimpleNamespace

from operation import expected, input_problem


FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def schedule(steps, holds=None):
    """``steps`` is a list of (name, duration, names of the steps it waits for). Returns {name: (start, finish)}, total."""
    holds = holds or {}
    ids = {name: f"s{i:02d}" for i, (name, _, _) in enumerate(steps)}
    if len(ids) != len(steps):
        raise ValueError("task names must be unique across the plan")
    value = SimpleNamespace(destination="schedule.json", jobs=[
        SimpleNamespace(job_id=ids[name], duration=duration, needs=[ids[n] for n in needs],
                        not_before=holds.get(name, 0))
        for name, duration, needs in steps])
    problem = input_problem(value)
    if problem:
        raise ValueError(problem)
    rows, total = expected(value)
    times = {row["job_id"]: (row["start"], row["finish"]) for row in rows}
    return {name: times[ids[name]] for name in ids}, total


def solve(steps, asked, holds=None):
    times, total = schedule(steps, holds)
    return [f"{name}: start {times[name][0]}, finish {times[name][1]}" for name in asked] + [f"Total: {total}"]


def solve_exports(case, filenames, asked, updated_durations=None):
    updated_durations = updated_durations or {}
    steps = []
    holds = {}
    for filename in filenames:
        with (FILES / case / filename).open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                name = row["Task"]
                duration = updated_durations[name] if name in updated_durations else int(row["Duration"])
                predecessors = [parent.strip() for parent in row["Predecessors"].split(";") if parent.strip()]
                steps.append((name, duration, predecessors))
                holds[name] = int(row["Not Before"] or 0)
    if updated_durations.keys() - holds.keys():
        raise ValueError("an updated duration names a task missing from the plan")
    return solve(steps, asked, holds)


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


def check(run, expected_lines, *, named_steps=False):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if named_steps:
        got = [" ".join(line.split()).casefold() for line in lines]
        want = [line.casefold() for line in expected_lines]
    else:
        got = [numbers(line) for line in lines]
        want = [numbers(line) for line in expected_lines]
    if got != want:
        return {"correct": False, "reason": f"the schedule is {expected_lines!r}, not {lines!r}"}
    return {"correct": True, "reason": "every asked step's start and finish and the total are right"}
