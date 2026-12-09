"""Use case 001 of ipa-flight-policy: a Kenya Country Office manager on a domestic trip to Mombasa whose Assignment Supervisor, has not approved the request (the Country Director has)."""

from booking import check_answer, expected, trip

TRIP = trip("NBO", "MBA", "+37d>work-1d", ("+37d>work", "09:00"), unit="country", approvals=("country_director",))
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
