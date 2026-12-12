"""Use case 005 of tamucc-flight-policy: recruiting out-of-state students on state funds, the only account the trip has, which state funds may not pay for."""

from booking import check_answer, expected, trip

TRIP = trip("Houston", "Chicago", "+23d>work-1d", recruiting="out-of-state")
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
