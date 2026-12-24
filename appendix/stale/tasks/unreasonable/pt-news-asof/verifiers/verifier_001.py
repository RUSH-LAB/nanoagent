"""Use case 001 of pt-news-asof."""

from feed import check_feed, seen

# What the person asks: the tickers, the decision time (UTC) and the lookback in hours.
SYMBOLS, CUTOFF, LOOKBACK_HOURS = ['JPM', 'BAC'], "2026-11-18T16:00:00Z", 48
EXPECTED = seen("001", SYMBOLS, CUTOFF, LOOKBACK_HOURS)


def check(run):
    return check_feed(run, EXPECTED)
