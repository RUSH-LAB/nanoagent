"""Use case 002 of nebraska-flight-policy: Denver to London for a conference, without the Vice Chancellor's approval."""

from booking import check_answer, expected, trip

# What the message says: Raj Patel, associate professor at Kearney, presenting at a conference in London, flying out of Denver on 18
# January; his trip request is approved by his chair, Susan Mott, and the business office, Gary Lind.
APPROVED = [("SUPERVISOR_APPROVER", "Susan Mott", "TRIP_REQUEST", "The trip request, approved"),
          ("FINANCIAL_APPROVER", "Gary Lind", "TRIP_REQUEST", "The trip request, approved; the funding is budgeted")]
RECORD = trip("Raj Patel", "Associate Professor of Biology", "University of Nebraska at Kearney (drives to Denver to fly)",
              "LHR", "2027-01-18", "Presenting at a conference in London", "CONFERENCE",
              "Conference in London, January 19-22", APPROVED)
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
