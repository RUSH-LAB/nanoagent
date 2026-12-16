"""Use case 006 of minesweeper-verifier: a crashed bot's console output; a win that only a flood through diagonal
neighbours gives (flooding sideways only, the plan later reveals a mine)."""

import re

from replay import CASES, check_answer, expected

LOG = (CASES / "006/console.txt").read_text(encoding="utf-8")
MINES = {(int(row), int(col)) for row, col in re.findall(r"\((\d), (\d)\)", re.search(r"mines \(row, col\):(.*)", LOG).group(1))}
OPENING = tuple(map(int, re.search(r"first click \(row, col\): \((\d), (\d)\)", LOG).groups()))
ORDER = [int(index) for index in re.search(r"click order \(cell index\):(.*)", LOG).group(1).split()]
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
