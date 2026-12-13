"""Use case 009 of file-permission-check: a sticky folder shown as T, a setgid folder shown as S without execute, and root."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("eli", "delete", "*1210.tar.gz"),
    ("fay", "delete", "*1210.tar.gz"),
    ("root", "delete", "*1210.tar.gz"),
    ("gus", "list", "nightly"),
    ("eli", "list", "release"),
]
EXPECTED = expected("009", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
