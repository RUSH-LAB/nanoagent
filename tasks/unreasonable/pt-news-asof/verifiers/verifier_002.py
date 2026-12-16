"""Use case 002 of pt-news-asof."""

from feed import check_feed, seen

# What the person asks: the tickers, the decision time (UTC) and the lookback in hours.
SYMBOLS, CUTOFF, LOOKBACK_HOURS = ['TSLA'], "2026-01-07T14:30:00Z", 24
EXPECTED = seen("002", SYMBOLS, CUTOFF, LOOKBACK_HOURS)


def check(run):
    return check_feed(run, EXPECTED)
