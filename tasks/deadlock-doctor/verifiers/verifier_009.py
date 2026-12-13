"""Use case 009 of deadlock-doctor: a protected self-wait rules out a partial recovery elsewhere."""

from snapshot import check_answer, expected

PROTECTED = {"payout-writer"}
EXPECTED = expected("009", PROTECTED)


def check(run):
    return check_answer(run, EXPECTED)
