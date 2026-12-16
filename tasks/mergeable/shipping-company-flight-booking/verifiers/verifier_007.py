"""Use case 007 of shipping-company-flight-booking: business allowed but none on sale, so coach."""

from booking import check_answer, expected, trip

TRIP = trip(True, "EWR", "GRU", True, False, "+20d>work", True)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
