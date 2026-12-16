"""Use case 006 of marketing-flight-booking: a Hawaii trip over six hours on a two-class plane, whose front cabin is sold as first class."""

from booking import check_answer, expected, trip

TRIP = trip("EWR", "HNL", "+22d>work", "09:00", long_haul_region=True, wants_business=True)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
