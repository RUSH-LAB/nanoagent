"""Pure read-only oracle, separate from tool and scripted baseline code."""

import json
import re
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return plain(asdict(value))
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


def result(valid, message, **details):
    return {"valid": valid, "score": float(valid), "message": message, "details": details}


def token_ok(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{32}", value) is not None


def task_problem(task):
    if not isinstance(task, dict) or set(task) != {"case_id", "actions"}:
        return "malformed task"
    if task["case_id"] not in ("tutorial", "doors", "boundary"):
        return "unknown level"
    if not isinstance(task["actions"], list) or len(task["actions"]) > 24:
        return "expected at most 24 actions"
    if any(not isinstance(a, str) or a not in ("U", "D", "L", "R", "W") for a in task["actions"]):
        return "invalid action; expected U, D, L, R or W"
    return None


def grid_problem(grid, original=False):
    if not isinstance(grid, list) or not 1 <= len(grid) <= 6:
        return "grid must contain 1 to 6 rows"
    if any(not isinstance(row, str) or not 1 <= len(row) <= 8 for row in grid):
        return "grid rows must be 1 to 8 characters"
    if any(len(row) != len(grid[0]) for row in grid):
        return "grid must be rectangular"
    allowed = "#.SKDCE" if original else "#.KDCE"
    if any(c not in allowed for row in grid for c in row):
        return "invalid grid tile"
    if sum(row.count("E") for row in grid) != 1:
        return "grid must contain exactly one exit"
    if original and sum(row.count("S") for row in grid) != 1:
        return "original grid must contain exactly one start"
    return None


def pin_problem(task, pin):
    problem = task_problem(task)
    if problem:
        return problem
    if not isinstance(pin, dict) or set(pin) != {"task", "grid", "prior_runs"} or pin["task"] != task:
        return "missing or different pinned task"
    problem = grid_problem(pin["grid"], True)
    if problem:
        return problem
    prior = pin["prior_runs"]
    if not isinstance(prior, list) or not all(token_ok(r) for r in prior) or len(prior) != len(set(prior)):
        return "invalid prior run list"
    return None


def report_problem(report):
    fields = {"run", "task", "x", "y", "keys", "coins", "escaped", "grid", "invalid_actions"}
    if not isinstance(report, dict) or set(report) != fields:
        return "malformed replay report"
    if not token_ok(report["run"]):
        return "invalid run token"
    problem = task_problem(report["task"]) or grid_problem(report["grid"])
    if problem:
        return problem
    if type(report["escaped"]) is not bool:
        return "escaped must be a boolean"
    for key, upper in (("x", len(report["grid"][0]) - 1), ("y", len(report["grid"]) - 1), ("keys", 48), ("coins", 48)):
        if type(report[key]) is not int or not 0 <= report[key] <= upper:
            return "invalid " + key
    indices = report["invalid_actions"]
    if not isinstance(indices, list) or any(
        type(i) is not int or not 0 <= i < len(report["task"]["actions"]) for i in indices
    ):
        return "invalid action indices"
    if indices != sorted(set(indices)):
        return "action indices must be unique and ascending"
    return None


def expected(task, grid):
    # Immutable original tile map plus sets of consumed/opened positions.
    # Never imports production tools, test solver or a precomputed answer.
    tiles = {(x, y): c for y, row in enumerate(grid) for x, c in enumerate(row)}
    position = next(p for p, c in tiles.items() if c == "S")
    picked_keys = set()
    picked_coins = set()
    opened = set()
    invalid = []
    escaped = False
    delta = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0), "W": (0, 0)}
    for index, action in enumerate(task["actions"]):
        dx, dy = delta[action]
        target = (position[0] + dx, position[1] + dy)
        tile = tiles.get(target, "#")
        blocked = escaped or tile == "#" or (tile == "D" and target not in opened and len(picked_keys) == len(opened))
        if blocked:
            invalid.append(index)
            continue
        position = target
        if tile == "K":
            picked_keys.add(target)
        elif tile == "C":
            picked_coins.add(target)
        elif tile == "D":
            opened.add(target)
        elif tile == "E":
            escaped = True
    consumed = picked_keys | picked_coins | opened
    final = [
        "".join("." if c == "S" or (x, y) in consumed else c for x, c in enumerate(row)) for y, row in enumerate(grid)
    ]
    return {
        "x": position[0],
        "y": position[1],
        "keys": len(picked_keys) - len(opened),
        "coins": len(picked_coins),
        "escaped": escaped,
        "grid": final,
        "invalid_actions": invalid,
    }


def read_json(path):
    try:
        raw = Path(path).read_bytes()
        if len(raw) > 100000:
            return None, "oversized workspace JSON"
        return json.loads(raw.decode("utf-8")), None
    except (OSError, UnicodeError, ValueError, RecursionError):
        return None, "missing, unreadable or malformed workspace JSON"


def saved_problem(report, workspace):
    problem = report_problem(report)
    if problem:
        return problem
    saved, problem = read_json(Path(workspace) / "replays" / (report["run"] + ".json"))
    if problem:
        return problem
    problem = report_problem(saved)
    if problem:
        return problem
    if saved != report:
        return "submitted replay differs from saved artifact"
    return None
