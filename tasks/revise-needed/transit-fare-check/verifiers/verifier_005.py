"""Use case 005 of transit-fare-check: two irregular weeks on Harbour Bay, with transfers at the limit and a capped day."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("005", "harbour-bay-fares.html", "harbour-bay-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
