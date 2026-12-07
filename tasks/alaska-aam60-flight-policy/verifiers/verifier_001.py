"""Use case 001 of alaska-aam60-flight-policy: a federally funded trip to Vancouver, where the cheapest fare is a
foreign airline's and a cheaper U.S. one is sold out."""

from booking import answers, check_answer, offer, sign_off, trip
from contract import Cabin, Funding, Relation

E = Cabin.ECONOMY
TRIP = trip(
    "ANC", "YVR", "2027-01-13", "2027-01-07",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2027-01-04"), sign_off(Relation.DEPUTY_COMMISSIONER, "2027-01-05"),
     sign_off(Relation.GOVERNORS_OFFICE, "2027-01-06")],
    funding=Funding.FEDERAL_GRANT, must_arrive_by="2027-01-13 18:00",
)
OFFERS = [
    offer("Air Canada", E, 232, [("AC 576", "ANC", "2027-01-13 10:05", "YVR", "2027-01-13 14:05")]),
    offer("Alaska Airlines", E, 259, [("AS 94", "ANC", "2027-01-13 06:00", "SEA", "2027-01-13 10:15"),
                                      ("AS 2310", "SEA", "2027-01-13 11:30", "YVR", "2027-01-13 12:15")]),
    offer("Delta Air Lines", E, 244, [("DL 1210", "ANC", "2027-01-13 08:40", "SEA", "2027-01-13 12:55"),
                                      ("DL 4890", "SEA", "2027-01-13 14:20", "YVR", "2027-01-13 15:05")], seats=False),
    offer("Alaska Airlines", E, 236, [("AS 88", "ANC", "2027-01-13 13:00", "SEA", "2027-01-13 17:15"),
                                      ("AS 2312", "SEA", "2027-01-13 19:05", "YVR", "2027-01-13 19:50")]),
]
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
