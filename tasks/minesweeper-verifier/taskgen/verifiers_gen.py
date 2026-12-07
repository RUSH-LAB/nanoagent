"""Writes tasks/minesweeper-verifier/verifiers/verifier_00N.py. Run from the repo root."""

from pathlib import Path

OUT = Path.cwd() / "tasks/minesweeper-verifier/verifiers"
V = {
    "001": ("the bot's log as JSON; a win, with clicks a flood had already opened", "read_json",
            'MINES, OPENING, ORDER = read_json("001", "bot_run_017.json")'),
    "002": ("the board drawn as text and the order in the message; a loss after a cascade", "read_board",
            '''MINES, OPENING = read_board("002", "board.txt")
# The order, as the message gives it.
ORDER = [10, 23, 1, 17, 21, 16, 19, 11, 6, 22, 24, 15, 5, 0, 20, 18]'''),
    "003": ("everything in the message as row and column; a first click whose clue is 1", "",
            '''# The board and the order, as the message gives them (rows and columns).
MINES = {(0, 4), (1, 0), (3, 3), (4, 0)}
OPENING = (1, 1)
CLICKS = [(2, 0), (1, 4), (3, 4), (0, 0), (4, 4), (1, 3), (3, 0), (4, 2), (2, 2), (1, 2), (2, 1), (3, 3), (4, 3), (1, 0),
          (4, 0), (4, 1), (0, 3), (3, 2), (2, 3), (0, 4), (0, 2), (2, 4), (0, 1), (3, 1)]
ORDER = [row * 5 + col for row, col in CLICKS]'''),
    "004": ("the clicks as a CSV and the mines in the message; a win with mines left in the order", "read_clicks",
            '''# The mines and the first click, as the message gives them.
MINES = {(2, 0), (2, 1), (2, 3), (2, 4)}
OPENING = (0, 0)
ORDER = read_clicks("004", "clicks.csv")'''),
    "005": ("the student's board, all in the message; a loss on the sixth click", "",
            '''# The board and the order, as the message gives them.
MINES = {(0, 3), (1, 4), (3, 2), (4, 4)}
OPENING = (0, 0)
ORDER = [13, 22, 18, 19, 4, 9, 14, 17, 8, 24, 23, 3]'''),
}
for case, (what, reader, body) in V.items():
    names = ", ".join(sorted(["check_answer", "expected", *([reader] if reader else [])]))
    (OUT / f"verifier_{case}.py").write_text(f'''"""Use case {case} of minesweeper-verifier: {what}."""

from replay import {names}

{body}
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
''')
print("written")
