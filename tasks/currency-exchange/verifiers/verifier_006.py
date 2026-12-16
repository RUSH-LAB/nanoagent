"""Use case 006 of currency-exchange: 3,750 Norwegian kroner in zloty on Easter Monday 2024, after Good Friday."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = '3750', 'NOK', 'PLN', '2024-04-01'
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
