"""Use case 002 of tamucc-flight-policy: a state-funded Austin hearing without the President's prior approval: hold."""

from booking import check_answer, expected, trip

# What the message says: Dr. Luis Garza, Provost, flies Dallas to Austin on the morning of March 2 to testify at 1 pm before the House Higher Education Committee on state funding, and must be in Austin by 11:30; state funds, economy; the Chief of Staff approved the travel request, nobody else has signed off.
RECORD = trip("002", "Dr. Luis Garza", "Provost and Vice President for Academic Affairs", "DFW", "AUS", "2027-03-02", "2027-02-08", "2027-03-02 11:30", "Testify before the Texas House Higher Education Committee on the university's request for state funding of a new science building", "HEARING", "STATE_FUNDS", "Thomas Reyes, Chief of Staff")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
