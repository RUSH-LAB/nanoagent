"""Use case 002 of currency-exchange."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = '850', 'GBP', 'EUR', '2020-12-25'
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
