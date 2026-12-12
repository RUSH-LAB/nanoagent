"""Use case 006 of telecommunications-flight-booking-v1: a flight long enough for business, but the manager has not pre-approved it, so coach."""

from booking import check_answer, expected, trip

TRIP = trip("DFW", "LHR", "+19d>work", "AA 50", True, True, False)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
