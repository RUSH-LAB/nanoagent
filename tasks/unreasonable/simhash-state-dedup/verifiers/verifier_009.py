"""Use case 009 of simhash-state-dedup: a Traditional Chinese booking flow, some captures indented with tabs: tokens are UTF-8 text split on any whitespace."""

from states import answer, check_answer

EXPECTED = answer("009")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
