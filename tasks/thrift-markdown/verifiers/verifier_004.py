"""Use case 004 of thrift-markdown: pink tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("004", today, "pink")


def check(run):
    return check_prices(run, EXPECTED)
