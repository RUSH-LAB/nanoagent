"""Use case 004 of idi-flight-policy: a long overnight flight to a course, with the exemption still undecided."""

from booking import check_answer, dated, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip(origin='JNB', destination='LHR', travel_date=dated('+32d>work-2d'), booking_date=dated('+0d'), purpose_kind='COURSE', cabin='BUSINESS', exemption_pending=True)
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
