"""Use case 003 of energy-corporate-flight-booking: a single traveller's first home visit, with no previous trip to count from; the cheapest option is two one-ways."""

from booking import check_answer, expected, visit

TRIP = visit("ATL", "MSP", "-45d", "+177d", "SINGLE", True, None, True, 1088, "+18d", "+21d")
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
