"""Use case 004 of deadlock-doctor: two killable sessions tie for the least work lost."""

from snapshot import check_answer, expected

# The applications the message says must never be killed.
PROTECTED = set()
EXPECTED = expected("004", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
