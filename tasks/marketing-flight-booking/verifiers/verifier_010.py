"""Use case 010 of marketing-flight-booking: 21 employees on one flight, over the policy's 20, all from one operating company, though no department sends more than a few."""

from booking import check_answer, expected, trip

TRIP = trip("ORD", "MCO", "+28d>work", "08:00", travellers=21, division=(6, 60))
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
