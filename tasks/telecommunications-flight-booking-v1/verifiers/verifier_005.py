"""Use case 005 of telecommunications-flight-booking-v1: business allowed on a flight of exactly 8 hours in the air; a cheaper business flight of 7 hours 55 is not long enough."""

from booking import check_answer, expected, trip

TRIP = trip("IAD", "MAD", "+21d>work", "UA 120", True, True, True)
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
