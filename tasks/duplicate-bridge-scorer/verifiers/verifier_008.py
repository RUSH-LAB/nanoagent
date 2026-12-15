"""Use case 008 of duplicate-bridge-scorer: the next session's export, board 22: 3 diamonds doubled is game (a trick score of 120), 2 diamonds doubled is not (80)."""

from scores import check_scores, from_export

EXPECTED = from_export("008", "riverside-2026-10-13.csv", 22)


def check(run):
    return check_scores(run, EXPECTED)
