"""Use case 009 of spreadsheet-recalc: a total whose range takes in its own cell: which cells are on the circle, which only inherit its error, and one that mentions it in a branch never taken yet evaluates."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("009", "quarters.csv", ["B4", "B5", "D4", "D5", "B6", "C6", "D6", "B7", "C7", "D7"])


def check(run):
    return check_answer(run, EXPECTED)
