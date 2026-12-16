"""Use case 008 of minesweeper-verifier: a solver's printed numpy dump, the mines as a 0/1 grid; a win whose last
reveal is a 0 clue that floods the rest of the board."""

import re

from replay import CASES, check_answer, expected

DUMP = (CASES / "008/solver_dump.txt").read_text(encoding="utf-8")
GRID = [int(cell) for cell in re.findall(r"[01]", DUMP[DUMP.index("mines =") + len("mines ="):DUMP.index("first_click")])]
MINES = {divmod(index, 5) for index, cell in enumerate(GRID) if cell}
OPENING = tuple(map(int, re.search(r"first_click = \((\d), (\d)\)", DUMP).groups()))
ORDER = [int(index) for index in re.search(r"order = \[([\d\s]+)\]", DUMP).group(1).split()]
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
