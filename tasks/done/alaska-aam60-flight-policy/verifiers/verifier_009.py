"""Use case 009 of alaska-aam60-flight-policy: a board member who is not an employee, on travel within Alaska: no Governor's Office approval is needed and the same policies apply, so the only coach fare with seats that lands before the 1 p.m. meeting is booked."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "JNU", "+18d>thu>work", arrive_by="13:00", in_state=True, approvals=("agency", "commissioner"))
EXPECTED = expected("009", TRIP)


def check(run):
    return check_answer(run, "009", TRIP)
