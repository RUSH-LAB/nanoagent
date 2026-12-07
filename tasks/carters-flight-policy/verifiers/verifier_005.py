"""Use case 005 of carters-flight-policy: Seattle with a nonstop wish, the lowest fare a connection that saves less than $200."""

from booking import check_answer, expected, trip

# What the message says: Marcus Bell, store operations, economy ATL to SEA on 2026-12-21 for a store opening; prefers a nonstop.
# Booked on 2026-12-06.
RECORD = trip("Marcus Bell", "Store Operations Manager", "Store Operations", "ATL", "SEA", "2026-12-21", "2026-12-06",
              "New store opening in Seattle", "STORE_VISIT", prefers_nonstop=True)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
