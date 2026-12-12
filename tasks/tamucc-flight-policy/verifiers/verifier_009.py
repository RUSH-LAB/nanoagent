"""Use case 009 of tamucc-flight-policy: a faculty candidate's husband charged to a state account without the department head's prior approval: a guest of a prospective employee is paid from local funds only and needs that approval."""

from booking import check_answer, expected, trip

TRIP = trip("Denver", "Corpus Christi", "+16d>work-1d", approvals=(), candidate_guest=True)
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
