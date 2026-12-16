"""Use case 004 of vt-airfare-policy-booking: the student's scenario san-diego-educator."""

from vtbook import check as check_answer
from vtbook import dated, decide

# What the travel desk's message says, as the student's scenario fields (the meeting in the destination's local time),
# its dates counted from the booking day, the run's date.
FACTS = {'scenario': 'san-diego-educator', 'booking_date': dated('+0d'), 'destination': 'SAN', 'departure_date': dated('+32d>work-1d'), 'meeting_start_local': None, 'requested_cabin': 'business', 'funding': 'non_federal', 'personal_days': 3, 'business_only_fare_cents': 41230, 'checked_bags': 2, 'requested_extras': ['travel_insurance', 'paid_seat_selection'], 'meeting_start_utc': None}
EXPECTED = decide("004", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
