"""Use case 006 of duplicate-bridge-scorer: the Tuesday export, board 7: both vulnerable, two tables passed out (a score of 0 that is matchpointed) and table 4 did not play it."""

from scores import check_scores, from_export

EXPECTED = from_export("006", "riverside-2026-10-06.csv", 7)


def check(run):
    return check_scores(run, EXPECTED)
