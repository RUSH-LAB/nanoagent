"""Use case 008 of currency-exchange: won in Canadian dollars on a working day."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = '2350000', 'KRW', 'CAD', '2023-05-09'
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
