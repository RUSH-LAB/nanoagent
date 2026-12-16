"""Use case 003 of tamucc-flight-policy: a federally funded trip to Mexico City: Fly America rules out the cheaper Aeromexico fares, so the cheapest US carrier's fare is booked."""

from booking import check_answer, expected, trip

TRIP = trip("Houston", "Mexico City", "+36d>work-1d", funding="federal", foreign=True, approvals=("concur", "foreign"))
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
