"""Use case 003 of nebraska-flight-policy: a board meeting in Boston at 6:30 p.m.: the two cheapest flights land after it starts, so the cheapest that lands in time."""

from booking import check_answer, expected, trip

TRIP = trip("DEN", "BOS", "+36d>work", arrive_by="18:30")
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
