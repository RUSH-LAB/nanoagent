"""Use case 003 of idi-flight-policy: business approved, but annual leave is attached before the meeting."""

from booking import check_answer, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip(origin='JNB', destination='AMS', travel_date='2027-02-26', booking_date='2027-02-01', purpose_kind='MEETING', cabin='BUSINESS', exemption='BUSINESS', leave_attached='BEFORE_EVENT', usual_travel_date='2027-03-04')
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
