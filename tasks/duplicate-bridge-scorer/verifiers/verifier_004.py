"""Use case 004 of duplicate-bridge-scorer: the Tuesday export, board 3: East-West vulnerable, 4 hearts doubled at several tables and a doubled save in 4 spades."""

from scores import check_scores, from_export

EXPECTED = from_export("004", "riverside-2026-10-06.csv", 3)


def check(run):
    return check_scores(run, EXPECTED)
