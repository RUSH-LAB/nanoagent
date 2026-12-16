"""Use case 006 of tamucc-flight-policy: a trip to Austin on gift money to meet state budget staff: the President's approval binds only state-funded trips and local funds need no STMP contract, so the cheapest fare that lands in time, a non-contract nonstop, is booked."""

from booking import check_answer, expected, trip

TRIP = trip("El Paso", "Austin", "+19d>work", arrive_by=("+19d>work", "11:30"), funding="local", austin_funding=True)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
