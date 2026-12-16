"""Use case 010 of tamucc-flight-policy: a state-funded trip whose STMP contract airline has no seat in any cabin on a flight that lands in time: the cheapest other airline's economy fare is booked, not the contract airline's late flight."""

from booking import check_answer, expected, trip

TRIP = trip("Corpus Christi", "Nashville", "+33d>work", arrive_by=("+33d>work", "17:00"))
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
