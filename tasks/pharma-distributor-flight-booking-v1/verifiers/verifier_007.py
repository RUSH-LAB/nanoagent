"""Use case 007 of pharma-distributor-flight-booking-v1: one flight lands 85 minutes early, inside the window, and a cheaper one 95 minutes late, outside it."""

from booking import check_answer, expected, trip

TRIP = trip("LAX", "PHX", "+14d>work", "12:00", False)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
