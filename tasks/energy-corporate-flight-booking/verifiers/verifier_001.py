"""Use case 001 of energy-corporate-flight-booking: an unaccompanied traveller 21 days after the last visit; the cheapest options are two one-ways and a refundable fare."""

from booking import check_answer, expected, visit

TRIP = visit("IAH", "DEN", "-119d", "+153d", "UNACCOMPANIED", True, "-5d", True, 1035, "+16d", "+19d")
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
