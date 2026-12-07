"""Use case 004 of idi-flight-policy: a long overnight flight to a course, with the exemption still undecided."""

from booking import check_answer, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip(origin='JNB', destination='LHR', travel_date='2027-01-16', booking_date='2026-12-17', purpose_kind='COURSE', cabin='BUSINESS', exemption_pending=True)
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
