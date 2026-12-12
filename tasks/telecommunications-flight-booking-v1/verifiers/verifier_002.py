"""Use case 002 of telecommunications-flight-booking-v1: the cheapest option adds two stops to a nonstop original, one more than the policy considers."""

from booking import check_answer, expected, trip

TRIP = trip("SEA", "DFW", "+16d>work", "AS 652", True, False, False)
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
