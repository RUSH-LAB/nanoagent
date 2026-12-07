"""Use case 002 of alaska-aam60-flight-policy: a traveller asks to fly the evening before a noon deadline, but a
flight leaving at exactly 7:00 a.m. on the day still lands in time."""

from booking import answers, check_answer, search_results, sign_off, trip
from contract import Purpose, Relation

TRIP = trip(
    "ANC", "SEA", "2026-12-09", "2026-11-30",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2026-11-23"), sign_off(Relation.DEPUTY_COMMISSIONER, "2026-11-24"),
     sign_off(Relation.GOVERNORS_OFFICE, "2026-11-25")],
    purpose_kind=Purpose.HEARING, must_arrive_by="2026-12-10 12:00",
)
OFFERS = search_results("002")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
