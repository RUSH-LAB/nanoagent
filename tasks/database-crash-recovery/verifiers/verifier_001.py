"""Use case 001 of database-crash-recovery: a committed transaction with no end record is no loser, and redo starts before the checkpoint."""

from aries import check_answer, expected

EXPECTED = expected("001", "logdump.txt", "dump")


def check(run):
    return check_answer(run, EXPECTED)
