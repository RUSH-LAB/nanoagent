"""Use case 003 of alaska-aam60-flight-policy: a trip home on days off during a long assignment in Seattle, the
last one having left in the previous calendar month but less than four weeks before."""

from booking import dated, answers, check_answer, search_results, sign_off, trip
from contract import Purpose, Relation, SignOffSubject

# The assignment runs from +2m-50d through +2m+17d (68 days), approved two weeks before it starts; the trip home is
# on the second Friday of the month after next, and the one already booked leaves 4 days before that month begins.
TRIP = trip(
    "SEA", "ANC", dated("+2m>fri+7d"), dated("+0d"),
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, dated("+2m-66d")),
     sign_off(Relation.DEPUTY_COMMISSIONER, dated("+2m-65d")), sign_off(Relation.GOVERNORS_OFFICE, dated("+2m-64d")),
     sign_off(Relation.DIVISION_DIRECTOR, dated("-5d>work"), SignOffSubject.TRIP_HOME, "Approved: trip home on days off.")],
    purpose_kind=Purpose.TRIP_HOME_DAYS_OFF, return_date=dated("+2m>fri+10d"), assignment_days=68,
    trips_home_taken=[dated("+2m-4d")], costs_avoided_cents=88000,
)
OFFERS = search_results("003")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
