"""Use case 007 of database-crash-recovery: three checkpoints, the last counts, with a loser whose records all come before it."""

from aries import check_answer, expected

EXPECTED = expected("007", "logdump.txt", "dump")


def check(run):
    return check_answer(run, EXPECTED)
