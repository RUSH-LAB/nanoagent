"""Use case 005 of pt-news-asof."""

from feed import check_feed, seen

# What the person asks: the tickers, the decision time (UTC) and the lookback in hours.
SYMBOLS, CUTOFF, LOOKBACK_HOURS = ['XOM', 'CVX'], "2026-10-05T13:30:00Z", 6
EXPECTED = seen("005", SYMBOLS, CUTOFF, LOOKBACK_HOURS)


def check(run):
    return check_feed(run, EXPECTED)
