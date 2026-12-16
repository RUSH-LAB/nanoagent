"""Use case 006 of ipa-flight-policy: a Global Team researcher flying New York to Manila asks for a night in Seoul on the way: the cheapest overnight itinerary lays over more than 24 hours, so the cheapest one whose layover is a permitted rest period."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "MNL", None, ("+24d>mon>work", "09:00"), approvals=("supervisor", "global_director"), rest_stop=True)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
