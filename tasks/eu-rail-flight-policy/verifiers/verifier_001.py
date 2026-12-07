"""Use case 001 of eu-rail-flight-policy: the student's scenario aspen-wicket."""

from booking import check_decision, decide

# What the traveller's message, quoted in the prompt, and the travel desk's note say.
FACTS = {'requested_cabin': 'ECONOMY', 'wants_refundable': False, 'risk_of_change': False, 'chosen_airline': '', 'avoids_unrequired_hours': False, 'rail_km': 505, 'rail_fare_cents': 10900, 'rail_minutes': 200, 'air_justification': ''}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
