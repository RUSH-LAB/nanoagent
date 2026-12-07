"""Use case 003 of energy-corporate-flight-booking: a single traveller with no visit yet, 25 days after the assignment started."""

from booking import check_answer, expected, visit

# What the message says: Jordan Pike, on assignment in Atlanta (ATL) since 28 December 2026 until 30 June 2027, home in
# Minneapolis (MSP), 1,088 miles; single, kept the Minneapolis apartment; no home visit yet; manager approved;
# out 22 January, back 25 January; written 4 January 2027.
TRIP = visit("Jordan Pike", "ATL", "MSP", "2026-12-28", "2027-06-30", "SINGLE", True, "", True,
             1088, "2027-01-22", "2027-01-25", "2027-01-04")
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
