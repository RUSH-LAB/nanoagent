"""Use case 005 of minesweeper-verifier: the student's board, all in the message; a loss on the sixth click."""

from replay import check_answer, expected

# The board and the order, as the message gives them (rows and columns).
MINES = {(0, 3), (1, 4), (3, 2), (4, 4)}
OPENING = (0, 0)
CLICKS = [(2, 3), (4, 2), (3, 3), (3, 4), (0, 4), (1, 4), (2, 4), (3, 2), (1, 3), (4, 4), (4, 3), (0, 3)]
ORDER = [row * 5 + col for row, col in CLICKS]
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
