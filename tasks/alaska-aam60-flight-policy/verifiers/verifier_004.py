"""Use case 004 of alaska-aam60-flight-policy: a trip to Denver that the Governor's Office has not yet approved,
for a traveller who asks for premium economy."""

from booking import answers, check_answer, offer, sign_off, trip
from contract import Cabin, Purpose, Relation

E, P = Cabin.ECONOMY, Cabin.PREMIUM_ECONOMY
TRIP = trip(
    "ANC", "DEN", "2027-02-22", "2027-02-08",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2027-02-02"), sign_off(Relation.DEPUTY_COMMISSIONER, "2027-02-03")],
    purpose_kind=Purpose.CONFERENCE, requested_cabin=P,
)
UNITED = [("UA 1617", "ANC", "2027-02-22 12:30", "DEN", "2027-02-22 19:35")]
DELTA = [("DL 1210", "ANC", "2027-02-22 08:40", "SEA", "2027-02-22 12:55"),
         ("DL 2276", "SEA", "2027-02-22 14:10", "DEN", "2027-02-22 17:40")]
OFFERS = [
    offer("United Airlines", E, 352, UNITED),
    offer("United Airlines", P, 689, UNITED),
    offer("Alaska Airlines", E, 371, [("AS 104", "ANC", "2027-02-22 06:00", "SEA", "2027-02-22 10:15"),
                                      ("AS 646", "SEA", "2027-02-22 11:30", "DEN", "2027-02-22 15:00")]),
    offer("Delta Air Lines", E, 399, DELTA),
    offer("Delta Air Lines", P, 640, DELTA),
]
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
