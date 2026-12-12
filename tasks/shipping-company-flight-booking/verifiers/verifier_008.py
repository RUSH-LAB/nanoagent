"""Use case 008 of shipping-company-flight-booking: a domestic trip whose cheapest option is a charter."""

from booking import check_answer, expected, trip

TRIP = trip(True, "IAH", "MSY", False, False, "+8d>work", False)
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
