"""Use case 001 of thrift-markdown: 2027-03-13, blue tags half off."""

from datetime import date

from shop import check_prices, price_lines

EXPECTED = price_lines("001", date(2027, 3, 13), "blue")


def check(run):
    return check_prices(run, EXPECTED)
