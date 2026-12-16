"""Use case 009 of marketing-flight-booking: a destination rated 4, which the policy does not stop; the cheapest fare is a web fare."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "LOS", "+21d>work", "21:00", long_haul_region=True, destination_rating=4)
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
