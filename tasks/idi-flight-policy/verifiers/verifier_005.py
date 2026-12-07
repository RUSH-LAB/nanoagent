"""Use case 005 of idi-flight-policy: a long daytime flight, which qualifies under one reading of the overnight condition and not the other."""

from booking import check_answer, dated, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip(origin='JNB', destination='DXB', travel_date=dated('+27d>work'), booking_date=dated('+0d'), purpose_kind='MEETING', cabin='BUSINESS', exemption_pending=True)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
