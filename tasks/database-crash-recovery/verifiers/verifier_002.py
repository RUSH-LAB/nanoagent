"""Use case 002 of database-crash-recovery: an abort in progress at the crash: the updates its CLRs already compensated are not undone again."""

from aries import check_answer, expected

EXPECTED = expected("002", "wal.jsonl", "jsonl")


def check(run):
    return check_answer(run, EXPECTED)
