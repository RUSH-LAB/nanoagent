"""Use case 004 of vt-airfare-policy-booking: the student's scenario san-diego-educator."""

from vtbook import check as check_answer
from vtbook import decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time).
FACTS = {'scenario': 'san-diego-educator', 'booking_date': '2026-11-02', 'destination': 'SAN', 'departure_date': '2026-12-03', 'meeting_start_local': None, 'requested_cabin': 'business', 'funding': 'non_federal', 'personal_days': 3, 'business_only_fare_cents': 41230, 'checked_bags': 2, 'requested_extras': ['travel_insurance', 'paid_seat_selection'], 'meeting_start_utc': None}
EXPECTED = decide("004", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
