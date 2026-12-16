"""Use case 009 of thrift-markdown: red tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("009", today, "red")


def check(run):
    return check_prices(run, EXPECTED)
