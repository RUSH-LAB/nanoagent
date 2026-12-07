"""Use case 005 of energy-corporate-flight-booking: a search whose only option is two one-way tickets."""

from booking import check_answer, expected, visit

# What the message says: Luis Ferreira, on assignment in Las Vegas (LAS) from 2 November 2026 to 30 April 2027, home
# in Orlando (MCO), 2,443 miles; unaccompanied, still owns the Orlando house; last home visit left 1 December;
# manager approved; out 19 January, back 21 January; written 6 December 2026.
TRIP = visit("Luis Ferreira", "LAS", "MCO", "2026-11-02", "2027-04-30", "UNACCOMPANIED", True, "2026-12-01", True,
             2443, "2027-01-19", "2027-01-21", "2026-12-06")
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
