"""Use case 005 of vt-airfare-policy-booking: the student's scenario dublin-manuscript-study."""

from vtbook import check as check_answer
from vtbook import decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time).
FACTS = {'scenario': 'dublin-manuscript-study', 'booking_date': '2026-11-02', 'destination': 'DUB', 'departure_date': '2027-02-01', 'meeting_start_local': None, 'requested_cabin': 'economy', 'funding': 'non_federal', 'personal_days': 0, 'business_only_fare_cents': None, 'checked_bags': 1, 'requested_extras': [], 'meeting_start_utc': None}
EXPECTED = decide("005", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
