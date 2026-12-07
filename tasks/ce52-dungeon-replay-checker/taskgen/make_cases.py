"""Writes ce52-dungeon-replay-checker's five cases, each a level file and the replay log the game records, and checks
that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder>
"""
import json
import shutil
import sys
from pathlib import Path

TASK = Path(sys.argv[1])
sys.path.insert(0, str(TASK / "verifiers"))
from dungeon import answer, expected  # noqa: E402

LEVELS = {
    "doors": ["########", "#S.DD.E#", "#K.#K.C#", "#..C...#", "########"],
    "tutorial": ["#######", "#SKDCE#", "#..#..#", "#C....#", "#######"],
    "boundary": ["S.K", ".D.", "C#E"],
    "vault": ["##########", "#S..#C..E#", "#.K.D..#.#", "#.#.#.##D#", "#C..K...C#", "##########"],
    "catacomb": ["############", "#S...#..C..#", "#.##.#.##..#", "#..K.D..#C.#", "##.#.####D##", "#C.#..K...E#", "############"],
}

# (what, level, its file name, the moves, a header line the game writes, prompt)
CASES = [
    ("a bug report on the doors level", "doors", "level02.txt", "RRDDLUURRLDDRRUURRWDR",
     "# replay 1.4  level02  build 0.9.3",
     "Got a bug report from a tester: on level 2 they say the game let them out with the wrong number of coins. I've put the level file and their recorded replay in the folder. Can you replay it by hand and tell me what the end state should be?"),
    ("a speedrun claim on the tutorial", "tutorial", "tutorial.txt", "DRURRWRWD",
     "# replay 1.4  tutorial  build 0.9.3",
     "I moderate the speedrun board for our little dungeon game. Someone submitted a tutorial run and says they escaped with both coins. Their replay and the tutorial map are attached. Is that what the run actually does?"),
    ("off the edge on the boundary test map", "boundary", "edge_test.txt", "ULDRRDLURRDDW",
     "# replay 1.4  edge_test  build 0.9.4-dev",
     "I'm testing the new edge handling in my game with a tiny map that has no walls round it. Here's the map and a replay where I deliberately walk off the sides. What should the final state be, and which moves should the game refuse?"),
    ("one key and two doors in the vault", "vault", "vault.txt", "DLRRDDRRRRRLRUUUW",
     "# replay 1.4  vault  build 0.9.4",
     "My teammate on the game jam sent me this: \"The vault level feels broken, I swear I had a key left at the end. Replay's in the folder with the map, can someone check what really happens?\" Could you work it out?"),
    ("a long bot run through the catacomb", "catacomb", "catacomb.txt", "DDRRRRRUURURRDDDUULLLDDLLDDRRRRRUDRWL",
     "# replay 1.4  catacomb  bot seed 4471",
     "Our test bot played the catacomb level and I want to compare its log against a hand trace before I trust the new pathing. Map and bot replay attached. Where does it finish, with what, and which of its moves get refused?"),
]

for number, (what, name, level_file, moves, header, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    folder = TASK / f"use-cases/files/{case}"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    (folder / level_file).write_text("\n".join(LEVELS[name]) + "\n", encoding="utf-8")
    (folder / "replay.txt").write_text(header + "\n" + "".join(f"{index} {move}\n" for index, move in enumerate(moves, 1)), encoding="utf-8")
    files = {level_file: f"use-cases/files/{case}/{level_file}", "replay.txt": f"use-cases/files/{case}/replay.txt"}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of ce52-dungeon-replay-checker: {what}."""

from dungeon import CASES, answer, check_answer

LEVEL = CASES / "files/{case}/{level_file}"
REPLAY = CASES / "files/{case}/replay.txt"
EXPECTED = answer(LEVEL, REPLAY)


def check(run):
    return check_answer(run, LEVEL, REPLAY)
''', encoding="utf-8")
    print(case, answer(folder / level_file, folder / "replay.txt"))


def summary(state):
    return (state["x"], state["y"], state["keys"], state["coins"], state["escaped"], state["invalid_actions"])


def play(grid, moves, *, wait_after_escape=False, door_every_time=False, keys_kept=False, coins_again=False, stop_at_refusal=False, wrap=False):
    """A replay as a plausible wrong reading of the rules plays it."""
    rows, cols = len(grid), len(grid[0])
    tiles = {(x, y): c for y, row in enumerate(grid) for x, c in enumerate(row)}
    position = next(p for p, c in tiles.items() if c == "S")
    keys = coins = 0
    taken, opened, invalid, escaped = set(), set(), [], False
    delta = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0), "W": (0, 0)}
    for index, move in enumerate(moves):
        if stop_at_refusal and invalid:
            break
        dx, dy = delta[move]
        target = (position[0] + dx, position[1] + dy)
        if wrap:
            target = (target[0] % cols, target[1] % rows)
        tile = tiles.get(target, "#")
        if (escaped and not (wait_after_escape and move == "W")) or tile == "#":
            invalid.append(index)
            continue
        if tile == "D" and (target not in opened or door_every_time):
            if keys == 0:
                invalid.append(index)
                continue
            keys -= 0 if keys_kept else 1
            opened.add(target)
        position = target
        if tile == "K" and target not in taken:
            keys += 1
            taken.add(target)
        if tile == "C" and (target not in taken or coins_again):
            if target not in taken or move != "W":
                coins += 1
            taken.add(target)
        if tile == "E":
            escaped = True
    return (position[0], position[1], keys, coins, escaped, invalid)


right = [summary(expected({"actions": list(moves)}, LEVELS[name])) for _, name, _, moves, _, _ in CASES]
assert all(play(LEVELS[name], moves) == want for (_, name, _, moves, _, _), want in zip(CASES, right))
for mistake in ("wait_after_escape", "door_every_time", "keys_kept", "coins_again", "stop_at_refusal", "wrap"):
    changed = [f"{number:03d}" for number, ((_, name, _, moves, _, _), want) in enumerate(zip(CASES, right), 1) if play(LEVELS[name], moves, **{mistake: True}) != want]
    print(f"{mistake} changes cases {changed}")
    assert changed, mistake
# Rejected moves counted from 0 instead of by the log's numbers: every case refuses some move.
assert all(want[-1] for want in right)
