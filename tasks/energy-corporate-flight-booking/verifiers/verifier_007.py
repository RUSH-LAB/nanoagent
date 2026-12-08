"""Use case 007 of energy-corporate-flight-booking: a single traveller 20 days after the last visit, too soon for one who is single though not for one whose family stayed home."""

from booking import check_answer, expected, visit

TRIP = visit("DEN", "TUL", "-100d", "+150d", "SINGLE", True, "-5d", True, 680, "+15d", "+18d")
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
