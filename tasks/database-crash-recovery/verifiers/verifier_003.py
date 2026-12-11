"""Use case 003 of database-crash-recovery: the crash came during a checkpoint, so analysis starts from the earlier complete one."""

from aries import check_answer, expected

EXPECTED = expected("003", "practice-midterm-2-problem-4.txt", "homework")


def check(run):
    return check_answer(run, EXPECTED)
