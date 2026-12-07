"""Use case 005 of duplicate-bridge-scorer: the Tuesday export, board 5: North-South vulnerable, doubled and redoubled overtricks and a doubled 3 diamonds."""

from scores import check_scores, from_export

EXPECTED = from_export("005", "riverside-2026-10-06.csv", 5)


def check(run):
    return check_scores(run, EXPECTED)
