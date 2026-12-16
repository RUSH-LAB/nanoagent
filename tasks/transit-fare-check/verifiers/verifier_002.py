"""Use case 002 of transit-fare-check: a Kestrel Ridge week with a refunded leg."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("002", "kestrel-ridge-fares.html", "kestrel-ridge-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
