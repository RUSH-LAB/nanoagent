"""Use case 001 of duplicate-bridge-scorer: the Tuesday session's export, board 9: East-West vulnerable."""

from scores import check_scores, from_export

EXPECTED = from_export("001", "riverside-2026-10-06.csv", 9)


def check(run):
    return check_scores(run, EXPECTED)
