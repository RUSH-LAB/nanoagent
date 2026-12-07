"""Use case 002 of idi-flight-policy: a staff member's husband who wants to join her at a workshop."""

from booking import check_answer, dated, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip(origin='NBO', destination='JNB', travel_date=dated('+1d'), booking_date=dated('+0d'), purpose_kind='FAMILY', cabin='ECONOMY', passenger='FAMILY_MEMBER', travel_authority=False, goes_to='Achieng Otieno')
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
