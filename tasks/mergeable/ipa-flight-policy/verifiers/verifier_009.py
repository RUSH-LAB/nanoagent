"""Use case 009 of ipa-flight-policy: an NSF-funded trip from Washington to Paris: Fly America allows an EU carrier between the U.S. and an EU Member State under the US-EU Open Skies Agreement, so the cheapest Air France nonstop, not United."""

from booking import check_answer, expected, trip

TRIP = trip("IAD", "CDG", "+26d>work-2d", ("+26d>work", "09:30"), approvals=("supervisor", "global_director"),
            depart=("17:00", "24:00"), federal=True)
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
