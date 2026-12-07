"""Use case 003 of georgia-sao-flight-policy: a federally funded trip to London, where the cheapest fares are British airlines'."""

from booking import approval, check_answer, expected, trip

# What the message says: Angela Brooks, Georgia Public Health, to a WHO surveillance workshop in London, flying
# 27 December in economy, paid from a CDC grant; the commissioner, Dr Raymond Ellis (the agency head),
# approved the international trip in writing on 30 November.
RECORD = trip("Angela Brooks", "Epidemiologist", "Georgia Department of Public Health", "ATL", "LHR", "2026-12-27",
              "WHO surveillance workshop in London", "TRAINING", funding="FEDERAL_GRANT",
              approvals=[approval("Raymond Ellis", "Commissioner", "AGENCY_HEAD", "INTERNATIONAL_TRIP", "2026-11-30",
                                  "Approved for international travel to London.")])
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
