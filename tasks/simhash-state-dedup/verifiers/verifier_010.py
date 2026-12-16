"""Use case 010 of simhash-state-dedup: captures named visit-7 to visit-12: ids are ordered as plain text, so visit-10 comes before visit-7."""

from states import answer, check_answer

EXPECTED = answer("010")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
