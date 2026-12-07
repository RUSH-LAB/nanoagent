"""Use case 002 of ipa-flight-policy: Washington to Chicago, where the lowest fare connects through Newark and the nonstop costs more."""

from booking import check_answer, expected, trip

# What the message says: Daniel Cho, Global Team research analyst based in Washington, to a donor meeting in
# Chicago at 15:00 on 14 December, flying that morning; his Assignment Supervisor, Ruth Adler, approved it.
RECORD = trip("Daniel Cho", "Research Analyst", "GLOBAL_TEAM", "DCA", "ORD", "2026-12-14", "2026-12-14 15:00",
              "Donor meeting in Chicago", "DONOR_MEETING", [("ASSIGNMENT_SUPERVISOR", "Ruth Adler", "TRIP")])
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
