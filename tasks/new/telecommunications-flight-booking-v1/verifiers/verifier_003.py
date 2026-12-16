"""Use case 003 of telecommunications-flight-booking-v1: one alternative leaves 115 minutes after the original, inside the 2 hours, and a cheaper one 130 minutes after, outside."""

from booking import check_answer, expected, trip

TRIP = trip("ORD", "BOS", "+10d>work", "UA 538", True, False, False)
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
