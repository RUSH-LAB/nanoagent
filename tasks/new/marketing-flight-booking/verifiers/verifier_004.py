"""Use case 004 of marketing-flight-booking: Mexico is coach whatever the flight time."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "CUN", "+20d>work", "09:00", wants_business=True)
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
