"""Use case 004 of file-permission-check: a sticky shared tmp folder: deleting needs nothing on the file, only ownership of it or of the folder."""

from access import check_answer, expected

# Identify the requested items in the saved listings.
QUESTIONS = [
    ("alex", "delete", "*notes*"),
    ("alex", "delete", "*.log"),
    ("jordan", "delete", "*notes*"),
]
EXPECTED = expected("004", QUESTIONS)


def check(run):
    return check_answer(run, EXPECTED)
