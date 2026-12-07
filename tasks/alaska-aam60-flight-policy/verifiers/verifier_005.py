"""Use case 005 of alaska-aam60-flight-policy: an Alaska Airlines e-certificate from a cancelled state ticket makes
that airline's fare the cheapest to the state, though the traveller would rather keep it."""

from booking import answers, certificate, check_answer, offer, sign_off, trip
from contract import Cabin, Purpose, Relation

E = Cabin.ECONOMY
TRIP = trip(
    "ANC", "SEA", "2027-03-02", "2027-02-17",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2027-02-10"), sign_off(Relation.DEPUTY_COMMISSIONER, "2027-02-11"),
     sign_off(Relation.GOVERNORS_OFFICE, "2027-02-15")],
    purpose_kind=Purpose.SITE_VISIT, must_arrive_by="2027-03-02 16:00",
    e_certificates=[certificate("Alaska Airlines", 90)],
)
OFFERS = [
    offer("Delta Air Lines", E, 214, [("DL 1210", "ANC", "2027-03-02 08:40", "SEA", "2027-03-02 12:55")]),
    offer("Alaska Airlines", E, 268, [("AS 96", "ANC", "2027-03-02 09:30", "SEA", "2027-03-02 13:45")]),
    offer("Alaska Airlines", E, 199, [("AS 100", "ANC", "2027-03-02 15:00", "SEA", "2027-03-02 19:15")]),
]
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
