"""Use case 003 of ipa-flight-policy: a federally funded trip from New York to London, where British airlines are cheaper."""

from booking import check_answer, expected, trip

# What the message says: Priya Raman, Global Team senior policy associate based in New York, to the FCDO partner
# meeting in London at 13:00 on 18 December, flying 17 December, charged to the USAID award;
# her Assignment Supervisor, Mark Feld, and the Global Team Director, Helen Ortiz, have both approved it.
RECORD = trip("Priya Raman", "Senior Policy Associate", "GLOBAL_TEAM", "JFK", "LHR", "2026-12-17", "2026-12-18 13:00",
              "Partner meeting at the FCDO in London", "PARTNER_MEETING",
              [("ASSIGNMENT_SUPERVISOR", "Mark Feld", "TRIP"), ("GLOBAL_TEAM_DIRECTOR", "Helen Ortiz", "TRIP")],
              funding="US_GOVERNMENT", funding_source="USAID cooperative agreement")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
