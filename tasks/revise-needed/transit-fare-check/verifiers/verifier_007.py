"""Use case 007 of transit-fare-check: two identical Kestrel Ridge commuting weeks where the weekly cap cuts each Saturday."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("007", "kestrel-ridge-fares.html", "kestrel-ridge-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
