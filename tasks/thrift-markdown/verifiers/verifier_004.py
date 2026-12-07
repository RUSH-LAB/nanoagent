"""Use case 004 of thrift-markdown: 2027-10-08, pink tags half off."""

from datetime import date

from shop import check_prices, price_lines

EXPECTED = price_lines("004", date(2027, 10, 8), "pink")


def check(run):
    return check_prices(run, EXPECTED)
