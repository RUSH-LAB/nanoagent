"""Use case 004 of ipa-flight-policy: premium economy to San Francisco on a doctor's note, without the CFO's approval."""

from booking import check_answer, dated, expected, trip

# What the message says: Robert Lindqvist, Global Team programme director based in Boston, to a conference in
# San Francisco starting 09:00 32 days after the booking day, flying the day before; asks for premium economy for
# his back, with a signed doctor's letter dated 208 days before the booking day; his Assignment Supervisor, Amy
# Chen, approved the trip; nothing from the CFO.
RECORD = trip("Robert Lindqvist", "Programme Director", "GLOBAL_TEAM", "BOS", "SFO", dated('+32d>work-1d'), dated('+32d>work') + " 09:00",
              "Evidence conference in San Francisco", "CONFERENCE", [("ASSIGNMENT_SUPERVISOR", "Amy Chen", "TRIP")],
              cabin="PREMIUM_ECONOMY", medical_note_date=dated('-208d'))
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
