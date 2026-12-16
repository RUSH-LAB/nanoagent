"""Use case 001 of vt-airfare-policy-booking: the student's scenario tokyo-meeting."""

from vtbook import check as check_answer
from vtbook import dated, decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time),
# its dates counted from the booking day, the run's date.
FACTS = {'scenario': 'tokyo-meeting', 'booking_date': dated('+0d'), 'destination': 'HND', 'departure_date': dated('+72d>work-1d'), 'meeting_start_local': dated('+72d>work') + 'T18:55', 'requested_cabin': 'business', 'funding': 'non_federal', 'personal_days': 0, 'business_only_fare_cents': None, 'checked_bags': 1, 'requested_extras': [], 'meeting_start_utc': dated('+72d>work') + 'T18:55Z'}
EXPECTED = decide("001", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
