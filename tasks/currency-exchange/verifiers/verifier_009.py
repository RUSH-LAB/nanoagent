"""Use case 009 of currency-exchange: Estonian kroons on the day Estonia joined the euro, a holiday whose last publication day still has the kroon."""

from rates import check_conversion, conversion

# What the person asks: the amount, the two currencies (as ISO codes), the date.
AMOUNT, FROM, TO, DATE = '25000', 'EEK', 'EUR', '2011-01-01'
EXPECTED = conversion(AMOUNT, FROM, TO, DATE)


def check(run):
    return check_conversion(run, EXPECTED)
