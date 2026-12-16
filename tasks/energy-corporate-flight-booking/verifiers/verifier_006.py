"""Use case 006 of energy-corporate-flight-booking: an unaccompanied traveller exactly 400 miles from home, which the policy allows; the cheapest option is two one-ways."""

from booking import check_answer, expected, visit

TRIP = visit("ORD", "MSP", "-60d", "+120d", "UNACCOMPANIED", True, "-1d", True, 400, "+20d", "+23d")
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
