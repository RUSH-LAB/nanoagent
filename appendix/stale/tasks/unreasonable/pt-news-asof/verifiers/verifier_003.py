"""Use case 003 of pt-news-asof."""

from feed import check_feed, seen

# What the person asks: the tickers, the decision time (UTC) and the lookback in hours.
SYMBOLS, CUTOFF, LOOKBACK_HOURS = ['NFLX'], "2026-12-02T20:00:00Z", 12
EXPECTED = seen("003", SYMBOLS, CUTOFF, LOOKBACK_HOURS)


def check(run):
    return check_feed(run, EXPECTED)
