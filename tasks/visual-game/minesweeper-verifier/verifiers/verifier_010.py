"""Use case 010 of minesweeper-verifier: a game engine's log with cells as x (the column) and y (the row), as the
message says; a win, read as row and column the indices come out transposed."""

import re

from replay import CASES, check_answer, expected

LOG = (CASES / "010/game.log").read_text(encoding="utf-8")
MINES = {(int(y), int(x)) for x, y in re.findall(r"mine placed at x=(\d) y=(\d)", LOG)}
X, Y = re.search(r"opening click at x=(\d) y=(\d)", LOG).groups()
OPENING = (int(Y), int(X))
QUEUE = sorted((int(step), int(y) * 5 + int(x)) for step, x, y in re.findall(r"queue\[(\d+)\] x=(\d) y=(\d)", LOG))
EXPECTED = expected(MINES, OPENING, [index for _, index in QUEUE])


def check(run):
    return check_answer(run, EXPECTED)
