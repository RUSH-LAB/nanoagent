"""Use case 004 of database-crash-recovery: an earlier restart crashed in its undo pass: its CLRs are redone and the updates they compensate are skipped."""

from aries import check_answer, expected

EXPECTED = expected("004", "logdump.txt", "dump")


def check(run):
    return check_answer(run, EXPECTED)
