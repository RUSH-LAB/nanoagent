"""Use case 001 of vt-airfare-policy-booking: the student's scenario tokyo-meeting."""

from vtbook import check as check_answer
from vtbook import decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time).
FACTS = {'scenario': 'tokyo-meeting', 'booking_date': '2026-11-02', 'destination': 'HND', 'departure_date': '2027-01-12', 'meeting_start_local': '2027-01-13T18:55', 'requested_cabin': 'business', 'funding': 'non_federal', 'personal_days': 0, 'business_only_fare_cents': None, 'checked_bags': 1, 'requested_extras': [], 'meeting_start_utc': '2027-01-13T18:55Z'}
EXPECTED = decide("001", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
