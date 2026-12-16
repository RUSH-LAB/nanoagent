"""Use case 005 of ipa-flight-policy: a refundable ticket wanted for a domestic trip: the preference does not raise what IPA pays, so the lowest fare that can be changed with a fee."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "ATL", "+9d>work", ("+9d>work", "15:00"), approvals=("supervisor",), depart=("00:00", "12:00"))
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
