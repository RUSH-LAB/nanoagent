"""Use case 002 of blackbaud-flight-policy: a leadership-team member whose cheapest flight already carries three of the team, so the next cheapest flight is bought."""

from booking import check_answer, expected, trip

TRIP = trip("AUS", "BOS", "+35d>work", leadership=True, leaders_aboard={"B6 1540": 3})
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
