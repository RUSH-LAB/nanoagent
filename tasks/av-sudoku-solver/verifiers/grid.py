"""What every av-sudoku-solver verifier shares: the solution of a case's givens by the student's solver
(sudoku.solve), written in SKILL.md's form, and the check of the final reply's last <answer> block."""

import json
import re
from pathlib import Path

from sudoku import solve

NO_SOLUTION = "No solution"


def solution_lines(givens):
    """The answer's lines: the solved grid's nine rows, or "No solution"."""
    solved = solve(list("".join(givens)))
    return [NO_SOLUTION] if solved is None else ["".join(solved[r * 9 : r * 9 + 9]) for r in range(9)]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_grid(run, givens, expected):
    """Every case's givens have one solution or none (gen.py counts them), so the answer must be EXPECTED."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if expected == [NO_SOLUTION] or lines == [NO_SOLUTION]:
        right = lines == expected
        return {"correct": right, "reason": "right" if right else f"the answer is {lines!r}, not {expected!r}"}
    if len(lines) != 9:
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not nine rows: {lines}"}
    for r, (got, want) in enumerate(zip(lines, expected), start=1):
        if got != want:
            return {"correct": False, "reason": f"row {r} is {got!r}, not {want!r}"}
    return {"correct": True, "reason": "the grid is the puzzle's solution"}
