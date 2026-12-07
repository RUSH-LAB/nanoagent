"""Use case 005 of thrift-markdown: orange tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("005", today, "orange")


def check(run):
    return check_prices(run, EXPECTED)
