"""Use case 001 of nasdaq100-weekly-drop: the moment is 2026-10-17 09:00, New York time, for the week ending Friday, October 16, 2026: any moment from that Friday's close to Monday's open gives the same answer."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("001", "2026-10-17 09:00")


def check(run):
    return check_symbols(run, EXPECTED)
