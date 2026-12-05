"""Use case 005 of nasdaq100-weekly-drop: the moment is 2026-07-06 07:00, New York time, as its prompt says."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("005", "2026-07-06 07:00")


def check(run):
    return check_symbols(run, EXPECTED)
