"""Use case 002 of spreadsheet-recalc: a costs export with a number typed as text and a cell that refers to itself."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("002", "q3_costs.csv", ["D3", "E2", "E5", "E6", "B7", "E7"])


def check(run):
    return check_answer(run, EXPECTED)
