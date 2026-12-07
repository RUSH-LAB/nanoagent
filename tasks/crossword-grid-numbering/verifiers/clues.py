"""A case's grid numbered by the student's grid.number and written as the skill's answer lines."""

import json
import re
from pathlib import Path

from grid import Direction, number

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def read_grid(case, name):
    """The rows of a grid file: one line per row, '#' black and '.' white."""
    return [line.strip() for line in (CASES / case / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def expected(rows):
    """Across: and Down: lines, each entry as its number and length, in number order."""
    entries = number(rows)
    def line(direction, label):
        found = [f"{entry.number} ({entry.length})" for entry in entries if entry.direction is direction]
        return f"{label}: {', '.join(found)}"
    return [line(Direction.ACROSS, "Across"), line(Direction.DOWN, "Down")]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every clue number and length matches"}
