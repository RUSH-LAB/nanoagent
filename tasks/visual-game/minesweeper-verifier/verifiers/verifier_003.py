"""Use case 003 of minesweeper-verifier: everything in the message as row and column; a first click whose clue is 1."""

from replay import check_answer, expected

# The board and the order, as the message gives them (rows and columns).
MINES = {(0, 4), (1, 0), (3, 3), (4, 0)}
OPENING = (1, 1)
CLICKS = [(2, 0), (1, 4), (3, 4), (0, 0), (4, 4), (1, 3), (3, 0), (4, 2), (2, 2), (1, 2), (2, 1), (3, 3), (4, 3), (1, 0),
          (4, 0), (4, 1), (0, 3), (3, 2), (2, 3), (0, 4), (0, 2), (2, 4), (0, 1), (3, 1)]
ORDER = [row * 5 + col for row, col in CLICKS]
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
