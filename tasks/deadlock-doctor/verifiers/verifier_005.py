"""Use case 005 of deadlock-doctor: a cheap session blocked behind the deadlock, and one waiting for a free lock."""

from snapshot import check_answer, expected

# The applications the message says must never be killed.
PROTECTED = {"payroll-run"}
EXPECTED = expected("005", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
