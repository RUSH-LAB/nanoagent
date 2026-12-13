"""Use case 005 of database-crash-recovery: no checkpoint at all, and a transaction rolled back and ended before the crash is no loser."""

from aries import check_answer, expected

EXPECTED = expected("005", "recovery-q2-trace.csv", "csv")


def check(run):
    return check_answer(run, EXPECTED)
