"""Use case 002 of alaska-aam60-flight-policy: a traveller asks to fly the evening before a noon deadline, but a
flight leaving at exactly 7:00 a.m. on the day still lands in time."""

from booking import dated, answers, check_answer, search_results, sign_off, trip
from contract import Purpose, Relation

# The approvals came through last week: its Monday, Tuesday and Wednesday.
TRIP = trip(
    "ANC", "SEA", dated("+21d>thu>work-1d"), dated("+0d"),
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, dated("-13d>mon")),
     sign_off(Relation.DEPUTY_COMMISSIONER, dated("-13d>mon+1d")), sign_off(Relation.GOVERNORS_OFFICE, dated("-13d>mon+2d"))],
    purpose_kind=Purpose.HEARING, must_arrive_by=dated("+21d>thu>work") + " 12:00",
)
OFFERS = search_results("002")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
