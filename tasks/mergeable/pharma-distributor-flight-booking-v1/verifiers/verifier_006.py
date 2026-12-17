"""Use case 006 of pharma-distributor-flight-booking-v1: the lowest fare in the window is a connection, though she would prefer a nonstop."""

from booking import check_answer, expected, trip

TRIP = trip("MSP", "CMH", "+11d>work", "15:00", False)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
