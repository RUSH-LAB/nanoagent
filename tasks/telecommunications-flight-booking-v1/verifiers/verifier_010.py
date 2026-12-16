"""Use case 010 of telecommunications-flight-booking-v1: the original already has a stop, so an option with two stops adds only one and is considered."""

from booking import check_answer, expected, trip

TRIP = trip("ATL", "SAN", "+14d>work", "DL 1105", True, False, False)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
