"""Use case 007 of thrift-markdown: green tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("007", today, "green")


def check(run):
    return check_prices(run, EXPECTED)
