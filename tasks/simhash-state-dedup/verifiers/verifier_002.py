"""Use case 002 of simhash-state-dedup: two captures 7 or more apart are linked through a third."""

from states import answer, check_answer

EXPECTED = answer("002")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
