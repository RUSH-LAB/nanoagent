"""Use case 003 of alaska-aam60-flight-policy: a trip home on days off during a long assignment in Seattle, the
last one having left in the previous calendar month but less than four weeks before."""

from booking import answers, check_answer, search_results, sign_off, trip
from contract import Purpose, Relation, SignOffSubject

TRIP = trip(
    "SEA", "ANC", "2027-01-08", "2027-01-05",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2026-11-16"), sign_off(Relation.DEPUTY_COMMISSIONER, "2026-11-17"),
     sign_off(Relation.GOVERNORS_OFFICE, "2026-11-19"),
     sign_off(Relation.DIVISION_DIRECTOR, "2027-01-04", SignOffSubject.TRIP_HOME, "Approved: trip home January 8-11.")],
    purpose_kind=Purpose.TRIP_HOME_DAYS_OFF, return_date="2027-01-11", assignment_days=68,
    trips_home_taken=["2026-12-22"], costs_avoided_cents=88000,
)
OFFERS = search_results("003")
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
