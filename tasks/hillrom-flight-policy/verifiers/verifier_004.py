"""Use case 004 of hillrom-flight-policy: American asked for, for status, at the same fare as United."""

from booking import check_answer, expected, trip

# What the message says: Megan Shaw, Regional Sales Manager, Chicago to Boston on 16 December for a customer meeting;
# economy, on American for her status, or what the policy allows.
RECORD = trip("Megan Shaw", "Regional Sales Manager", "ORD", "BOS", "2026-12-16", "Customer meeting",
              "CUSTOMER_VISIT", "ECONOMY", requested_airline="American Airlines",
              requested_airline_why="Close to the next elite status level")
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
