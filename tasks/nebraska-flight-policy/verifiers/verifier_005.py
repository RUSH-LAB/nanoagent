"""Use case 005 of nebraska-flight-policy: Denver to Atlanta: a professor's husband coming along to her conference."""

from booking import check_answer, expected, trip

# What the message says: David Shaw, husband of Professor Ellen Shaw, whose conference trip to Atlanta on 7 January is approved by
# Susan Mott and Gary Lind, wants a seat on her flight.
APPROVED = [("SUPERVISOR_APPROVER", "Susan Mott", "TRIP_REQUEST", "The trip request, approved"),
          ("FINANCIAL_APPROVER", "Gary Lind", "TRIP_REQUEST", "The trip request, approved; the funding is budgeted")]
RECORD = trip("David Shaw", "Spouse of Professor Ellen Shaw", "University of Nebraska at Kearney (drives to Denver to fly)",
              "ATL", "2027-01-07", "Going along with his wife to her conference in Atlanta", "CONFERENCE",
              "Conference in Atlanta, January 7-9", APPROVED, passenger="COMPANION", accompanies="Ellen Shaw")
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
