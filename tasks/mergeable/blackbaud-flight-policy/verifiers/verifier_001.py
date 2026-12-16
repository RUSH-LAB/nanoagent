"""Use case 001 of blackbaud-flight-policy: a domestic economy trip where the cheapest fare is refundable, so the cheapest nonrefundable one is bought."""

from booking import check_answer, expected, trip

TRIP = trip("ORD", "LAX", "+28d>work")
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
