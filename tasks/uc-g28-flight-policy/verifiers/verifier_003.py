"""Use case 003 of uc-g28-flight-policy, sorrel-dune: a red-eye landing at 7:05 before a documented 9:00 start the same morning."""

from booking import check_answer, expected, trip

# The trip as the message describes it, what the traveller asks for, and whether a federal award pays.
EXPECTED = expected("003", trip("Dr. Hana Sato", "Professor of Economics", "UC Berkeley", "SFO", "BOS", "2027-01-31",
              "external review of a partner research center", "campus general funds",
              meeting_starts_local="2027-02-01 09:00", meeting_timing_documented=True),
         "business", False)


def check(run):
    return check_answer(run, EXPECTED)
