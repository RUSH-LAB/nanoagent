"""Use case 006 of thrift-markdown: purple tags half off, priced on the run's date."""

from rundate import today
from shop import check_prices, price_lines

EXPECTED = price_lines("006", today, "purple")


def check(run):
    return check_prices(run, EXPECTED)
