"""Use case 010 of ipa-flight-policy: a trip to Lima approved by the supervisor and the Global Team Director, charged to a foundation grant whose program officer must approve travel first and has not."""

from booking import check_answer, expected, trip

TRIP = trip("IAD", "LIM", "+33d>work-1d", ("+33d>work", "10:00"), approvals=("supervisor", "global_director"), sponsor_required=True)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
