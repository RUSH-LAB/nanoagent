"""Use case 005 of marketing-flight-booking: an inter-continental trip of about seven hours in business; the cheapest business seat is a web fare."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "LHR", "+25d>work", "19:00", long_haul_region=True, wants_business=True)
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
