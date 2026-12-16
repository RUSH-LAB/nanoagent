"""A case's task list as {task: [the tasks it comes after]}, its answer (the student's checks.has_valid_order decides
whether any order exists), and the check of a run's order with the student's checks.order_problem.

Any order that puts every task after all of its prerequisites is right; EXPECTED holds one of them.
"""

import csv
import json
import re
from pathlib import Path

from checks import has_valid_order, order_problem

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def from_csv(case, name):
    """A project tool's CSV export: columns Task and Depends on (task names joined by "; ")."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return {
            row["Task"].strip(): [need.strip() for need in row["Depends on"].split(";") if need.strip()]
            for row in csv.DictReader(file)
        }


def from_checklist(case, name):
    """A Markdown checklist: one `- [ ] Task` line per task, ending in `(after: A, B)` when it has prerequisites."""
    tasks = {}
    for line in (FILES / case / name).read_text(encoding="utf-8").splitlines():
        found = re.fullmatch(r"- \[ \] (.+?)(?: \(after: (.+)\))?", line.strip())
        if found:
            tasks[found.group(1)] = [need.strip() for need in (found.group(2) or "").split(",") if need.strip()]
    return tasks


def answer(tasks):
    """The skill's answer lines: `Order: impossible`, or `Order: possible` and one valid order, numbered."""
    if not has_valid_order(tasks):
        return ["Order: impossible"]
    placed, order = set(), []
    while len(order) < len(tasks):
        task = next(t for t, needs in tasks.items() if t not in placed and set(needs) <= placed)
        placed.add(task)
        order.append(task)
    return ["Order: possible"] + [f"{n}. {task}" for n, task in enumerate(order, 1)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, tasks, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    head = re.sub(r"\s+", " ", lines[0])
    if head != expected[0]:
        return {"correct": False, "reason": f"got {head!r}, expected {expected[0]!r}"}
    if expected[0] == "Order: impossible":
        if len(lines) > 1:
            return {"correct": False, "reason": "an impossible order lists no tasks"}
        return {"correct": True, "reason": "no order is possible, as the answer says"}
    order = []
    for n, line in enumerate(lines[1:], 1):
        found = re.fullmatch(r"(\d+)\.\s*(.+)", line)
        if not found or int(found.group(1)) != n:
            return {"correct": False, "reason": f"line {n + 1} is not '{n}. <task>': {line!r}"}
        named = re.sub(r"\s+", " ", found.group(2))
        order.append({task.lower(): task for task in tasks}.get(named.lower(), named))
    problem = order_problem(order, list(tasks))
    if problem:
        return {"correct": False, "reason": f"{problem['message']}: unknown {problem['unknown']}, repeated {problem['repeated']}, missing {problem['missing']}"}
    position = {task: n for n, task in enumerate(order)}
    broken = [f"{need!r} before {task!r}" for task, needs in tasks.items() for need in needs if position[need] > position[task]]
    if broken:
        return {"correct": False, "reason": f"out of order: {broken[0]}"}
    return {"correct": True, "reason": f"all {len(order)} tasks come after their prerequisites"}
