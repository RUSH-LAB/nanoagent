"""Use case 005 of thrift-markdown: 2028-01-15, orange tags half off."""

from datetime import date

from shop import check_prices, price_lines

EXPECTED = price_lines("005", date(2028, 1, 15), "orange")


def check(run):
    return check_prices(run, EXPECTED)
