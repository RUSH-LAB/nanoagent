"""Schedule a pending queue with the student's oracle.expected and check the answer."""

import csv
import json
import re
from pathlib import Path

from contract import ComputeInput, Direction, Policy
from oracle import expected, input_problem


def queue_file(case: str, name: str) -> list[int]:
    path = Path(__file__).resolve().parent.parent / "use-cases/files" / case / name
    with path.open(encoding="utf-8", newline="") as queue:
        return [int(row["cylinder"]) for row in csv.DictReader(queue)]


def lines(cylinders: int, head: int, requests: list[int], policies: list[str], direction: str) -> list[str]:
    """Two lines per policy asked (fcfs, sstf or scan), in order: the head's path and its total movement."""
    made = []
    for policy in policies:
        question = ComputeInput(cylinders, head, requests, Policy(policy), Direction(direction))
        assert input_problem(question) is None
        result = expected(question)
        made += [f"{policy.upper()} path: {', '.join(map(str, result.path))}", f"{policy.upper()} head movement: {result.movement}"]
    return made


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, want: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, line in zip(got, want):
        if mine != line:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {line!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(want)}: {got}"}
    return {"correct": True, "reason": "every schedule is right"}
