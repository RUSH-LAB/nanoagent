"""Use case 008 of energy-corporate-flight-booking: an accompanied traveller who still keeps the house at home, and so has a duplicate housing obligation, but gets no home visits."""

from booking import check_answer, expected, visit

TRIP = visit("MAF", "CLT", "-50d", "+130d", "ACCOMPANIED", True, None, True, 1300, "+25d", "+28d")
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
