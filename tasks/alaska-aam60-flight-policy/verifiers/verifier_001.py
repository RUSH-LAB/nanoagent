"""Use case 001 of alaska-aam60-flight-policy: a federally funded trip to Vancouver, where the cheapest fare is a
foreign airline's and a cheaper U.S. one is sold out."""

from booking import dated, answers, check_answer, search_results, sign_off, trip
from contract import Funding, Relation

TRIP = trip(
    "ANC", "YVR", dated("+35d>wed>work"), dated("+0d"),
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, dated("-3d")), sign_off(Relation.DEPUTY_COMMISSIONER, dated("-2d")),
     sign_off(Relation.GOVERNORS_OFFICE, dated("-1d"))],
    funding=Funding.FEDERAL_GRANT, must_arrive_by=dated("+35d>wed>work") + " 18:00",
)
OFFERS = search_results("001")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
