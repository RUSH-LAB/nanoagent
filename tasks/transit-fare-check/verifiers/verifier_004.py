"""Use case 004 of transit-fare-check: a first week on Valemont Metro that starts on a Sunday, with both caps."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("004", "valemont-metro-fares.html", "valemont-metro-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
