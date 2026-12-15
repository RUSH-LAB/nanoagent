"""Use case 007 of duplicate-bridge-scorer: the next session's export, board 23: vulnerable grand and small slams, a doubled grand slam made and a doubled save four down."""

from scores import check_scores, from_export

EXPECTED = from_export("007", "riverside-2026-10-13.csv", 23)


def check(run):
    return check_scores(run, EXPECTED)
