"""Use case 009 of nebraska-flight-policy: Puerto Rico is a U.S. territory, so not International Travel, and the campus asks no extra approval for it: the cheapest economy fare with seats."""

from booking import check_answer, expected, trip

TRIP = trip("OMA", "SJU", "+45d>work", noncontinental=True, campus_extra="none required")
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
