"""A case's answer lines, computed by the student's allocate_subnets from the base block and the subnets needed, and
the check of a run's answer."""

import csv
import json
import re
from pathlib import Path

from allocate import allocate_subnets
from contract import AllocateInput, Status, SubnetRequest

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def request_sheet(case, name):
    """(name, hosts) rows of a VLAN request sheet."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [(r["VLAN name"], int(r["Hosts needed"])) for r in csv.DictReader(file)]


def answer(base, needs):
    """`name: cidr, N usable` per subnet in alphabetical order, or the single line `does not fit`."""
    made = allocate_subnets(AllocateInput(base, [SubnetRequest(n, h) for n, h in needs]), None)
    if made.status is Status.INFEASIBLE:
        return ["does not fit"]
    return [f"{a.id}: {a.cidr}, {a.usable_hosts} usable" for a in made.allocations]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", re.sub(r"\s*,\s*", ", ", re.sub(r"\s*:\s*", ": ", line, count=1))).lower() for line in got]
    for line, want in zip(got, expected):
        if line != want.lower():
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every subnet is right"}
