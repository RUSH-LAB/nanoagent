"""Use case 010 of transit-fare-check: three Valemont weeks with a refund and both caps, against a charge that left out the weekly cap."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("010", "valemont-metro-fares.html", "valemont-metro-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
