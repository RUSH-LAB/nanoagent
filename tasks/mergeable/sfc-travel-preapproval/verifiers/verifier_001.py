"""Use case 001 of sfc-travel-preapproval: the student's portland-docs-sprint audit."""

from booking import check as check_answer
from booking import dated, solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {'origin': 'BOS', 'destination': 'PDX', 'booking_date': dated("+0d"), 'departure_date': dated("+14d>work"), 'booked_flights': ['UA 2411', 'UA 1938'], 'booked_cabin': 'economy', 'checked_bags': 1, 'airports': {'BOS': {'code': 'BOS', 'city': 'Boston', 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/New_York'}, 'PDX': {'code': 'PDX', 'city': 'Portland', 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/Los_Angeles'}}}
EXPECTED = solve("001", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
