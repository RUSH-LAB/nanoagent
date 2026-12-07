"""The repaired orders as the skill's answer lines: a header, then one line per saved order file in file-name order,
each field as the student's repair gives it and blank when no rule repairs it."""

import json
import re
from pathlib import Path

import repair
from contract import FieldName

HEADER = "file,order_id,email,quantity,unit_price_cents,country,ship_date,express"


def expected_lines(folder):
    lines = [HEADER]
    for path in sorted(Path(folder).iterdir()):
        repaired, _ = repair.repair(path.read_text(encoding="utf-8"))
        lines.append(",".join([path.name, *(repaired[field] or "" for field in FieldName)]))
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_orders(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected):
        got = lines[number] if number < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"answer line {number + 1} is {got!r}, expected {want!r}"}
    if len(lines) > len(expected):
        return {"correct": False, "reason": f"extra answer lines {lines[len(expected):]}"}
    return {"correct": True, "reason": f"all {len(expected) - 1} orders repaired"}
