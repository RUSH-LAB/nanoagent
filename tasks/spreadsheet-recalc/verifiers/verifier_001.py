"""Use case 001 of spreadsheet-recalc: a monthly budget with a division that does not terminate."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("001", "budget.csv", ["B5", "B6", "B7", "B8", "B9"])


def check(run):
    return check_answer(run, EXPECTED)
