"""Use case 004 of tamucc-flight-policy: business class on local funds needs the Vice President's prior approval, not yet given, so the traveller flies the cheapest economy fare that lands in time."""

from booking import check_answer, expected, trip

TRIP = trip("Houston", "London", "+29d>work-1d", arrive_by=("+29d>work", "09:30"), funding="local", foreign=True,
            approvals=("concur", "foreign"), cabin="Business", fallback=True, benefit=True)
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
