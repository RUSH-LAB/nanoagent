"""Use case 005 of blackbaud-flight-policy: a trip to a country with a State Department warning, not a prohibited one, approved by the Vice President: the CEO is asked only for prohibited countries, so the cheapest nonrefundable coach fare with seats is booked."""

from booking import check_answer, expected, trip

TRIP = trip("AUS", "MEX", "+26d>work", international=True, warning=True, approvals=("vp_trip",))
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
