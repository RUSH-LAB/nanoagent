"""Use case 002 of nasdaq100-weekly-drop: the moment is 2026-11-27 14:00, New York time, for 2 pm New York time on Friday, November 27, 2026, after that day's 1:00 p.m. early close."""

from weekly_drop import check as check_symbols
from weekly_drop import weekly_drops

EXPECTED = weekly_drops("002", "2026-11-27 14:00")


def check(run):
    return check_symbols(run, EXPECTED)
