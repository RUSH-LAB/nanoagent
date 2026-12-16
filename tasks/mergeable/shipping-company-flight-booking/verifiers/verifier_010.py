"""Use case 010 of shipping-company-flight-booking: a covered contractor on a transatlantic trip; the cheapest business option connects in Reykjavik."""

from booking import check_answer, expected, trip

TRIP = trip(True, "EWR", "AMS", True, True, "+18d>work", True)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
