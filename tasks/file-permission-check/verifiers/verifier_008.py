"""Use case 008 of file-permission-check: a member of the owning group with no permissions never falls through to other."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("ben", "read", "*notes*"),
    ("carl", "read", "*notes*"),
    ("ben", "read", "*slides*"),
]
EXPECTED = expected("008", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
