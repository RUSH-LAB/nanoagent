"""Use case 009 of energy-corporate-flight-booking: two reasons at once: nine days before departure, and the manager has not approved yet."""

from booking import check_answer, expected, visit

TRIP = visit("PIT", "SAN", "-70d", "+110d", "UNACCOMPANIED", True, "-25d", False, 2400, "+9d", "+12d")
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
