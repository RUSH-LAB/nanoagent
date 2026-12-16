"""Use case 009 of pharma-distributor-flight-booking-v1: the traveller prefers Delta, but the policy requires the lowest airfare whatever the carrier."""

from booking import check_answer, expected, trip

TRIP = trip("DTW", "BNA", "+18d>work", "17:00", False)
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
