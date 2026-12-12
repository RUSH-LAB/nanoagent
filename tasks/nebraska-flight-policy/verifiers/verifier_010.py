"""Use case 010 of nebraska-flight-policy: a faculty candidate is not an employee, but the policy covers people doing business with the University and pays a job applicant's domestic travel with an itinerary: the cheapest economy fare with seats."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "OMA", "+20d>work-1d", applicant=True, itinerary=True)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
