"""Use case 008 of marketing-flight-booking: a destination rated 5 without the Crisis Management vice president's approval."""

from booking import check_answer, expected, trip

TRIP = trip("MIA", "PAP", "+19d>work", "11:00", destination_rating=5)
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
