"""Use case 006 of blackbaud-flight-policy: a spouse joining an employee for his convenience, approved in advance by a Senior Vice President, is paid for, so the cheapest available economy fare is bought for her."""

from booking import check_answer, expected, trip

TRIP = trip("CHS", "DEN", "+26d>work", companion=True, approvals=("svp_companion",))
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
