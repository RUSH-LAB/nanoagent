"""Use case 005 of carters-flight-policy: Seattle with a nonstop wish, the lowest fare a connection that saves less than $200."""

from booking import check_answer, dated, expected, trip

# What the message says: Marcus Bell, store operations, economy ATL to SEA 15 days after booking for a store opening; prefers a nonstop.
# Booked on the run's date (rundate.today); every date counts from it.
RECORD = trip("Marcus Bell", "Store Operations Manager", "Store Operations", "ATL", "SEA", dated("+15d"), dated("+0d"),
              "New store opening in Seattle", "STORE_VISIT", prefers_nonstop=True)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
