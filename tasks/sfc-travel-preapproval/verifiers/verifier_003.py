"""Use case 003 of sfc-travel-preapproval: the student's san-juan-outreach audit."""

from booking import check as check_answer
from booking import solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {'origin': 'ORD', 'destination': 'SJU', 'booking_date': '2026-11-02', 'departure_date': '2027-02-08', 'booked_flights': ['HB 1912', 'HB 2471'], 'booked_cabin': 'economy', 'checked_bags': 1, 'airports': {'ORD': {'code': 'ORD', 'city': "Chicago O'Hare", 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/Chicago'}, 'SJU': {'code': 'SJU', 'city': 'San Juan', 'country': 'PR', 'continental_us': False, 'us_50_states_dc': False, 'timezone': 'America/Puerto_Rico'}}}
EXPECTED = solve("003", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
