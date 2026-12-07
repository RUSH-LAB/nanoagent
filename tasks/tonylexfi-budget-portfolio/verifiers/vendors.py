"""A case's answer lines, computed by the student's rules.expected from the vendors and limits, and the check of a
run's answer."""

import csv
import json
import re
from pathlib import Path

from contract import Candidate, DataOutput
from rules import expected

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def sheet(case, name):
    """(vendor, annual cost, score, covers, approved) rows of a procurement export."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [(r["Vendor"], int(r["Annual cost (USD)"].replace(",", "")), int(r["Team score"]),
                 [c.strip() for c in r["Covers"].split(";")], r["Legal approved"] == "Yes")
                for r in csv.DictReader(file)]


def answer(vendors, budget, most, needs):
    """`Vendors: a, b` (alphabetical) or `Vendors: none`, then `Cost: N` and `Score: N`."""
    best = expected(DataOutput(budget, most, needs, [Candidate(*row) for row in vendors]))
    names = [row["source_id"] for row in best["rows"]]
    return [f"Vendors: {', '.join(names) or 'none'}", f"Cost: {best['total_cost']}", f"Score: {best['total_value']}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def tidy(line):
    label, _, rest = line.partition(":")
    if label.strip().lower() == "cost":
        rest = rest.replace("$", "").replace(",", "")
    return f"{label.strip()}: {', '.join(part.strip() for part in rest.split(','))}"


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [tidy(line) for line in got]
    for line, want in zip(got, expected_lines):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "the vendors, cost and score are right"}
