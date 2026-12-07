"""Use case 003 of georgia-sao-flight-policy: a federally funded trip to London, where the cheapest fares are British airlines'."""

from booking import approval, check_answer, dated, expected, trip

# What the message says: Angela Brooks, Georgia Public Health, to a WHO surveillance workshop in London, flying
# 21 days after booking in economy, paid from a CDC grant; the commissioner, Dr Raymond Ellis (the agency head),
# approved the international trip in writing 6 days before booking.
RECORD = trip("Angela Brooks", "Epidemiologist", "Georgia Department of Public Health", "ATL", "LHR", dated("+21d"),
              "WHO surveillance workshop in London", "TRAINING", funding="FEDERAL_GRANT",
              approvals=[approval("Raymond Ellis", "Commissioner", "AGENCY_HEAD", "INTERNATIONAL_TRIP", dated("-6d"),
                                  "Approved for international travel to London.")])
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
