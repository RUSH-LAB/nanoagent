"""Use case 010 of spreadsheet-recalc: an invoice template: a true half rounded away, ROUND's digits truncated toward zero, a range handed to a function that takes one value, an IF with no else, and a literal counted beside a range."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("010", "invoice.csv", ["D2", "D3", "D4", "B5", "B6", "D6", "B7", "C7", "D7", "B8", "C8", "D8"])


def check(run):
    return check_answer(run, EXPECTED)
