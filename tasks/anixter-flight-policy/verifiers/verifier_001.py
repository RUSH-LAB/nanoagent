"""Use case 001 of anixter-flight-policy: an economy trip whose two lowest fares tie."""

from booking import check_answer, expected, trip

# What the message says: Derek Hughes, a Territory Sales Manager in the US company, economy from Atlanta to Los
# Angeles on December 11 for the West region sales meeting; Delta is the airline with the company agreement.
RECORD = trip("Derek Hughes", "Territory Sales Manager", "Regional Sales Director", "ATL", "LAX", "2026-12-11",
              "2026-12-01", "West region sales meeting", "INTERNAL_MEETING", "ECONOMY",
              preferred_airlines=["Delta Air Lines"])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
