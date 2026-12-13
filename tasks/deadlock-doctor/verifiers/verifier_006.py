"""Use case 006 of deadlock-doctor: a spooler waiting on its own printer lock with a queue behind it."""

from snapshot import check_answer, expected

PROTECTED = {"carrier-sync"}
EXPECTED = expected("006", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
