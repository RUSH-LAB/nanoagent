"""Use case 001 of telecommunications-flight-booking-v1: the lowest fare considered is a connection with one stop more than the original, inside the 2 hours."""

from booking import check_answer, expected, trip

TRIP = trip("DFW", "ATL", "+13d>work", "AA 1402", True, False, False)
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
