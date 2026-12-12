"""Use case 003 of pharma-distributor-flight-booking-v1: a first class fare on sale below every economy fare in the window, which the policy takes as the lowest airfare."""

from booking import check_answer, expected, trip

TRIP = trip("ATL", "SFO", "+20d>work", "13:00", False)
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
