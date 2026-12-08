"""Use case 005 of pharma-distributor-flight-booking-v1: three days before travel with the Senior V.P.'s approval; the cheapest flight lands too early."""

from booking import check_answer, expected, trip

TRIP = trip("DEN", "SLC", "+3d", "10:00", True)
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
