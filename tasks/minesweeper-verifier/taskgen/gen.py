"""Finds, for each minesweeper-verifier case, a bot's click order (a seeded shuffle of the cells the opening leaves
covered) with the outcome the case wants, by the student's replay; prints the orders and writes the case files.
Run from tasks/minesweeper-verifier/verifiers: python3 tasks/minesweeper-verifier/taskgen/gen.py"""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, ".")
import game  # noqa: E402

FILES = Path("../use-cases/files")
# case: (mines, opening, wanted result, the fewest reveals skipped because a flood opened them, the fewest reveals)
WANT = {
    "001": ({(0, 0), (2, 2), (2, 3), (4, 1)}, (4, 4), "won", 2, 6),
    "002": ({(1, 0), (1, 1), (3, 3), (4, 4)}, (0, 4), "lost", 1, 6),
    "003": ({(0, 4), (1, 0), (3, 3), (4, 0)}, (1, 1), "lost", 1, 5),
    "004": ({(2, 0), (2, 1), (2, 3), (2, 4)}, (0, 0), "won", 1, 4),
    "005": ({(0, 3), (1, 4), (3, 2), (4, 4)}, (0, 0), "lost", 0, 6),
}


def skipped(mines, opening, order, reveals):
    """How many cells of the order before the game ended were passed over as already open."""
    last = order.index(reveals[-1])
    return last + 1 - len(reveals)


ORDERS = {}
for case, (mines, opening, result, skips, fewest) in WANT.items():
    game.MINES, game.OPENING = set(mines), opening
    opened, _ = game.initial()
    covered = sorted(row * 5 + col for row, col in game.CELLS - opened)
    rng = random.Random(f"minesweeper-verifier:{case}")
    for _ in range(100_000):
        order = rng.sample(covered, len(covered))
        reveals, status, _ = game.play(mines, opening, order)
        if status == result and skipped(mines, opening, order, reveals) >= skips and len(reveals) >= fewest:
            break
    else:
        raise SystemExit(f"{case}: no order found")
    ORDERS[case] = order
    print(case, sorted(mines), opening, order, game.play(mines, opening, order))

# 001: the bot's log as JSON; 002: the board drawn as text; 004: the clicks as a CSV.
FILES.joinpath("001").mkdir(parents=True, exist_ok=True)
mines, opening = WANT["001"][:2]
FILES.joinpath("001/bot_run_017.json").write_text(json.dumps(
    {"board": "5x5", "mines": [list(cell) for cell in sorted(mines)], "first_click": list(opening),
     "click_order": ORDERS["001"]}, indent=2) + "\n")
FILES.joinpath("002").mkdir(parents=True, exist_ok=True)
mines, opening = WANT["002"][:2]
FILES.joinpath("002/board.txt").write_text("".join(
    " ".join("*" if (row, col) in mines else "S" if (row, col) == opening else "." for col in range(5)) + "\n"
    for row in range(5)))
FILES.joinpath("004").mkdir(parents=True, exist_ok=True)
FILES.joinpath("004/clicks.csv").write_text("step,row,col\n" + "".join(
    f"{step},{index // 5},{index % 5}\n" for step, index in enumerate(ORDERS["004"], start=1)))
