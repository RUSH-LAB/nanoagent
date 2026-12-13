"""Use case 007 of deadlock-doctor: two transfers tie, and their session IDs have different lengths."""

from snapshot import check_answer, expected

PROTECTED = set()
EXPECTED = expected("007", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
