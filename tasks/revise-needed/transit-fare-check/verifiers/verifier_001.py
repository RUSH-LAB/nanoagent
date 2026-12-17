"""Use case 001 of transit-fare-check: a Harbour Bay commuter's first week, with a day over the daily cap."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("001", "harbour-bay-fares.html", "harbour-bay-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
