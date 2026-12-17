"""Use case 004 of telecommunications-flight-booking-v1: a cheaper option leaves within the 2 hours but lands more than 2 hours after the original."""

from booking import check_answer, expected, trip

TRIP = trip("PHX", "SEA", "+17d>work", "UA 1120", True, False, False)
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
