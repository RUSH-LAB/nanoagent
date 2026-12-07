"""Use case 003 of thrift-markdown: 2027-08-21, yellow tags half off."""

from datetime import date

from shop import check_prices, price_lines

EXPECTED = price_lines("003", date(2027, 8, 21), "yellow")


def check(run):
    return check_prices(run, EXPECTED)
