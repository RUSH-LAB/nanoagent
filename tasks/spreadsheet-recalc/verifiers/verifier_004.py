"""Use case 004 of spreadsheet-recalc: operator precedence and grouping, comparisons across kinds and a fractional power."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("004", "precedence.csv", ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"])


def check(run):
    return check_answer(run, EXPECTED)
