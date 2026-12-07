"""What every sz-fefo-allocation verifier shares: the warehouse's lot inventory export read into the student's lots
(expiry as a day number from 2000), the student's operation.expected as the pick (input_problem must pass), the answer's lines,
and the check of the final reply."""

import csv
import json
import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from operation import expected, input_problem

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
EPOCH = date(2000, 1, 1)  # day numbers count from here, within the student's bounds


def pick_lines(case, item, quantity, ship):
    """The answer's lines: 'LOT units' per lot picked, in picking order, then 'Short: N'."""
    with open(FILES / case / "lot_inventory.csv", newline="", encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["Item"] == item]
    lots = [SimpleNamespace(lot_id=row["Lot"], expires_day=(date.fromisoformat(row["Expiry Date"]) - EPOCH).days,
                            units=int(row["On Hand"])) for row in rows]
    order = SimpleNamespace(lots=lots, quantity=quantity, ship_day=(ship - EPOCH).days, destination="pick.json")
    problem = input_problem(order)
    if problem:
        raise ValueError(f"case {case}: {problem}")
    picks, short = expected(order)
    return [f"{pick['lot_id']} {pick['units']}" for pick in picks] + [f"Short: {short}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_pick(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where the pick is {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "the lots, units and shortage match first-expiry-first-out"}
