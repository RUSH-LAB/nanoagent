"""Use case 002 of file-permission-check: the owner's own read-only bits decide for her, though her group may write."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("kim", "write", "*.indd"),
    ("leo", "write", "*.indd"),
]
EXPECTED = expected("002", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
