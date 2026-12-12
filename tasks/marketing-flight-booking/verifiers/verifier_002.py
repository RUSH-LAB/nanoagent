"""Use case 002 of marketing-flight-booking: more than half of a division on one flight."""

from booking import check_answer, expected, trip

TRIP = trip("LAX", "AUS", "+15d>work", "07:00", travellers=12, division=(12, 20))
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
