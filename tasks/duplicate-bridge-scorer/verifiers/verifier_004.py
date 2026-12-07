"""Use case 004 of duplicate-bridge-scorer: the Tuesday export, board 3: East-West vulnerable and doubled down one to four."""

from scores import check_scores, from_export

EXPECTED = from_export("004", "riverside-2026-10-06.csv", 3)


def check(run):
    return check_scores(run, EXPECTED)
