"""Use case 006 of file-permission-check: a user whose primary group the group file lists with no members."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("ci-deploy", "read", "app.ini"),
    ("ci-deploy", "write", "app.ini"),
    ("ci-deploy", "write", "db.ini"),
    ("maya", "read", "app.ini"),
]
EXPECTED = expected("006", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
