"""Use case 003 of file-permission-check: a named-user ACL entry on the file, behind a home directory the user cannot search."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("sam", "read", "*survey*.csv"),
    ("sam", "list", "data"),
]
EXPECTED = expected("003", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
