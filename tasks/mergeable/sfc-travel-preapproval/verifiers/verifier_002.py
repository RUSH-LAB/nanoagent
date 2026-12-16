"""Use case 002 of sfc-travel-preapproval: the student's honolulu-security-workshop audit."""

from booking import check as check_answer
from booking import dated, solve

# What the travel desk's message says about the booking, with the endpoints' records from the student's airports.json.
FACTS = {'origin': 'SFO', 'destination': 'HNL', 'booking_date': dated("+0d"), 'departure_date': dated("+77d>work"), 'booked_flights': ['UA 1158'], 'booked_cabin': 'economy', 'checked_bags': 1, 'airports': {'SFO': {'code': 'SFO', 'city': 'San Francisco', 'country': 'US', 'continental_us': True, 'us_50_states_dc': True, 'timezone': 'America/Los_Angeles'}, 'HNL': {'code': 'HNL', 'city': 'Honolulu', 'country': 'US', 'continental_us': False, 'us_50_states_dc': True, 'timezone': 'Pacific/Honolulu'}}}
EXPECTED = solve("002", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
