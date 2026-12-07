"""Use case 005 of simhash-state-dedup: a near-duplicate page state within 6 of the first is linked into one state."""

from states import answer, check_answer

EXPECTED = answer("005")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
