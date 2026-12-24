"""The five cases' shared solver and check (copied into tasks/puzzle-solver/verifiers/shapes.py): reads a level file of the
block-puzzle game (a BOARD drawn in # and ., then each PIECE <name> drawn in # and .), finds the pieces that fill the
board's gap as drawn with the student's checks.fits, and checks the final reply's answer."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from checks import fits

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def read_level(case, name):
    board, pieces, current = [], [], None
    for line in (FILES / case / name).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        if line == "BOARD":
            current = board
        elif line.startswith("PIECE "):
            pieces.append(SimpleNamespace(name=line.split()[1], rows=[]))
            current = pieces[-1].rows
        else:
            current.append(line)
    return SimpleNamespace(picture=board, pieces=pieces)


def solve(case, name):
    """The names of the pieces that fill the gap, in the file's order; ``none`` when no piece does."""
    return fits(read_level(case, name)) or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(line.casefold() for line in lines) != sorted(line.casefold() for line in expected):
        return {"correct": False, "reason": f"the pieces that fill the gap are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "exactly the pieces that fill the gap"}
