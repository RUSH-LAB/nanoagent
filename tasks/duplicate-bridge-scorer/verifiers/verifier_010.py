"""Use case 010 of duplicate-bridge-scorer: a Howell session's export listed by N-S pair, board 6: only East-West vulnerable, a redoubled contract down two not vulnerable, and the tables out of order in the file."""

from scores import check_scores, from_export

EXPECTED = from_export("010", "hilltop-howell-2026-11-19.csv", 6)


def check(run):
    return check_scores(run, EXPECTED)
