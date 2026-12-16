"""Use case 006 of simhash-state-dedup: the flight status page polled six times: every capture is one page state, some pairs only through a chain."""

from states import answer, check_answer

EXPECTED = answer("006")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
