"""Use case 007 of nebraska-flight-policy: Montreal is International Travel, approved by the Vice Chancellor's designee, and the request went in about forty days before departure, so booking 18 days out is fine: the cheapest economy fare with seats."""

from booking import check_answer, expected, trip

TRIP = trip("OMA", "YUL", "+18d>work", international=True, submitted="-22d>work",
            approvals=("supervisor", "financial", "vice_chancellor"))
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
