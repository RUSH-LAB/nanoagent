"""Use case 001 of hillrom-flight-policy: a connection that saves exactly $250 on the round trip, 90 minutes longer each way."""

from booking import check_answer, expected, trip

# What the message says: Nina Patel, Implementation Specialist, round trip Chicago O'Hare to Seattle, out 8 December
# and back 11 December, for an installation at a Seattle hospital; she would like the nonstop both ways, economy.
RECORD = trip("Nina Patel", "Implementation Specialist", "ORD", "SEA", "2026-12-08", "Equipment installation",
              "CUSTOMER_VISIT", "ECONOMY", return_date="2026-12-11", prefers_nonstop=True)
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
