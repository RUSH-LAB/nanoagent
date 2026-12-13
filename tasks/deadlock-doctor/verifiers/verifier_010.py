"""Use case 010 of deadlock-doctor: three simultaneous cycles with protected services and other waiters."""

from snapshot import check_answer, expected

PROTECTED = {"enrollment-api", "fee-posting"}
EXPECTED = expected("010", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
