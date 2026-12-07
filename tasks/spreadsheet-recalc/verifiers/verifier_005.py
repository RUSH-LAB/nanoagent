"""Use case 005 of spreadsheet-recalc: half-away rounding, negative digits, and ranges with text, booleans and empty cells."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("005", "rounding.csv", ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"])


def check(run):
    return check_answer(run, EXPECTED)
