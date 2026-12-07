"""Use case 001 of energy-corporate-flight-booking: an unaccompanied traveller 19 days after the last visit, booked exactly 14 days ahead; the cheapest options are two one-ways and a refundable fare."""

from booking import check_answer, expected, visit

# What the message says: Morgan Alvarez, on assignment in Houston (IAH) from 1 September 2026 to 31 May 2027, home in
# Denver (DEN), 1,035 miles by road; unaccompanied (family in Denver, still renting there); last home visit left
# 24 December; manager approved; out 12 January, back 15 January; written 29 December 2026.
TRIP = visit("Morgan Alvarez", "IAH", "DEN", "2026-09-01", "2027-05-31", "UNACCOMPANIED", True, "2026-12-24", True,
             1035, "2027-01-12", "2027-01-15", "2026-12-29")
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
