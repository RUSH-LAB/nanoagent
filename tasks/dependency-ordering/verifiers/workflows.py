"""The shared solver and check of dependency-ordering: a workflow file's jobs and their needs as the submission's Jobs,
its cycle check deciding the status, and its order check accepting any order that puts every prerequisite first."""

import json
import re
from pathlib import Path

import yaml
from graph import Job, cycle_exists, dependencies, order_ok

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def jobs(case: str, workflow: str) -> dict[str, set[str]]:
    data = yaml.safe_load((FILES / case / ".github/workflows" / workflow).read_text(encoding="utf-8"))
    made = []
    for name, job in data["jobs"].items():
        needs = job.get("needs", [])
        made.append(Job(name, [needs] if isinstance(needs, str) else list(needs)))
    deps = dependencies(made)
    if deps is None:
        raise ValueError(f"{workflow} of case {case} names a job it does not have")
    return deps


def expected(case: str, workflow: str) -> list[str]:
    """One right answer: the status and, when ordered, the jobs as the cycle check peels them, file order within a layer."""
    deps = jobs(case, workflow)
    if cycle_exists(deps):
        return ["Status: cycle"]
    order, pending = [], {name: set(needs) for name, needs in deps.items()}
    while pending:
        ready = [name for name, needs in pending.items() if not needs]
        order += ready
        for name in ready:
            del pending[name]
        for needs in pending.values():
            needs.difference_update(ready)
    return ["Status: ordered", f"Order: {', '.join(order)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_order(run, case: str, workflow: str) -> dict:
    deps = jobs(case, workflow)
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if cycle_exists(deps):
        ok = lines == ["Status: cycle"]
        return {"correct": ok, "reason": "the needs form a cycle" if ok else f"the answer is {lines}, not ['Status: cycle']"}
    if len(lines) != 2 or lines[0] != "Status: ordered" or not lines[1].startswith("Order: "):
        return {"correct": False, "reason": f"the answer is {lines}, not 'Status: ordered' and an 'Order: ...' line"}
    order = [name.strip() for name in lines[1].removeprefix("Order: ").split(",")]
    if not order_ok(order, deps):
        return {"correct": False, "reason": f"{lines[1]!r} is not every job once, each after the jobs it needs"}
    return {"correct": True, "reason": "every job once, each after the jobs it needs"}
