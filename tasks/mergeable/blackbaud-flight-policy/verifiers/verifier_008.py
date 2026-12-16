"""Use case 008 of blackbaud-flight-policy: international travel over 8 hours only as connecting segments combined, with the Vice President's prior approval of business class, so the cheapest available business fare."""

from booking import check_answer, expected, trip

TRIP = trip("CHS", "LHR", "+33d>work", international=True, warning=None, wants_business=True,
            approvals=("vp_trip", "vp_business"))
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
