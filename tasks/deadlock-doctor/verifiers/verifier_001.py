"""Use case 001 of deadlock-doctor: two deadlocks; the cheapest session of one belongs to a protected service."""

from snapshot import check_answer, expected

# The applications the message says must never be killed.
PROTECTED = {"payments-api"}
EXPECTED = expected("001", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
