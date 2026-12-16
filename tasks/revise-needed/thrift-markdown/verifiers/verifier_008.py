"""Use case 008 of thrift-markdown: yellow tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("008", today, "yellow")


def check(run):
    return check_prices(run, EXPECTED)
