"""A level's shortest route, computed with the student's breadth-first search (maze.py), and the check of an answer."""

import json
import re
from pathlib import Path

from maze import STEPS, find, maze_problem, open_cell, replay, shortest

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
# What each tile of a level is to the student's maze: a door is floor, water is wall.
TILES = {"#": "#", "~": "#", ".": ".", "+": ".", "S": "S", "G": "G"}


def maze(case: str, name: str) -> list[str]:
    """Case ``case``'s level file ``name`` as the student's maze rows."""
    lines = (CASES / case / name).read_text(encoding="utf-8").splitlines()
    rows = ["".join(TILES[tile] for tile in line) for line in lines if line]
    problem = maze_problem(rows)
    if problem:
        raise ValueError(f"{name}: {problem}")
    return rows


def route(rows: list[str]) -> str | None:
    """One shortest route from S to G, each move to a cell from which G is one step nearer; None if G is unreachable."""
    left = shortest(rows)
    if left is None:
        return None
    moves = ""
    r, c = find(rows, "S")[0]
    while left:
        for move, (dr, dc) in STEPS.items():
            if open_cell(rows, r + dr, c + dc):
                moved = [line.replace("S", ".") for line in rows]
                moved[r + dr] = moved[r + dr][: c + dc] + ("S" if moved[r + dr][c + dc] != "G" else "G") + moved[r + dr][c + dc + 1 :]
                rest = 0 if rows[r + dr][c + dc] == "G" else shortest(moved)
                if rest == left - 1:
                    moves, r, c, left = moves + move, r + dr, c + dc, rest
                    break
    return moves


def expected(case: str, name: str) -> list[str]:
    """The answer's lines for the level ``name`` of case ``case``."""
    moves = route(maze(case, name))
    return ["Steps: none", "Route: none"] if moves is None else [f"Steps: {len(moves)}", f"Route: {moves}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_route(run, case: str, name: str, expected: list[str]) -> dict:
    """Right when the steps match and the route, if any, is a walk of that many moves from S to G; any shortest route counts."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    if len(lines) != 2:
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not 2: {lines}"}
    if lines[0] != expected[0]:
        return {"correct": False, "reason": f"the answer says {lines[0]!r}, not {expected[0]!r}"}
    if expected[1] == "Route: none" or not lines[1].startswith("Route: "):
        right = lines[1] == expected[1]
        return {"correct": right, "reason": "the steps and route are right" if right else f"the answer says {lines[1]!r}, not {expected[1]!r}"}
    moves = lines[1].removeprefix("Route: ")
    rows = maze(case, name)
    if not re.fullmatch(r"[UDLR]+", moves) or len(moves) != len(expected[1].removeprefix("Route: ")):
        return {"correct": False, "reason": f"the answer says {lines[1]!r}, not a route of {expected[0].removeprefix('Steps: ')} moves such as {expected[1]!r}"}
    (r, c), wall = replay(rows, moves)
    if wall != -1:
        return {"correct": False, "reason": f"the answer says {lines[1]!r}, whose move {wall + 1} runs into a wall or water"}
    if rows[r][c] != "G":
        return {"correct": False, "reason": f"the answer says {lines[1]!r}, which ends at row {r + 1}, column {c + 1}, not on the exit"}
    return {"correct": True, "reason": "the steps and route are right"}
