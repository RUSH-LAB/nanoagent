"""Use case 008 of pharma-distributor-flight-booking-v1: arrival times local to Denver, two hours behind New York."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "DEN", "+9d>work", "11:00", False)
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
