"""Use case 003 of ipa-flight-policy: a USAID-funded trip from New York to London: the cheaper British carriers are not U.S.-flag and the UK is no EU Member State, so Fly America leaves the cheapest U.S. carrier."""

from booking import check_answer, expected, trip

TRIP = trip("JFK", "LHR", "+12d>work-1d", ("+12d>work", "13:00"), depart=("17:00", "24:00"), federal=True, usaid=True,
            agreement_officer="not needed")
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
