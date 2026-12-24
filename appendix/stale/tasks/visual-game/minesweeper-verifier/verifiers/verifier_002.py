"""Use case 002 of minesweeper-verifier: the board drawn as text and the order in the message; a loss after a cascade."""

from replay import check_answer, expected, read_board

MINES, OPENING = read_board("002", "board.txt")
# The order, as the message gives it.
ORDER = [10, 23, 1, 17, 21, 16, 19, 11, 6, 22, 24, 15, 5, 0, 20, 18]
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
