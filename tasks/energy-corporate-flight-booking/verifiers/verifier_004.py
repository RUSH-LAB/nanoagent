"""Use case 004 of energy-corporate-flight-booking: a 91-day assignment whose last day is before the return flight."""

from booking import check_answer, expected, visit

# What the message says: Sam Okafor, on assignment in Phoenix (PHX) from 9 November 2026 to 7 February 2027, home in
# Boston (BOS), 2,754 miles; unaccompanied, still owns the Boston house; last home visit left 9 January; manager
# approved; out 5 February, back 8 February; written 15 January 2027.
TRIP = visit("Sam Okafor", "PHX", "BOS", "2026-11-09", "2027-02-07", "UNACCOMPANIED", True, "2027-01-09", True,
             2754, "2027-02-05", "2027-02-08", "2027-01-15")
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
