"""Use case 001 of pharma-distributor-flight-booking-v1: a typical trip: the cheapest flights land hours before or after the requested arrival."""

from booking import check_answer, expected, trip

TRIP = trip("ORD", "MEM", "+12d>work", "14:00", False)
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
