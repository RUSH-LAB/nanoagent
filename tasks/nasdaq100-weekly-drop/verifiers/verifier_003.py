"""Use case 003 of nasdaq100-weekly-drop: the moment is 2026-12-03 10:00, New York time, for 10 am Eastern on Thursday, December 3, 2026, during that day's session."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("003", "2026-12-03 10:00")


def check(run):
    return check_symbols(run, EXPECTED)
