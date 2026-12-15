"""Use case 008 of spreadsheet-recalc: a stock list with gaps: a formula that points at an empty cell gives the number 0, which then counts and compares as a number, and comparisons across empty, text and numbers."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("008", "stock.csv", ["E3", "B4", "E4", "F4", "D5", "E5", "F5", "B6", "E6", "F6"])


def check(run):
    return check_answer(run, EXPECTED)
