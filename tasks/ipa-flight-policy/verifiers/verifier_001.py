"""Use case 001 of ipa-flight-policy: a Kenya office manager to Johannesburg with only the Assignment Supervisor's sign-off."""

from booking import check_answer, dated, expected, trip

# What the message says: Faith Wambui, research manager in the Kenya country office, to a partner workshop in
# Johannesburg starting 09:00 37 days after the booking day or the next working day, flying the day before; Samuel Kiprop, her Assignment
# Supervisor, has signed the travel request; the Country Director has not yet.
RECORD = trip("Faith Wambui", "Research Manager", "COUNTRY_OFFICE", "NBO", "JNB", dated('+37d>work-1d'), dated('+37d>work') + " 09:00",
              "Partner workshop in Johannesburg", "PARTNER_MEETING",
              [("ASSIGNMENT_SUPERVISOR", "Samuel Kiprop", "TRIP")])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
