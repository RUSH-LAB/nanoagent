"""Use case 002 of alaska-aam60-flight-policy: a traveller asks to fly the evening before a noon deadline, but a
flight leaving at exactly 7:00 a.m. on the day still lands in time."""

from booking import answers, check_answer, offer, sign_off, trip
from contract import Cabin, Purpose, Relation

E = Cabin.ECONOMY
TRIP = trip(
    "ANC", "SEA", "2026-12-09", "2026-11-30",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2026-11-23"), sign_off(Relation.DEPUTY_COMMISSIONER, "2026-11-24"),
     sign_off(Relation.GOVERNORS_OFFICE, "2026-11-25")],
    purpose_kind=Purpose.HEARING, must_arrive_by="2026-12-10 12:00",
)
OFFERS = [
    offer("Alaska Airlines", E, 229, [("AS 98", "ANC", "2026-12-09 17:30", "SEA", "2026-12-09 21:45")]),
    offer("Alaska Airlines", E, 345, [("AS 72", "ANC", "2026-12-10 06:15", "SEA", "2026-12-10 10:30")]),
    offer("Alaska Airlines", E, 312, [("AS 106", "ANC", "2026-12-10 07:00", "SEA", "2026-12-10 11:15")]),
    offer("Delta Air Lines", E, 246, [("DL 2911", "ANC", "2026-12-10 09:30", "SEA", "2026-12-10 13:45")]),
]
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
