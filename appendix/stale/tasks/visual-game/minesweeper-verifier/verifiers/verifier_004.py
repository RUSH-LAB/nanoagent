"""Use case 004 of minesweeper-verifier: the clicks as a CSV and the mines in the message; a win with mines left in the order."""

from replay import check_answer, expected, read_clicks

# The mines and the first click, as the message gives them.
MINES = {(2, 0), (2, 1), (2, 3), (2, 4)}
OPENING = (0, 0)
ORDER = read_clicks("004", "clicks.csv")
EXPECTED = expected(MINES, OPENING, ORDER)


def check(run):
    return check_answer(run, EXPECTED)
