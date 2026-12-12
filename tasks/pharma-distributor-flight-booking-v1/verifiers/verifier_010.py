"""Use case 010 of pharma-distributor-flight-booking-v1: the lowest fare in the window lands after midnight, 80 minutes after the requested arrival."""

from booking import check_answer, expected, trip

TRIP = trip("SFO", "LAS", "+16d>work", "23:00", False)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
