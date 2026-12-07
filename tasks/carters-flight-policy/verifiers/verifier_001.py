"""Use case 001 of carters-flight-policy: LaGuardia asked for, Newark within 60 miles and more than $200 cheaper."""

from booking import check_answer, expected, trip

# What the message says: Dana Ortiz, Wholesale, economy from ATL to New York on 2026-12-22 for market week at the Times Square office;
# LaGuardia (9 road miles) asked for, Newark (16 road miles) acceptable.
# Booked on 2026-12-06.
RECORD = trip("Dana Ortiz", "Account Executive", "Wholesale", "ATL", "LGA", "2026-12-22", "2026-12-06",
              "Market week at the Times Square office", "MARKET_WEEK", airports_near_destination=[("LGA", 9), ("EWR", 16)])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
