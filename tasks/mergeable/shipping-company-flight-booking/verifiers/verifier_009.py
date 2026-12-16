"""Use case 009 of shipping-company-flight-booking: nothing but a charter and first class on the day."""

from booking import check_answer, expected, trip

TRIP = trip(True, "BDL", "SAV", False, False, "+11d>work", False)
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
