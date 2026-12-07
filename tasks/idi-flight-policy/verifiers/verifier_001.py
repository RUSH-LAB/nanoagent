"""Use case 001 of idi-flight-policy: an exemption given provided the flight qualifies, on an overnight connection whose second flight is long."""

from booking import check_answer, dated, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip(origin='DEL', destination='CPH', travel_date=dated('+27d>work'), booking_date=dated('+0d'), purpose_kind='CONFERENCE', cabin='BUSINESS', exemption='BUSINESS')
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
