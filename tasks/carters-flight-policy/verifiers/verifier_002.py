"""Use case 002 of carters-flight-policy: the CFO, with the CEO and the President already ticketed on the cheapest flight."""

from booking import check_answer, colleague, dated, expected, trip

# What the message says: Richard Westfall, the CFO (an executive officer, VP rank or above), economy ATL to ORD 12 days after booking for
# investor meetings; the Chairman and CEO and the President are already ticketed on DL 1180 that day.
# Booked on the run's date (rundate.today); every date counts from it.
RECORD = trip("Richard Westfall", "Chief Financial Officer", "Finance", "ATL", "ORD", dated("+12d"), dated("+0d"),
              "Investor meetings in Chicago", "INTERNAL_MEETING", key_officer="CFO", executive_officer=True,
              vp_rank=True, colleagues_on_flights=[
                  colleague("Mike Casey", "Chairman and CEO", "DL 1180", dated("+12d"), "CHAIRMAN_AND_CEO", True, True, True, "Executive"),
                  colleague("Brian Lyons", "President", "DL 1180", dated("+12d"), "PRESIDENT", True, False, True, "Executive")])
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
