"""The student's grid rules and Dijkstra (src/plugin/grid.py), on the case's grid.txt, and the check of the final
reply's <answer> block: the minimum cost, and a path that is valid and costs it (any cheapest path is right)."""

import json
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
WALL = "#"
CELL = r"\(\s*(\d+)\s*,\s*(\d+)\s*\)"
# up, right, down, left
MOVES = ((-1, 0), (0, 1), (1, 0), (0, -1))


def size(grid):
    return len(grid), len(grid[0])


def in_bounds(grid, cell):
    row, col = cell
    rows, cols = size(grid)
    return 0 <= row < rows and 0 <= col < cols


def is_open(grid, cell):
    return in_bounds(grid, cell) and grid[cell[0]][cell[1]] != WALL


def cell_cost(grid, cell):
    return int(grid[cell[0]][cell[1]])


def neighbors(grid, cell):
    """The open cells one move from ``cell``, in the order up, right, down, left."""
    row, col = cell
    steps = ((row + dr, col + dc) for dr, dc in MOVES)
    return [step for step in steps if is_open(grid, step)]


def adjacent(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def path_cost(grid, path):
    return sum(cell_cost(grid, cell) for cell in path)


def solve(grid, start, target):
    """The minimum cost from start to target and one path of that cost, or (None, []) when unreachable."""
    if not is_open(grid, start) or not is_open(grid, target):
        return None, []
    best = {start: cell_cost(grid, start)}
    previous = {}
    done = set()
    while True:
        frontier = [(cost, cell) for cell, cost in best.items() if cell not in done]
        if not frontier:
            return None, []
        cost, cell = min(frontier)
        if cell == target:
            break
        done.add(cell)
        for step in neighbors(grid, cell):
            candidate = cost + cell_cost(grid, step)
            if step not in done and (step not in best or (candidate, cell) < (best[step], previous[step])):
                best[step] = candidate
                previous[step] = cell
    path = [target]
    while path[-1] != start:
        path.append(previous[path[-1]])
    return best[target], path[::-1]


def read_grid(case):
    return tuple(line.strip() for line in (CASES / case / "grid.txt").read_text(encoding="utf-8").splitlines()
                 if line.strip())


def expected(case, start, target):
    """The answer lines: the minimum cost and the student's cheapest path, or No path."""
    cost, path = solve(read_grid(case), start, target)
    return ["No path"] if cost is None else [f"Cost: {cost}", "Path: " + " ".join(f"({r}, {c})" for r, c in path)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def path_problem(grid, start, target, line, cost):
    """Why the Path line is not a valid path of the given cost, or None."""
    if not re.fullmatch(rf"Path: {CELL}(?: {CELL})*", line):
        return f"the second line is {line!r}, not Path: and the cells as (row, col)"
    path = [(int(r), int(c)) for r, c in re.findall(CELL, line)]
    if path[0] != start or path[-1] != target:
        return f"the path runs from {path[0]} to {path[-1]}, not from {start} to {target}"
    if not all(is_open(grid, cell) for cell in path):
        return "the path leaves the grid or enters a wall"
    if not all(adjacent(a, b) for a, b in zip(path, path[1:])):
        return "the path has a step that is not one move up, down, left or right"
    if len(set(path)) != len(path):
        return "the path visits a cell twice"
    if path_cost(grid, path) != cost:
        return f"the path costs {path_cost(grid, path)}, not {cost}"
    return None


def check_answer(run, case, expected_lines):
    """Right when the cost line matches and the path is any valid path of that cost, between the expected path's
    first and last cells."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if not lines:
        return {"correct": False, "reason": "the final answer block is empty"}
    if lines[0] != expected_lines[0]:
        return {"correct": False, "reason": f"the first line is {lines[0]!r}, expected {expected_lines[0]!r}"}
    if expected_lines[0] == "No path":
        if len(lines) != 1:
            return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected only No path"}
        return {"correct": True, "reason": "the target cannot be reached"}
    if len(lines) != 2:
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected Cost: and Path:"}
    ends = re.findall(CELL, expected_lines[1])
    start, target = (int(ends[0][0]), int(ends[0][1])), (int(ends[-1][0]), int(ends[-1][1]))
    problem = path_problem(read_grid(case), start, target, lines[1], int(expected_lines[0][6:]))
    if problem:
        return {"correct": False, "reason": problem}
    return {"correct": True, "reason": "the cost is the minimum and the path is valid and costs it"}
