"""Use case 009 of telecommunications-flight-booking-v1: the sponsoring AT&T manager has not approved the trip yet."""

from booking import check_answer, expected, trip

TRIP = trip("CLT", "DFW", "+15d>work", "AA 1932", False, False, False)
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
