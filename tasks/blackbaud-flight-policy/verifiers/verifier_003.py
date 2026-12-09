"""Use case 003 of blackbaud-flight-policy: business to Honolulu with the Vice President's approval, but the trip is domestic, so coach regardless of flight time."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "HNL", "+29d>work", wants_business=True, approvals=("vp_business",))
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
