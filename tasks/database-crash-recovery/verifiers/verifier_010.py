"""Use case 010 of database-crash-recovery: nothing is dirty after analysis, so nothing is redone, but a loser's updates before the checkpoint are undone."""

from aries import check_answer, expected

EXPECTED = expected("010", "logdump.txt", "dump")


def check(run):
    return check_answer(run, EXPECTED)
