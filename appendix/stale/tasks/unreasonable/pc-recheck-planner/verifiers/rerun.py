"""A case's answer lines, computed by the student's compute_recheck_plan from the case's DVC pipeline (dvc.yaml), its
lock file (dvc.lock) and the params the prompt says changed, and the check of a run's answer.

A stage depends on another when one of its deps is one of the other's outs. A stage reads the params it lists. A
stage is cached when dvc.lock has an entry for it.
"""

import json
import re
from pathlib import Path

import yaml

from contract import Node, RecheckInput
from planner import compute_recheck_plan

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def params_of(stage):
    """A stage's params as dotted names: `train.lr`, or `lr` under a params file key."""
    found = []
    for entry in stage.get("params", []):
        if isinstance(entry, dict):
            found += [name for names in entry.values() for name in names]
        else:
            found.append(entry)
    return found


def plan_input(case, changed):
    stages = yaml.safe_load((FILES / case / "dvc.yaml").read_text(encoding="utf-8"))["stages"]
    lock_path = FILES / case / "dvc.lock"
    locked = yaml.safe_load(lock_path.read_text(encoding="utf-8")).get("stages", {}) if lock_path.exists() else {}
    makers = {out: name for name, stage in stages.items() for out in stage.get("outs", [])}
    nodes = [Node(name, sorted({makers[dep] for dep in stage.get("deps", []) if dep in makers}), params_of(stage),
                  name in locked) for name, stage in stages.items()]
    return RecheckInput(nodes, changed)


def answer(case, changed):
    """`Rerun: ...` in an order to run them (each after its rerun dependencies; any such order is right), then
    `Reuse: ...` by name; `none` for an empty list."""
    plan = compute_recheck_plan(plan_input(case, changed), None)
    return [f"Rerun: {', '.join(plan.execution_order) or 'none'}", f"Reuse: {', '.join(plan.reused_ids) or 'none'}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def in_order(line, want, given):
    """Whether a Rerun line names the same stages as the expected one, each after its rerun dependencies."""
    names = line.removeprefix("Rerun: ").split(", ")
    if not line.startswith("Rerun: ") or sorted(names) != sorted(want.removeprefix("Rerun: ").split(", ")):
        return False
    needs = {node.id: node.dependencies for node in given.nodes}
    return all(dep not in names[names.index(name):] for name in names if name != "none" for dep in needs[name])


def check_answer(run, expected, given):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s*,\s*", ", ", re.sub(r"\s*:\s*", ": ", line, count=1)) for line in got]
    if got and expected and in_order(got[0], expected[0], given):
        got[0] = expected[0]
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the stages to rerun and reuse are right"}
