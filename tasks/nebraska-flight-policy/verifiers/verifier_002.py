"""Use case 002 of nebraska-flight-policy: Denver to London for a conference, without the Vice Chancellor's approval."""

from booking import check_answer, dated, expected, trip

# What the message says: Raj Patel, associate professor at Kearney, presenting at a conference in London, flying out of Denver 43
# days after the booking day; his trip request is approved by his chair, Susan Mott, and the business office, Gary Lind.
APPROVED = [("SUPERVISOR_APPROVER", "Susan Mott", "TRIP_REQUEST", "The trip request, approved"),
          ("FINANCIAL_APPROVER", "Gary Lind", "TRIP_REQUEST", "The trip request, approved; the funding is budgeted")]
RECORD = trip("Raj Patel", "Associate Professor of Biology", "University of Nebraska at Kearney (drives to Denver to fly)",
              "LHR", dated('+44d>work-1d'), "Presenting at a conference in London", "CONFERENCE",
              "Conference in London, " + dated('+44d>work') + " to " + dated('+44d>work+3d'), APPROVED)
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
