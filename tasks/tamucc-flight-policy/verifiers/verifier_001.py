"""Use case 001 of tamucc-flight-policy: a state-funded trip with every economy seat sold out: business is allowed, and the STMP contract airline's cheapest business fare is also the lowest."""

from booking import check_answer, expected, trip

TRIP = trip("Houston", "Denver", "+2d>work-1d", arrive_by=("+2d>work", "08:00"), upgrade=True)
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
