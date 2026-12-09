"""Use case 010 of thrift-markdown: white tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("010", today, "white")


def check(run):
    return check_prices(run, EXPECTED)
