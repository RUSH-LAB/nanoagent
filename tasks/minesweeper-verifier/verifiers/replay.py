"""A case's board and click order read from its files (or stated by its verifier, from the message), the answer
lines from the student's replay (game.play), and the check of the final reply's <answer> block."""

import csv
import json
import re
from pathlib import Path

from game import play

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def read_json(case, name):
    """A bot's log: its mines and first click as [row, col], its click order as indices."""
    log = json.loads((CASES / case / name).read_text(encoding="utf-8"))
    return {tuple(cell) for cell in log["mines"]}, tuple(log["first_click"]), log["click_order"]


def read_board(case, name):
    """A board drawn as text: * a mine, S the first click, . any other cell."""
    grid = [line.split() for line in (CASES / case / name).read_text(encoding="utf-8").splitlines() if line.strip()]
    mines = {(row, col) for row, cells in enumerate(grid) for col, cell in enumerate(cells) if cell == "*"}
    (opening,) = [(row, col) for row, cells in enumerate(grid) for col, cell in enumerate(cells) if cell == "S"]
    return mines, opening


def read_clicks(case, name):
    """Clicks as a CSV of step, row, col: the order as indices."""
    with open(CASES / case / name, newline="", encoding="utf-8") as handle:
        rows = sorted(csv.DictReader(handle), key=lambda row: int(row["step"]))
    return [int(row["row"]) * 5 + int(row["col"]) for row in rows]


def expected(mines, opening, order):
    reveals, status, open_cells = play(mines, opening, order)
    return [f"Reveals: {', '.join(map(str, reveals))}", f"Result: {status}", f"Safe cells open: {open_cells}"]


def normal(line):
    return re.sub(r"\s*,\s*", ", ", re.sub(r"\s+", " ", line.strip()))


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [normal(line) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "matches"}
