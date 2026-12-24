"""Use case 003 of simhash-state-dedup: a near-duplicate page state whose captures are all 7 or more away stays apart."""

from states import answer, check_answer

EXPECTED = answer("003")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
