"""Use case 008 of telecommunications-flight-booking-v1: a first class fare below every coach fare, which the policy never reimburses."""

from booking import check_answer, expected, trip

TRIP = trip("LAS", "ORD", "+12d>work", "UA 1810", True, False, False)
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
