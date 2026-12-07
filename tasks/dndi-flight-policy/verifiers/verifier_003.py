"""Use case 003 of dndi-flight-policy: premium economy asked for on flights of exactly 6 hours."""

from booking import check_answer, expected, trip

# What the message says: Faith Njoroge, Quality Assurance Manager in the Nairobi office, from Nairobi to Delhi on
# 1 February 2027 for the visit to the Indian manufacturing partner on the 2nd; premium economy if allowed,
# otherwise economy.
RECORD = trip("Faith Njoroge", "Quality Assurance Manager", "STAFF", "NBO", "NBO", "DEL", "2027-02-01",
              "Visit to the Indian manufacturing partner", "2027-02-02", "PREMIUM_ECONOMY")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
