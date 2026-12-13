"""Use case 007 of file-permission-check: a default ACL entry for interns, which grants nothing on the folder itself."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("zoe", "create", "incoming"),
    ("zoe", "list", "incoming"),
    ("raj", "create", "incoming"),
]
EXPECTED = expected("007", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
