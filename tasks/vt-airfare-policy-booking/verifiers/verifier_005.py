"""Use case 005 of vt-airfare-policy-booking: the student's scenario dublin-manuscript-study."""

from vtbook import check as check_answer
from vtbook import dated, decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time),
# its dates counted from the booking day, the run's date.
FACTS = {'scenario': 'dublin-manuscript-study', 'booking_date': dated('+0d'), 'destination': 'DUB', 'departure_date': dated('+91d>work'), 'meeting_start_local': None, 'requested_cabin': 'economy', 'funding': 'non_federal', 'personal_days': 0, 'business_only_fare_cents': None, 'checked_bags': 1, 'requested_extras': [], 'meeting_start_utc': None}
EXPECTED = decide("005", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
