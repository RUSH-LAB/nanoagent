"""Use case 001 of thrift-markdown: blue tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("001", today, "blue")


def check(run):
    return check_prices(run, EXPECTED)
