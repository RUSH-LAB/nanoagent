"""Use case 006 of spreadsheet-recalc: a gradebook where a blank and a word sit among the marks: empty and text as operands against empty and text inside a range, an average of nothing, and an error inside a range."""

from sheet import check_answer, expected

# The cells asked for, in the order the message asks.
EXPECTED = expected("006", "gradebook.csv", ["E2", "E3", "F3", "F4", "G4", "F5", "C6", "D6", "F6", "G6"])


def check(run):
    return check_answer(run, EXPECTED)
