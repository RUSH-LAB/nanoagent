"""Use case 003 of hillrom-flight-policy: a Vice President asking for business on a long trip whose every flight is under 6 hours."""

from booking import check_answer, expected, trip

# What the message says: Thomas Reyes, Vice President, Global Marketing, Chicago to Anchorage on 10 December for a
# customer visit; business class.
RECORD = trip("Thomas Reyes", "Vice President, Global Marketing", "ORD", "ANC", "2026-12-10", "Customer visit",
              "CUSTOMER_VISIT", "BUSINESS")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
