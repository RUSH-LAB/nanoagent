"""Use case 006 of nebraska-flight-policy: an ADA accommodation plan on file, described to the Travel Office, calls for nonstop flights: the cheapest connections do not fly it, and first class on the nonstop is over the coach rate, so the cheapest nonstop economy fare with seats."""

from booking import check_answer, expected, trip

TRIP = trip("OMA", "ATL", "+26d>work-1d", nonstop=True)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
