"""Use case 008 of ipa-flight-policy: a Kenya Country Office manager flying Nairobi to Washington for the Global Team's research week has her supervisor's and her Country Director's approval: the hosting Global Team director's is not required, and the cheapest fare lands after the week begins."""

from booking import check_answer, expected, trip

TRIP = trip("NBO", "IAD", None, ("+31d>mon>work", "09:00"), unit="country", approvals=("supervisor", "country_director"))
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
