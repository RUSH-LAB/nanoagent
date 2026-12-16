"""Use case 005 of sfc-travel-preapproval: the student's chicago-foundation-briefing audit."""

from booking import check as check_answer
from booking import dated, solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {'origin': 'AUS', 'destination': 'ORD', 'booking_date': dated("+0d"), 'departure_date': dated("+31d>work"), 'booked_flights': ['UA 1845'], 'booked_cabin': 'economy', 'checked_bags': 0, 'airports': {'AUS': {'code': 'AUS', 'city': 'Austin', 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/Chicago'}, 'ORD': {'code': 'ORD', 'city': "Chicago O'Hare", 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/Chicago'}}}
EXPECTED = solve("005", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
