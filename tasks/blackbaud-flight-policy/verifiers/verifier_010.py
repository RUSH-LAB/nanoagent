"""Use case 010 of blackbaud-flight-policy: a domestic traveller asks for an upgradeable fare to upgrade on his own miles, but upgradeable fares are not booked and loyalty may not add cost, so the cheapest economy fare."""

from booking import check_answer, expected, trip

TRIP = trip("AUS", "IND", "+19d>work", wants_upgradeable=True)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
