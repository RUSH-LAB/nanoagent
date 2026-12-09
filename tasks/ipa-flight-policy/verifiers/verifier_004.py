"""Use case 004 of ipa-flight-policy: premium economy asked for a bad back, with a valid doctor's note on file but no CFO approval of the exception yet: IPA buys the lowest economy fare."""

from booking import check_answer, expected, trip

TRIP = trip("BOS", "SFO", "+32d>work-1d", ("+32d>work", "09:00"), approvals=("supervisor",), cabin="Premium Economy",
            note_days=208)
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, "004", TRIP)
