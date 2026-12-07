"""A Compose file's start order, or a dependency cycle, computed with the student's analyze_dependencies, and the check.

Each service is a component; "web depends on db" is the edge db -> web (db first). The student's Kahn ordering takes
the alphabetically first ready service each time, the skill's tie rule, so an order is unique. A cycle is not: any
cycle of the file's services, each depending on the next, is right.
"""

import json
import re
from pathlib import Path

import yaml
from contract import Dependency, GraphInput, ResultKind
from graph import analyze_dependencies

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def depends_on(case: str, name: str) -> dict[str, list[str]]:
    """Each service and the services it depends on, from its depends_on list or mapping."""
    services = yaml.safe_load((CASES / case / name).read_text(encoding="utf-8"))["services"]
    return {service: list(spec.get("depends_on") or []) for service, spec in services.items()}


def expected(case: str, name: str) -> list[str]:
    needs = depends_on(case, name)
    graph = GraphInput(list(needs), [Dependency(other, service) for service, others in needs.items() for other in others])
    result = analyze_dependencies(graph, CASES / case)
    if result.kind is ResultKind.ORDER:
        return [f"Start order: {', '.join(result.order)}"]
    return [f"Cycle: {', '.join(reversed(result.cycle))}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case: str, name: str, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    if len(got) != 1:
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not 1: {got}"}
    if expected[0].startswith("Start order: ") or not got[0].startswith("Cycle: "):
        right = got == expected
        return {"correct": right, "reason": "the start order is right" if right else f"the answer says {got[0]!r}, not {expected[0]!r}"}
    needs = depends_on(case, name)
    cycle = got[0].removeprefix("Cycle: ").split(", ")
    inner = cycle[:-1]
    if len(cycle) < 2 or cycle[0] != cycle[-1] or len(set(inner)) != len(inner) or any(service not in needs for service in inner):
        return {"correct": False, "reason": f"the answer says {got[0]!r}, which is not a closed loop of distinct services, such as {expected[0]!r}"}
    for service, other in zip(cycle, cycle[1:]):
        if other not in needs[service]:
            return {"correct": False, "reason": f"the answer says {got[0]!r}, but {service} does not depend on {other}"}
    return {"correct": True, "reason": "the cycle is a real one"}
