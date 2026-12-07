"""Use case 001 of simhash-state-dedup: a pair of captures exactly 6 apart is linked."""

from states import answer, check_answer

EXPECTED = answer("001")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
