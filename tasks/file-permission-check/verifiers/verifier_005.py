"""Use case 005 of file-permission-check: an ACL mask that cuts a named user's and the owning group's write."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("omar", "read", "api.*"),
    ("omar", "write", "api.*"),
    ("nina", "write", "api.*"),
    ("hugo", "read", "api.*"),
]
EXPECTED = expected("005", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
