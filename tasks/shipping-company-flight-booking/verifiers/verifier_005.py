"""Use case 005 of shipping-company-flight-booking: a contractor the policy covers, on a long international trip; the cheapest business option is a connection."""

from booking import check_answer, expected, trip

TRIP = trip(True, "SEA", "NRT", True, False, "+12d>work", True)
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
