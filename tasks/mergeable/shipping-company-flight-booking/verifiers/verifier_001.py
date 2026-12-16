"""Use case 001 of shipping-company-flight-booking: a transatlantic trip under six hours, where business is allowed whatever the duration."""

from booking import check_answer, expected, trip

TRIP = trip(True, "JFK", "KEF", True, True, "+14d>work", True)
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
