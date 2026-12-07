"""Use case 003 of dndi-flight-policy: premium economy asked for on flights of exactly 6 hours."""

from booking import check_answer, dated, expected, trip

# What the message says: Faith Njoroge, Quality Assurance Manager in the Nairobi office, from Nairobi to Delhi on
# 57 days after booking for the visit to the Indian manufacturing partner the next day; premium economy if allowed,
# otherwise economy.
RECORD = trip("Faith Njoroge", "Quality Assurance Manager", "STAFF", "NBO", "NBO", "DEL", dated("+58d>work-1d"),
              "Visit to the Indian manufacturing partner", dated("+58d>work"), "PREMIUM_ECONOMY")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
