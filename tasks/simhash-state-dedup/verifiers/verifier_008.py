"""Use case 008 of simhash-state-dedup: search results with 4 to 10 identical-shaped rows: every repeated token counts, and a zero sum leaves a bit unset."""

from states import answer, check_answer

EXPECTED = answer("008")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
