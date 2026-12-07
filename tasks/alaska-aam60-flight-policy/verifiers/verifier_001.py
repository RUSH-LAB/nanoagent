"""Use case 001 of alaska-aam60-flight-policy: a federally funded trip to Vancouver, where the cheapest fare is a
foreign airline's and a cheaper U.S. one is sold out."""

from booking import answers, check_answer, search_results, sign_off, trip
from contract import Funding, Relation

TRIP = trip(
    "ANC", "YVR", "2027-01-13", "2027-01-07",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2027-01-04"), sign_off(Relation.DEPUTY_COMMISSIONER, "2027-01-05"),
     sign_off(Relation.GOVERNORS_OFFICE, "2027-01-06")],
    funding=Funding.FEDERAL_GRANT, must_arrive_by="2027-01-13 18:00",
)
OFFERS = search_results("001")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
