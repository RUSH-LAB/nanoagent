"""Use case 008 of database-crash-recovery: a long log with records between a checkpoint's begin and end, an abort in progress and four losers."""

from aries import check_answer, expected

EXPECTED = expected("008", "wal.jsonl", "jsonl")


def check(run):
    return check_answer(run, EXPECTED)
