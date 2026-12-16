"""Use case 005 of nebraska-flight-policy: a professor's husband coming along to her conference: companion expenses are not paid."""

from booking import check_answer, expected, trip

TRIP = trip("DEN", "ATL", "+32d>work", companion=True)
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
