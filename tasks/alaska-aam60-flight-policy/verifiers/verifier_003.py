"""Use case 003 of alaska-aam60-flight-policy: a trip home on days off during a long assignment in Seattle, the
last one having left in the previous calendar month but less than four weeks before."""

from booking import answers, check_answer, offer, sign_off, trip
from contract import Cabin, Purpose, Relation, SignOffSubject

E = Cabin.ECONOMY
TRIP = trip(
    "SEA", "ANC", "2027-01-08", "2027-01-05",
    [sign_off(Relation.AGENCY_APPROVING_OFFICIAL, "2026-11-16"), sign_off(Relation.DEPUTY_COMMISSIONER, "2026-11-17"),
     sign_off(Relation.GOVERNORS_OFFICE, "2026-11-19"),
     sign_off(Relation.DIVISION_DIRECTOR, "2027-01-04", SignOffSubject.TRIP_HOME, "Approved: trip home January 8-11.")],
    purpose_kind=Purpose.TRIP_HOME_DAYS_OFF, return_date="2027-01-11", assignment_days=68,
    trips_home_taken=["2026-12-22"], costs_avoided_cents=88000,
)
OFFERS = [
    offer("Delta Air Lines", E, 372, [("DL 1517", "SEA", "2027-01-08 18:05", "ANC", "2027-01-08 20:20")],
          back=[("DL 1690", "ANC", "2027-01-11 06:30", "SEA", "2027-01-11 10:45")]),
    offer("Alaska Airlines", E, 398, [("AS 87", "SEA", "2027-01-08 16:00", "ANC", "2027-01-08 18:15")],
          back=[("AS 84", "ANC", "2027-01-11 07:15", "SEA", "2027-01-11 11:30")]),
    offer("Delta Air Lines", E, 612, [("DL 1517", "SEA", "2027-01-08 18:05", "ANC", "2027-01-08 20:20")],
          back=[("DL 1690", "ANC", "2027-01-11 06:30", "SEA", "2027-01-11 10:45")], refundable=True),
]
RIGHT = answers(TRIP, OFFERS)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
