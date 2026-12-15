"""Use case 007 of spreadsheet-recalc: a commission sheet full of errors: an unknown function, a wrong number of arguments checked before its argument's own error, and which error wins when two meet."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("007", "commission.csv", ["F2", "E3", "F3", "E4", "F4", "B5", "D5", "E5", "F5", "G5"])


def check(run):
    return check_answer(run, EXPECTED)
