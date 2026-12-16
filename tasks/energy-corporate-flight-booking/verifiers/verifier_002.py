"""Use case 002 of energy-corporate-flight-booking: a single traveller asking 13 days ahead of departure, under the 14-day advance purchase."""

from booking import check_answer, expected, visit

TRIP = visit("SEA", "ORD", "-83d", "+175d", "SINGLE", True, "-37d", True, 2059, "+13d", "+16d")
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
