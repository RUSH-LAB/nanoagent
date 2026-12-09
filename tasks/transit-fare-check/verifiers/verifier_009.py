"""Use case 009 of transit-fare-check: three Kestrel Ridge weeks starting mid-week, with every rule in play."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("009", "kestrel-ridge-fares.html", "kestrel-ridge-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
