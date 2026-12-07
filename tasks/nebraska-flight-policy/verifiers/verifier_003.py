"""Use case 003 of nebraska-flight-policy: Denver to Boston for a meeting at 6:30 pm, where the cheapest flights land too late."""

from booking import check_answer, dated, expected, trip

# What the message says: Tom Becker, extension specialist at North Platte, to a board meeting in Boston that starts at 18:30 36
# days after the booking day, flying out of Denver that day; Craig Whitmore and Lori Baca approved the request.
APPROVED = [("SUPERVISOR_APPROVER", "Craig Whitmore", "TRIP_REQUEST", "The trip request, approved"),
          ("FINANCIAL_APPROVER", "Lori Baca", "TRIP_REQUEST", "The trip request, approved; the funding is budgeted")]
RECORD = trip("Tom Becker", "Extension Specialist, Beef Systems",
              "UNL West Central Research, Extension and Education Center, North Platte (drives to Denver to fly)", "BOS",
              dated('+36d>work'), "Extension advisory board meeting in Boston", "MEETING", "Board meeting in Boston, " + dated('+36d>work') + " to " + dated('+36d>work+1d'),
              APPROVED, must_arrive_by=dated('+36d>work') + " 18:30")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, "003", RECORD)
