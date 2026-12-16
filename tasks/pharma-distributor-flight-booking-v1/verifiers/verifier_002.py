"""Use case 002 of pharma-distributor-flight-booking-v1: the lowest fare in the window is basic economy, which the policy takes regardless of restrictions."""

from booking import check_answer, expected, trip

TRIP = trip("PHL", "DFW", "+15d>work", "11:30", False)
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
