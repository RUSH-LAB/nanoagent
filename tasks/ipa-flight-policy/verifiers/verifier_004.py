"""Use case 004 of ipa-flight-policy: premium economy to San Francisco on a doctor's note, without the CFO's approval."""

from booking import check_answer, expected, trip

# What the message says: Robert Lindqvist, Global Team programme director based in Boston, to a conference in
# San Francisco starting 09:00 on 7 January, flying 6 January; asks for premium economy for his back, with a
# signed doctor's letter dated 12 May 2026; his Assignment Supervisor, Amy Chen, approved the trip; nothing
# from the CFO.
RECORD = trip("Robert Lindqvist", "Programme Director", "GLOBAL_TEAM", "BOS", "SFO", "2027-01-06", "2027-01-07 09:00",
              "Evidence conference in San Francisco", "CONFERENCE", [("ASSIGNMENT_SUPERVISOR", "Amy Chen", "TRIP")],
              cabin="PREMIUM_ECONOMY", medical_note_date="2026-05-12")
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
