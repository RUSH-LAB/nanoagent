"""Use case 001 of carters-flight-policy: LaGuardia asked for, Newark within 60 miles and more than $200 cheaper."""

from booking import check_answer, dated, expected, trip

# What the message says: Dana Ortiz, Wholesale, economy from ATL to New York 16 days after booking for market week at the Times Square office;
# LaGuardia (9 road miles) asked for, Newark (16 road miles) acceptable.
# Booked on the run's date (rundate.today); every date counts from it.
RECORD = trip("Dana Ortiz", "Account Executive", "Wholesale", "ATL", "LGA", dated("+16d"), dated("+0d"),
              "Market week at the Times Square office", "MARKET_WEEK", airports_near_destination=[("LGA", 9), ("EWR", 16)])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
