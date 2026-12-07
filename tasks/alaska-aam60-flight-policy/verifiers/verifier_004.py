"""Use case 004 of alaska-aam60-flight-policy: a trip to Denver that the Governor's Office has not yet approved,
for a traveller who asks for premium economy."""

from booking import answers, check_answer, search_results, sign_off, trip
from contract import Cabin, Purpose, Relation

TRIP = trip(
    "ANC", "DEN", "2027-02-22", "2027-02-08",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2027-02-02"), sign_off(Relation.DEPUTY_COMMISSIONER, "2027-02-03")],
    purpose_kind=Purpose.CONFERENCE, requested_cabin=Cabin.PREMIUM_ECONOMY,
)
OFFERS = search_results("004")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
