"""Use case 002 of duplicate-bridge-scorer: the next session's export, board 21: past 16, the rotation starts again."""

from scores import check_scores, from_export

EXPECTED = from_export("002", "riverside-2026-10-13.csv", 21)


def check(run):
    return check_scores(run, EXPECTED)
