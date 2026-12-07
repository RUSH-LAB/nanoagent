"""Use case 002 of deadlock-doctor: a long wait chain with no cycle."""

from snapshot import check_answer, expected

# The applications the message says must never be killed.
PROTECTED = {"checkout-api"}
EXPECTED = expected("002", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
