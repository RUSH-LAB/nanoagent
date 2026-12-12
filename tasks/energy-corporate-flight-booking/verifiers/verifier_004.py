"""Use case 004 of energy-corporate-flight-booking: an assignment of more than a year, which the up-to-12-months program does not cover."""

from booking import check_answer, expected, visit

TRIP = visit("PHX", "BOS", "-67d", "+330d", "UNACCOMPANIED", True, "-6d", True, 2754, "+21d", "+24d")
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
