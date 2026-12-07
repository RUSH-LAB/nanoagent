"""Writes ce52-grid-game-replay-validator's level files and input recordings, and checks in code that every
plausible misreading of the rules changes some case's answer. Run from the repo root."""

import random
import sys
from pathlib import Path

sys.path.insert(0, "tasks/ce52-grid-game-replay-validator/verifiers")
from checks import expected  # noqa: E402

FILES = Path("tasks/ce52-grid-game-replay-validator/use-cases/files")
WORDS = {"U": "UP", "D": "DOWN", "L": "LEFT", "R": "RIGHT", "W": "WAIT"}

LEVELS = {
    "crypt_03.txt": ["##########",
                     "#S..#...C#",
                     "#.K.D.#..#",
                     "#..##.#K.#",
                     "#C....D.E#",
                     "##########"],
    "vault_01.txt": ["S..C",
                     ".#D.",
                     "K#.E"],
    "mines_07.txt": ["############",
                     "#S.C#..K...#",
                     "#.###.####.#",
                     "#...D..C#..#",
                     "#.#.###.#D##",
                     "#K#...C...E#",
                     "############"],
    "garden_02.txt": ["#######",
                      "#S.C..#",
                      "#.###.#",
                      "#.#E#.#",
                      "#.#D#.#",
                      "#K...C#",
                      "#######"],
}
# case: (level, recording file, player, the inputs in order)
CASES = {
    "001": ("crypt_03.txt", "run_0412.log", "mira", "DRRRRLRUUWRRRDDLDLRRW"),
    "002": ("vault_01.txt", "run_0057.log", "jonas", "ULDDDUURRDDRWWU"),
    "003": ("mines_07.txt", "run_1130.log", "tess", "DDRRRLLDDUURRRRRRDDRRR"),
    "004": ("garden_02.txt", "run_0789.log", "ok_bruno", "RRRRDDDDLLULLRRUUD"),
    "005": ("crypt_03.txt", "run_0413.log", "mira", "DRDDLRRRRRRLRUUURWW"),
}


def mutant(task, grid, wait_after_escape=False, play_after_escape=False, door_needs_key_again=False,
           door_keeps_key=False, door_free=False):
    """The oracle with one rule misread."""
    tiles = {(x, y): c for y, row in enumerate(grid) for x, c in enumerate(row)}
    position = next(p for p, c in tiles.items() if c == "S")
    keys, coins, used, opened, invalid, escaped = 0, 0, set(), set(), [], False
    delta = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0), "W": (0, 0)}
    for index, action in enumerate(task["actions"]):
        dx, dy = delta[action]
        target = (position[0] + dx, position[1] + dy)
        tile = tiles.get(target, "#")
        if target in used:
            tile = "."
        if target in opened and not door_needs_key_again:
            tile = "."
        late = escaped and not play_after_escape and not (wait_after_escape and action == "W")
        locked = tile == "D" and not door_free and keys == 0
        if late or tile == "#" or locked:
            invalid.append(index)
            continue
        position = target
        if tile == "K":
            keys += 1
            used.add(target)
        elif tile == "C":
            coins += 1
            used.add(target)
        elif tile == "D":
            if not door_keeps_key and not door_free:
                keys -= 1
            opened.add(target)
        elif tile == "E":
            escaped = True
    final = ["".join("." if c == "S" or (x, y) in used | opened else c for x, c in enumerate(row))
             for y, row in enumerate(grid)]
    return {"x": position[0], "y": position[1], "keys": keys, "coins": coins, "escaped": escaped, "grid": final,
            "invalid_actions": invalid}


MISTAKES = ["wait_after_escape", "play_after_escape", "door_needs_key_again", "door_keeps_key", "door_free"]

results = {}
for case, (level_name, log_name, player, moves) in CASES.items():
    grid = LEVELS[level_name]
    task = {"actions": list(moves)}
    right = expected(task, grid)
    assert mutant(task, grid) == right, case
    results[case] = {name: mutant(task, grid, **{name: True}) != right for name in MISTAKES}
    print(case, right)
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / level_name).write_text("\n".join(grid) + "\n", encoding="utf-8")
    rng = random.Random(case)
    frame, lines = rng.randint(40, 90), [f"# recording {log_name[:-4]}  level {level_name[:-4]}  player {player}"]
    for move in moves:
        lines.append(f"{frame:05d} {WORDS[move]}")
        frame += rng.randint(9, 48)
    (folder / log_name).write_text("\n".join(lines) + "\n", encoding="utf-8")
for name in MISTAKES:
    print(name, "caught by", [case for case in CASES if results[case][name]])
