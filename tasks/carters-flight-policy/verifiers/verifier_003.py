"""Use case 003 of carters-flight-policy: business class to London, where every nonstop is scheduled at exactly 8 hours."""

from booking import check_answer, expected, trip

# What the message says: Priya Raman, VP Global Sourcing, business class asked for, ATL to LHR on 2026-12-20 for supplier meetings.
# Booked on 2026-12-06.
RECORD = trip("Priya Raman", "Vice President, Global Sourcing", "Global Sourcing", "ATL", "LHR", "2026-12-20", "2026-12-06",
              "Supplier meetings in London", "SOURCING_VISIT", cabin="BUSINESS", vp_rank=True)
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
