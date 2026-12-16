"""Use case 006 of shipping-company-flight-booking: a nonstop of exactly six hours, not greater than six, so coach."""

from booking import check_answer, expected, trip

TRIP = trip(True, "MIA", "LIM", True, False, "+15d>work", True)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
