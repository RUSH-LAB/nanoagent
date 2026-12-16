"""Use case 009 of blackbaud-flight-policy: a domestic medical exception approved by both the travel department and the Vice President, so the cheapest available business fare instead of coach."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "SFO", "+22d>work", wants_business=True, medical=True, approvals=("medical",))
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
