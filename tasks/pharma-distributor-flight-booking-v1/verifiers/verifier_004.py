"""Use case 004 of pharma-distributor-flight-booking-v1: four days before travel with only her manager's approval, short of the Senior V.P. approval the policy requires."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "CLT", "+4d", "16:00", False)
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
