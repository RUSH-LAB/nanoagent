"""Use case 003 of marketing-flight-booking: exactly half of a manager's direct reports, which the policy allows."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "ATL", "+18d>work", "10:00", travellers=6, division=(6, 45), reports=(5, 10))
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
