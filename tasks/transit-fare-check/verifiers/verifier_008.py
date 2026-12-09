"""Use case 008 of transit-fare-check: a two-week Kestrel Ridge claim with a transfer at the limit and the weekly cap."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("008", "kestrel-ridge-fares.html", "kestrel-ridge-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
