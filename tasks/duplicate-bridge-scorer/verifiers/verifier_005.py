"""Use case 005 of duplicate-bridge-scorer: the Tuesday export, board 6: every table the same result."""

from scores import check_scores, from_export

EXPECTED = from_export("005", "riverside-2026-10-06.csv", 6)


def check(run):
    return check_scores(run, EXPECTED)
