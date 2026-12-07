"""Use case 003 of carters-flight-policy: business class to London, where every nonstop is scheduled at exactly 8 hours."""

from booking import check_answer, dated, expected, trip

# What the message says: Priya Raman, VP Global Sourcing, business class asked for, ATL to LHR 14 days after booking for supplier meetings.
# Booked on the run's date (rundate.today); every date counts from it.
RECORD = trip("Priya Raman", "Vice President, Global Sourcing", "Global Sourcing", "ATL", "LHR", dated("+14d"), dated("+0d"),
              "Supplier meetings in London", "SOURCING_VISIT", cabin="BUSINESS", vp_rank=True)
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
