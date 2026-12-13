"""Use case 008 of deadlock-doctor: interleaved workers eventually wait for the same unheld lock."""

from snapshot import check_answer, expected

PROTECTED = set()
EXPECTED = expected("008", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
