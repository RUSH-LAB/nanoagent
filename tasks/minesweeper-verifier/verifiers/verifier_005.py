"""Use case 005 of minesweeper-verifier: the student's board, all in the message; a loss on the sixth click."""

from replay import check_answer, expected

# The board and the order, as the message gives them.
MINES = {(0, 3), (1, 4), (3, 2), (4, 4)}
OPENING = (0, 0)
ORDER = [13, 22, 18, 19, 4, 9, 14, 17, 8, 24, 23, 3]
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
