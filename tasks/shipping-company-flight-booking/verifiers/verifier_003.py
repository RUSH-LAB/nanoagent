"""Use case 003 of shipping-company-flight-booking: a domestic trip, always coach, whoever asks for better; first class is never reimbursed."""

from booking import check_answer, expected, trip

TRIP = trip(True, "ORD", "LAX", False, False, "+7d>work", True)
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
