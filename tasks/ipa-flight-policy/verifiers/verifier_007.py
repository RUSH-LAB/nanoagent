"""Use case 007 of ipa-flight-policy: premium economy for a bad knee, with the CFO's okay on condition that the doctor's note is current, but the note is over a year old: economy, and the cheapest economy fare cannot be changed at all, so the cheapest that can be changed with a fee."""

from booking import check_answer, expected, trip

TRIP = trip("IAD", "LAX", "+19d>work-1d", ("+19d>work", "09:00"), approvals=("supervisor", "cfo_if_note_current"),
            cabin="Premium Economy", note_days=430)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
