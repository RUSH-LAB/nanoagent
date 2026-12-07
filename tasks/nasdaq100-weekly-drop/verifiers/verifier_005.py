"""Use case 005 of nasdaq100-weekly-drop: the moment is 2026-10-28 08:00, New York time, for Wednesday, October 28, 2026, before the bell: any moment from midnight to the 9:30 open gives the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("005", "2026-10-28 08:00")


def check(run):
    return check_symbols(run, EXPECTED)
