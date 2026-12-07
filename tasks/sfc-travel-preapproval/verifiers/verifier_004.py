"""Use case 004 of sfc-travel-preapproval: the student's geneva-licensing-hearing audit."""

from booking import check as check_answer
from booking import dated, solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {'origin': 'IAD', 'destination': 'GVA', 'booking_date': dated("+0d"), 'departure_date': dated("+11d>work-1d"), 'booked_flights': ['LX 73', 'LX 2806'], 'booked_cabin': 'business', 'checked_bags': 3, 'airports': {'IAD': {'code': 'IAD', 'city': 'Washington Dulles', 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/New_York'}, 'GVA': {'code': 'GVA', 'city': 'Geneva', 'country': 'CH', 'continental_us': False, 'us_50_states_dc': False, 'timezone': 'Europe/Zurich'}}}
EXPECTED = solve("004", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
