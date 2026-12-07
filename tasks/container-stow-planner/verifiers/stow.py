"""What every container-stow-planner verifier shares: the case's loading list and draft plan read into the student's
types, every single swap of the draft checked with the student's rules (rules.broken_rules), and the reply's swap
lines compared with the ones that leave no rule broken."""

import csv
import itertools
import json
import re
from pathlib import Path
from types import SimpleNamespace

from contract import Container, Kind, Placement, Slot
from rules import broken_rules

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def read_csv(case, name):
    with (FILES / case / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def kind(row):
    if row["IMDG Class"].strip():
        return Kind.HAZMAT
    return Kind.REEFER if row["ISO Type"].strip()[2] == "R" else Kind.DRY


def ship(case, rotation, plugs, stack_limit, balance_limit):
    """The case as the student's rules read it: the loading list's containers (discharge port = place in the
    rotation, 1 first), the vessel's plug slots and limits as the prompt states them, and the draft plan."""
    containers = [Container(row["Container No."].strip(), int(row["Gross Weight (t)"]), kind(row),
                            rotation.index(row["POD"].strip()) + 1) for row in read_csv(case, "loading_list.csv")]
    draft = [Placement(row["Container No."].strip(), int(row["Stack"]), int(row["Tier"]))
             for row in read_csv(case, "draft_plan.csv")]
    vessel = SimpleNamespace(containers=containers, plugs=[Slot(*slot) for slot in plugs], stack_limit=stack_limit,
                             balance_limit=balance_limit)
    return vessel, draft


def answer(case, rotation, plugs, stack_limit, balance_limit):
    """One line per single swap of the draft that breaks no rule, "Swap: <first> and <second>", in container order."""
    vessel, draft = ship(case, rotation, plugs, stack_limit, balance_limit)
    lines = []
    for one, other in itertools.combinations(range(len(draft)), 2):
        names = [spot.container for spot in draft]
        names[one], names[other] = names[other], names[one]
        plan = [Placement(name, spot.stack, spot.tier) for name, spot in zip(names, draft)]
        if not broken_rules(vessel, plan):
            first, second = sorted((names[one], names[other]))
            lines.append(f"Swap: {first} and {second}")
    return sorted(lines) or ["Swap: none"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    extra = [line for line in got if line not in expected]
    if extra:
        return {"correct": False, "reason": f"the answer has {extra[0]!r}, which is not a swap that fixes the draft"}
    missing = [line for line in expected if line not in got]
    if missing:
        return {"correct": False, "reason": f"the answer lacks {missing[0]!r}"}
    if got != expected:
        return {"correct": False, "reason": f"the answer's lines are {got}, not in the order {expected}"}
    return {"correct": True, "reason": "the answer lists exactly the swaps that fix the draft"}
