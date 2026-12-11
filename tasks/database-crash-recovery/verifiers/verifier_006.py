"""Use case 006 of database-crash-recovery: every transaction committed, one without its end record, so nothing is undone."""

from aries import check_answer, expected

EXPECTED = expected("006", "pset7-q3.txt", "homework")


def check(run):
    return check_answer(run, EXPECTED)
