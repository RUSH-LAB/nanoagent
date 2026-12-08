"""Use case 010 of marketing-flight-booking: 21 employees on one flight, over the policy's 20, though no division sends more than a few."""

from booking import check_answer, expected, trip

TRIP = trip("ORD", "MCO", "+28d>work", "08:00", travellers=21, division=(6, 120))
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
