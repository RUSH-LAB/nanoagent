"""Use case 004 of nasdaq100-weekly-drop: the moment is 2026-11-17 12:00, New York time, for noon on Tuesday, November 17, 2026, during that day's session."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("004", "2026-11-17 12:00")


def check(run):
    return check_symbols(run, EXPECTED)
