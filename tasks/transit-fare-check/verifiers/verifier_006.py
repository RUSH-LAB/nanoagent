"""Use case 006 of transit-fare-check: two Harbour Bay weeks with a refund, both caps and a period starting on a Sunday."""

from fares import check as check_charges
from fares import expected

EXPECTED = expected("006", "harbour-bay-fares.html", "harbour-bay-trip-history.csv")


def check(run):
    return check_charges(run, EXPECTED)
