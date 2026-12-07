"""Use case 002 of carters-flight-policy: the CFO, with the CEO and the President already ticketed on the cheapest flight."""

from booking import check_answer, expected, colleague, trip

# What the message says: Richard Westfall, the CFO (an executive officer, VP rank or above), economy ATL to ORD on 2026-12-18 for
# investor meetings; the Chairman and CEO and the President are already ticketed on DL 1180 that day.
# Booked on 2026-12-06.
RECORD = trip("Richard Westfall", "Chief Financial Officer", "Finance", "ATL", "ORD", "2026-12-18", "2026-12-06",
              "Investor meetings in Chicago", "INTERNAL_MEETING", key_officer="CFO", executive_officer=True,
              vp_rank=True, colleagues_on_flights=[
                  colleague("Mike Casey", "Chairman and CEO", "DL 1180", "2026-12-18", "CHAIRMAN_AND_CEO", True, True, True, "Executive"),
                  colleague("Brian Lyons", "President", "DL 1180", "2026-12-18", "PRESIDENT", True, False, True, "Executive")])
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
