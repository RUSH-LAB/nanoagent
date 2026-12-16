"""Use case 007 of currency-exchange: Icelandic kronur in 2012, while the ECB had suspended its rate."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = '85000', 'ISK', 'EUR', '2012-08-15'
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
