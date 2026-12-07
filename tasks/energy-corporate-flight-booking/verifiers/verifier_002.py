"""Use case 002 of energy-corporate-flight-booking: a visit booked 13 days before departure."""

from booking import check_answer, expected, visit

# What the message says: Priya Natarajan, on assignment in Seattle (SEA) from 15 October 2026 to 30 June 2027, home in
# Chicago (ORD), 2,059 miles; single, keeps her Chicago place; last home visit left 30 November; manager approved;
# out 19 January, back 22 January; written 6 January 2027.
TRIP = visit("Priya Natarajan", "SEA", "ORD", "2026-10-15", "2027-06-30", "SINGLE", True, "2026-11-30", True,
             2059, "2027-01-19", "2027-01-22", "2027-01-06")
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
