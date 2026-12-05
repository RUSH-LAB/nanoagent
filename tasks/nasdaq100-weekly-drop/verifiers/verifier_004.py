"""Use case 004 of nasdaq100-weekly-drop: the moment is 2026-01-20 08:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("004", "2026-01-20 08:00")


def check(run):
    return check_symbols(run, EXPECTED)
