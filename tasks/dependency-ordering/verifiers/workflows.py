"""The shared solver and check of dependency-ordering: a workflow file's jobs and their needs as the submission's Jobs,
its cycle check deciding the status, and its order check accepting any order that puts every prerequisite first."""

import json
import re
from itertools import batched
from pathlib import Path

import yaml
from graph import Job, cycle_exists, dependencies, order_ok

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


class WorkflowLoader(yaml.BaseLoader):
    """Reads every key and value as the text the file holds, so that a job can be called on or no, and refuses a key
    written twice in one mapping, such as two jobs with the same id."""

    def construct_mapping(self, node, deep=False):
        keys = [key.value for key, _ in node.value]
        if twice := [key for key in keys if keys.count(key) > 1]:
            raise ValueError(f"{twice[0]!r} is written twice in one mapping of the workflow")
        return super().construct_mapping(node, deep)


def patched(text: str, patch: str, path: str) -> str:
    """The file ``path`` holding ``text`` as a git patch leaves it, which must find every line it keeps or removes in its place."""
    change, = [part for part in re.split(r"(?m)^diff --git ", patch) if f"\n+++ b/{path}\n" in part]
    old, new, at = text.splitlines(), [], 0
    _, *hunks = re.split(r"(?m)^@@ -(\d+)(?:,(\d+))? \+\d+(?:,(\d+))? @@.*\n", change)
    for start, before, after, body in batched(hunks, 4):
        here, sizes, was, now = int(start) - 1, (int(before or 1), int(after or 1)), [], []
        for line in body.splitlines():
            if (len(was), len(now)) == sizes:
                break
            was += [line[1:]] if line[0] in " -" else []
            now += [line[1:]] if line[0] in " +" else []
        if not was or (len(was), len(now)) != sizes or old[here:here + len(was)] != was:
            raise ValueError(f"the patch does not fit {path} at line {start}")
        new += old[at:here] + now
        at = here + len(was)
    return "\n".join(new + old[at:]) + "\n"


def prerequisites(deps: dict[str, set[str]], job: str) -> set[str]:
    """Every job that ``job`` needs, directly or through other jobs."""
    found, left = set(), set(deps[job])
    while left:
        found |= left
        left = set().union(*(deps[name] for name in left)) - found
    return found


def only(deps: dict[str, set[str]], wanted: set[str]) -> dict[str, set[str]]:
    """The ``wanted`` jobs alone, each still after those it needs through a job left out. A loop anywhere stays: the
    workflow can't run."""
    if cycle_exists(deps):
        return deps
    return {job: prerequisites(deps, job) & wanted for job in deps if job in wanted}


def jobs(case: str, workflow: str, patch: str = "", inside_calls: bool = False, before: str = "") -> dict[str, set[str]]:
    """Each job of a case's workflow with the jobs it needs: as the file ``patch`` leaves the workflow, only the jobs
    inside the workflows it calls, or only what must finish before the job ``before``."""
    path = f".github/workflows/{workflow}"
    text = (FILES / case / path).read_text(encoding="utf-8")
    if patch:
        text = patched(text, (FILES / case / patch).read_text(encoding="utf-8"), path)
    data = yaml.load(text, Loader=WorkflowLoader)
    made = []
    for name, job in data["jobs"].items():
        needs = job.get("needs", [])
        made.append(Job(name, [needs] if isinstance(needs, str) else list(dict.fromkeys(needs))))
    deps = dependencies(made)
    if deps is None:
        raise ValueError(f"{workflow} of case {case} names a job it does not have")
    if inside_calls:
        inside = set()
        for call, job in data["jobs"].items():
            if "uses" in job:
                called = jobs(case, job["uses"].removeprefix("./.github/workflows/"))
                # A called job waits for all the call needs, and the call is done when all its jobs are.
                deps |= {f"{call}/{name}": deps[call] | {f"{call}/{need}" for need in needs} for name, needs in called.items()}
                deps[call] = {f"{call}/{name}" for name in called}
                inside |= deps[call]
        deps = only(deps, inside)
    if before:
        deps = only(deps, prerequisites(deps, before))
    return deps


def expected(case: str, workflow: str, **part) -> list[str]:
    """One right answer: the status and, when ordered, the jobs as the cycle check peels them, file order within a layer."""
    deps = jobs(case, workflow, **part)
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
    return ["Status: ordered", f"Order: {', '.join(order)}".rstrip()]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    # A block holds no other <answer>, so one that the text before the block mentions doesn't start it.
    found = re.findall(r"<answer>((?:(?!<answer>).)*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_order(run, case: str, workflow: str, **part) -> dict:
    deps = jobs(case, workflow, **part)
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if cycle_exists(deps):
        ok = lines == ["Status: cycle"]
        return {"correct": ok, "reason": "the needs form a cycle" if ok else f"the answer is {lines}, not ['Status: cycle']"}
    line = re.fullmatch(r"Order:(?: (.*))?", lines[1]) if len(lines) == 2 and lines[0] == "Status: ordered" else None
    if line is None:
        return {"correct": False, "reason": f"the answer is {lines}, not 'Status: ordered' and an 'Order: ...' line"}
    order = [name.strip() for name in line[1].split(",")] if line[1] else []
    if not order_ok(order, deps):
        return {"correct": False, "reason": f"{lines[1]!r} is not every job once, each after the jobs it needs"}
    return {"correct": True, "reason": "every job once, each after the jobs it needs"}
