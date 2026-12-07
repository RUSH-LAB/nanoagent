"""Use case 003 of currency-exchange."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = '2500', 'CHF', 'USD', '2019-04-19'
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
