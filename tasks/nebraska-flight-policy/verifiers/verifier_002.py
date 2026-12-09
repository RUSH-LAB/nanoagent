"""Use case 002 of nebraska-flight-policy: a conference in London approved by the Financial Approver and the Vice Chancellor of Business and Finance, but not yet by the Supervisor Approver, whom every Pre-Trip Request needs."""

from booking import check_answer, expected, trip

TRIP = trip("DEN", "LHR", "+44d>work-1d", international=True, approvals=("financial", "vice_chancellor"))
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
