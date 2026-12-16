"""Use case 002 of tamucc-flight-policy: a state-funded trip to Austin to testify on a state funding request without the President's prior approval, an approval for the destination."""

from booking import check_answer, expected, trip

TRIP = trip("Dallas", "Austin", "+22d>work", arrive_by=("+22d>work", "11:30"), austin_funding=True)
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
