"""Use case 002 of thrift-markdown: 2027-05-04, green tags half off."""

from datetime import date

from shop import check_prices, price_lines

EXPECTED = price_lines("002", date(2027, 5, 4), "green")


def check(run):
    return check_prices(run, EXPECTED)
