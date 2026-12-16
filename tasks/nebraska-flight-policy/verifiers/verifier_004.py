"""Use case 004 of nebraska-flight-policy: the traveller wants to buy a cheaper fare he saw on the airline's site two days ago; the comparison is not from the same day, so the agency's cheapest available fare."""

from booking import check_answer, expected, trip

TRIP = trip("DEN", "SEA", "+10d>work", outside=(179, False))
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
