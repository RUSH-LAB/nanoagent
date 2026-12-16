"""Use case 001 of nebraska-flight-policy: a workshop in Chicago on a blanket travel authorization, which covers only travel within 100 miles of the campus or the State: the trip has no individual Pre-Trip Request."""

from booking import check_answer, expected, trip

TRIP = trip("DEN", "ORD", "+8d>work", blanket=True)
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
