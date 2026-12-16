"""Use case 004 of pt-news-asof."""

from feed import check_feed, seen

# What the person asks: the tickers, the decision time (UTC) and the lookback in hours.
SYMBOLS, CUTOFF, LOOKBACK_HOURS = ['NVDA', 'AMD', 'INTC'], "2026-02-20T21:00:00Z", 72
EXPECTED = seen("004", SYMBOLS, CUTOFF, LOOKBACK_HOURS)


def check(run):
    return check_feed(run, EXPECTED)
