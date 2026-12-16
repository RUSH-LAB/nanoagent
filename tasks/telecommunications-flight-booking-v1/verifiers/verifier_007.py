"""Use case 007 of telecommunications-flight-booking-v1: business approved for a long trip, but no single flight reaches 8 hours in the air, so coach."""

from booking import check_answer, expected, trip

TRIP = trip("DFW", "HNL", "+24d>work", "AA 2240", True, True, True)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
