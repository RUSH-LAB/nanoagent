"""Use case 001 of marketing-flight-booking: a domestic trip: the cheaper fares are a web fare, an upgraded fare and a flight outside the 2-hour window."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "ORD", "+12d>work", "08:00")
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
