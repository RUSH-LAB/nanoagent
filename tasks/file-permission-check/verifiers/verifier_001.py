"""Use case 001 of file-permission-check: two finance clerks in the owning group, which may read the budget but not write it."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("dana", "read", "*.xlsx"),
    ("dana", "write", "*.xlsx"),
    ("li", "read", "*.xlsx"),
    ("li", "write", "*.xlsx"),
]
EXPECTED = expected("001", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
