"""Use case 003 of sfc-travel-preapproval: the student's san-juan-outreach audit."""

from booking import check as check_answer
from booking import dated, solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {'origin': 'ORD', 'destination': 'SJU', 'booking_date': dated("+0d"), 'departure_date': dated("+98d>work"), 'booked_flights': ['AA 1912', 'AA 2471'], 'booked_cabin': 'economy', 'checked_bags': 1, 'airports': {'ORD': {'code': 'ORD', 'city': "Chicago O'Hare", 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/Chicago'}, 'SJU': {'code': 'SJU', 'city': 'San Juan', 'country': 'PR', 'continental_us': False, 'us_50_states_dc': False, 'timezone': 'America/Puerto_Rico'}}}
EXPECTED = solve("003", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
