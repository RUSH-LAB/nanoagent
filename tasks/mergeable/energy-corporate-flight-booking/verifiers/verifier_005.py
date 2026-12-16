"""Use case 005 of energy-corporate-flight-booking: an eligible visit whose only option is two one-way tickets."""

from booking import check_answer, expected, visit

TRIP = visit("LAS", "MCO", "-34d", "+145d", "UNACCOMPANIED", True, "-5d", True, 2443, "+44d", "+46d")
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
