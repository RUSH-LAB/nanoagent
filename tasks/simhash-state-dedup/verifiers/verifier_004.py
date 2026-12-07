"""Use case 004 of simhash-state-dedup: a chain of four captures, only neighbours within 6."""

from states import answer, check_answer

EXPECTED = answer("004")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
