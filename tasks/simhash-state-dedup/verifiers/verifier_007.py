"""Use case 007 of simhash-state-dedup: five settings tabs that share their layout: no two are within 6, so each is a state of its own."""

from states import answer, check_answer

EXPECTED = answer("007")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
