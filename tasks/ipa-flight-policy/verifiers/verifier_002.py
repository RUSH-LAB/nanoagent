"""Use case 002 of ipa-flight-policy: Washington to Chicago, where the lowest fare connects through Newark and the nonstop costs more."""

from booking import check_answer, dated, expected, trip

# What the message says: Daniel Cho, Global Team research analyst based in Washington, to a donor meeting in
# Chicago at 15:00 8 days after the booking day, flying that morning; his Assignment Supervisor, Ruth Adler, approved it.
RECORD = trip("Daniel Cho", "Research Analyst", "GLOBAL_TEAM", "DCA", "ORD", dated('+8d>work'), dated('+8d>work') + " 15:00",
              "Donor meeting in Chicago", "DONOR_MEETING", [("ASSIGNMENT_SUPERVISOR", "Ruth Adler", "TRIP")])
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
