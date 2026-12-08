"""Use case 002 of shipping-company-flight-booking: an international trip of exactly six hours in the air, too short for business; the cheapest option is a charter."""

from booking import check_answer, expected, trip

TRIP = trip(True, "MIA", "BOG", True, False, "+9d>work", True)
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
