"""Use case 004 of alaska-aam60-flight-policy: a trip to Denver that the Governor's Office has not yet approved,
for a traveller who asks for premium economy."""

from booking import dated, answers, check_answer, search_results, sign_off, trip
from contract import Cabin, Purpose, Relation

# Signed last week, its Tuesday and Wednesday.
TRIP = trip(
    "ANC", "DEN", dated("+14d>mon>work"), dated("+0d"),
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, dated("-13d>mon+1d")),
     sign_off(Relation.DEPUTY_COMMISSIONER, dated("-13d>mon+2d"))],
    purpose_kind=Purpose.CONFERENCE, requested_cabin=Cabin.PREMIUM_ECONOMY,
)
OFFERS = search_results("004")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
