"""Use case 009 of database-crash-recovery: a loser rewrites a page a committed transaction set, so the page returns to the committed value."""

from aries import check_answer, expected

EXPECTED = expected("009", "transfer-sim-log.csv", "csv")


def check(run):
    return check_answer(run, EXPECTED)
