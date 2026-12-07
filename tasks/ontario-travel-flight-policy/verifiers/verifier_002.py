"""Use case 002 of ontario-travel-flight-policy: the cheaper flight lands after a 10:30 meeting."""

from booking import check_answer, expected, trip

# What the message says: Catherine Doyle, Deputy Minister of Agriculture and Food, Toronto to Ottawa on the morning of
# 16 February for the federal-provincial committee at 10:30; economy.
RECORD = trip("Catherine Doyle", "Deputy Minister", "DEPUTY_MINISTER", "Ministry of Agriculture and Food", "MINISTRY",
              "YYZ", "YOW", "2027-02-16", "2027-02-16 10:30", "Federal-provincial committee of agriculture deputies",
              "MEETING", "ECONOMY")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
