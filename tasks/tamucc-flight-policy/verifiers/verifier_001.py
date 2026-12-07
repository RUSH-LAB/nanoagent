"""Use case 001 of tamucc-flight-policy: economy sold out on state funds: the contract airline's business fare."""

from booking import check_answer, dated, expected, trip

# What the message says: Dr. Felix Romero, Professor of Geospatial Computing, flies Houston to Denver the day after booking for a grant renewal panel at 9 the next morning (so he must land by 8:00), on state funds, economy or whatever the policy allows; his chair approved the travel request.
RECORD = trip("001", "Dr. Felix Romero", "Professor of Geospatial Computing", "IAH", "DEN", dated("+2d>work-1d"), dated("+0d"), dated("+2d>work") + " 08:00", "Defend the lab's grant renewal before a review panel in Denver", "MEETING", "STATE_FUNDS", "Dr. Amy Chen, Chair of Computing Sciences")
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
