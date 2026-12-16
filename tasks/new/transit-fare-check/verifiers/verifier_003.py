"""Use case 003 of transit-fare-check: a Kestrel Ridge commuter's regular week, with chained transfers and a leg just past the transfer limit."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("003", "kestrel-ridge-fares.html", "kestrel-ridge-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
