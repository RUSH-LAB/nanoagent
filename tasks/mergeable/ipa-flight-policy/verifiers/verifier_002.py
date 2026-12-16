"""Use case 002 of ipa-flight-policy: Washington to Chicago for a 3 p.m. meeting: the cheapest nonstop is sold out and the cheaper connection through Newark lands after the meeting has begun, so the cheapest nonstop with seats is the answer under every reading of the most direct route."""

from booking import check_answer, expected, trip

TRIP = trip("DCA", "ORD", "+8d>work", ("+8d>work", "15:00"), approvals=("supervisor",), depart=("00:00", "12:00"))
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
