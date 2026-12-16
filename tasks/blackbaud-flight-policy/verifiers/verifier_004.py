"""Use case 004 of blackbaud-flight-policy: business to Bogota with the Vice President's approval, but every option is under 8 hours however it is counted, so the lowest economy fare."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "BOG", "+29d>work", international=True, warning=None, wants_business=True, approvals=("vp_trip", "vp_business"))
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
