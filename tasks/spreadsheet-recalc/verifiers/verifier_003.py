"""Use case 003 of spreadsheet-recalc: a cycle through an IF branch never taken, and IFERROR catching it."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("003", "loop.csv", ["A2", "A3", "A4", "A5", "B6", "A7"])


def check(run):
    return check_answer(run, EXPECTED)
