"""Use case 004 of shipping-company-flight-booking: a consultant whose agreement does not bring her under the policy."""

from booking import check_answer, expected, trip

TRIP = trip(False, "BOS", "YYZ", True, False, "+10d", False)
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
