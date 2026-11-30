from slimconfig import build_output, plain_output

from contract import ReplayInput, SaveInput
from plugin.pin_level import pin_level
from plugin.read_level import read_level
from plugin.save_replay import save_replay

TUTORIAL = {"case_id": "tutorial", "actions": ["R", "R", "R", "R"]}


def solve(task, rows):
    # Scripted LOCAL solver: mutable grid and inventory counters. Not an agent run.
    grid = [list(row) for row in rows]
    for y, row in enumerate(grid):
        if "S" in row:
            x = row.index("S")
            break
    grid[y][x] = "."
    keys = coins = 0
    escaped = False
    invalid = []
    for i, action in enumerate(task["actions"]):
        if escaped:
            invalid.append(i)
            continue
        if action == "W":
            continue
        nx, ny = x, y
        if action == "U":
            ny -= 1
        elif action == "D":
            ny += 1
        elif action == "L":
            nx -= 1
        else:
            nx += 1
        if not (0 <= ny < len(grid) and 0 <= nx < len(grid[0])) or grid[ny][nx] == "#":
            invalid.append(i)
            continue
        tile = grid[ny][nx]
        if tile == "D":
            if keys == 0:
                invalid.append(i)
                continue
            keys -= 1
            grid[ny][nx] = "."
        elif tile == "K":
            keys += 1
            grid[ny][nx] = "."
        elif tile == "C":
            coins += 1
            grid[ny][nx] = "."
        elif tile == "E":
            escaped = True
        x, y = nx, ny
    return {
        "x": x,
        "y": y,
        "keys": keys,
        "coins": coins,
        "escaped": escaped,
        "grid": ["".join(row) for row in grid],
        "invalid_actions": invalid,
    }


def start(workspace, task=None):
    value = build_output(TUTORIAL if task is None else task, ReplayInput)
    pin = pin_level(value, workspace)
    read = read_level(value, workspace)
    return value, pin, read


def save(workspace, value, read, answer=None):
    if answer is None:
        answer = solve(plain_output(value), read.grid)
    given = build_output({"run": read.run, "task": plain_output(value), **answer}, SaveInput)
    return given, save_replay(given, workspace)
